"""Read campaign evidence from already decrypted saves and compare two captures."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import editor  # Initializes the configured engine paths
import collectibles2
import featurelib as fl
import last_mission
import socialposts
import storyfixes
import tasks


def parse(source):
    raw = source.read_bytes()
    if not raw.startswith(b"JSAV"):
        return {"source": source.name, "status": "Decrypted JSAV required"}
    save = fl.Save(raw)
    stats = fl.Stats(save.text(fl.STATS))
    recap = last_mission.control(save)
    chapter = socialposts.chapter(save)
    completions = tasks.records(save)
    story = sorted({ident for ident, kind in completions if kind in (1, 3)})
    numerics = {fl.hexid(ident): int(stats.value("highestmedal", 0, ident) or 0) for ident in story}
    flow = socialposts._flow(save)
    command_ids, finished_ids, active_rows = flow if flow else ([], [], {})
    flow_active = {
        fl.hexid(ident): [
            {"activationCount": row[storyfixes.K_ACT], "triggeredResults": row[storyfixes.K_TRIG]}
            for row in rows
        ]
        for ident, rows in active_rows.items()
    }
    tag_records = socialposts._tag_ids(save)
    tag_ids = tag_records or []
    task_names = tasks._titles()
    missed = (
        socialposts.read(raw)["events"]
        if any(entry[0] == socialposts.SEC for entry in save.ents) else []
    )
    try:
        timestamp = datetime.fromtimestamp(collectibles2._save_time(save), timezone.utc).isoformat()
    except (fl.money.SaveError, ValueError, IndexError, KeyError, OSError, OverflowError):
        timestamp = None
    counts = Counter(entry[0] for entry in save.ents)
    return {
        "source": source.name,
        "status": "Read",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "savedAt": timestamp,
        "chapter": chapter,
        "lastMission": recap["displayValue"] if recap else None,
        "lastMissionInStoryRecords": (int(recap["value"]) & fl.M32) in story if recap else None,
        "completionCounts": Counter(kind for _, kind in completions),
        "storyCompletions": {fl.hexid(ident): task_names.get(ident) for ident in story},
        "activeStoryCommands": flow_active,
        "finishedStoryNodes": [fl.hexid(ident) for ident in finished_ids],
        "flowReadable": flow is not None,
        "flowDuplicateCommandIds": len(command_ids) - len(set(command_ids)),
        "flowDuplicateNodeIds": len(finished_ids) - len(set(finished_ids)),
        "flowOverlap": sorted(fl.hexid(ident) for ident in set(command_ids) & set(finished_ids)),
        "contentTags": sorted(fl.hexid(ident) for ident in set(tag_ids) if ident is not None),
        "tagRows": len(tag_ids),
        "tagsReadable": tag_records is not None,
        "duplicateSections": sorted(fl.hexid(key) for key,count in counts.items() if count > 1),
        "storyRecordsWithoutPositiveMedal": [ident for ident, medal in numerics.items() if not medal],
        "raulCall": next(iter(storyfixes.read(raw)["fixes"]), None),
        "missedEvents": {row["name"]: {"state": row["state"], "status": row["status"]}
                         for row in missed if row.get("canReoffer")},
        "sectionSha256": {
            fl.hexid(entry[0]): hashlib.sha256(section).hexdigest()
            for entry, section in zip(save.ents, save.secs, strict=True) if counts[entry[0]] == 1
        },
    }


def delta(before, after):
    if before["status"] != "Read" or after["status"] != "Read":
        raise ValueError("Both inputs must be readable, already decrypted story saves.")
    if not before["flowReadable"] or not after["flowReadable"]:
        raise ValueError("Both captures must have readable ScriptFlow records.")
    for snap in (before, after):
        if not snap["tagsReadable"] or snap["duplicateSections"]:
            raise ValueError("Missing tags or duplicate save sections prevent a reliable comparison.")
        if snap["flowDuplicateCommandIds"] or snap["flowDuplicateNodeIds"] or snap["flowOverlap"]:
            raise ValueError("Ambiguous flow IDs prevent an exact comparison.")
    from_active, into_active = before["activeStoryCommands"], after["activeStoryCommands"]
    from_done, into_done = set(before["finishedStoryNodes"]), set(after["finishedStoryNodes"])
    from_records, into_records = before["storyCompletions"], after["storyCompletions"]
    sections = set(before["sectionSha256"]) | set(after["sectionSha256"])
    return {
        "source": [before["source"], after["source"]],
        "sourceSha256": [before["sha256"], after["sha256"]],
        "savedAt": [before["savedAt"], after["savedAt"]],
        "chapter": [before["chapter"], after["chapter"]],
        "lastMission": [before["lastMission"], after["lastMission"]],
        "newStoryCompletions": {key: into_records[key] for key in sorted(into_records.keys() - from_records.keys())},
        "removedStoryCompletions": {key: from_records[key] for key in sorted(from_records.keys() - into_records.keys())},
        "completedCommands": sorted(from_active.keys() & (into_done - from_done)),
        "activatedCommands": sorted(into_active.keys() - from_active.keys()),
        "removedCommandsWithoutFinishedNode": sorted(from_active.keys() - into_active.keys() - into_done),
        "activeCommandValueChanges": {
            key: [from_active[key], into_active[key]] for key in sorted(from_active.keys() & into_active.keys())
            if from_active[key] != into_active[key]
        },
        "removedFinishedNodes": sorted(from_done - into_done),
        "newFinishedNodes": sorted(into_done - from_done),
        "addedContentTags": sorted(set(after["contentTags"]) - set(before["contentTags"])),
        "removedContentTags": sorted(set(before["contentTags"]) - set(after["contentTags"])),
        "changedSections": sorted(key for key in sections
                                  if before["sectionSha256"].get(key) != after["sectionSha256"].get(key)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("saves", nargs="+", type=Path)
    parser.add_argument("--compare", action="store_true", help="Supply paired captures in play order.")
    args = parser.parse_args()
    results = [parse(source) for source in args.saves]
    if args.compare and len(results) != 2:
        parser.error("--compare requires exactly two saves")
    try:
        report = delta(*results) if args.compare else results
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
