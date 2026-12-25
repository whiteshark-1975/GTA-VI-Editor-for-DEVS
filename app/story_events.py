"""Saved story evidence and the engine's individually verified event recipes."""

import featurelib as fl
import heistprep
import heist_fields
import last_mission
import socialposts as social
import storyfixes as fixes
import tasks


NAMES = {
    "collab1010": "1010 x Grotti Collab",
    "noPawsClause": "No Paws Clause",
    "badDriver": "Bad Driver!",
    "raulCall": "Raul’s call",
}
SECTIONS = {
    "collab1010": (social.SEC,),
    "noPawsClause": (social.SEC_SCP, social.SEC_TAGS, social.SEC_FLOW),
    "raulCall": (fixes.SEC,),
}
ERRORS = last_mission.READ_ERRORS
BOARD_LABELS={"6fcbf3cf":"Recruited bodybuilders", "fea3d954":"Bags delivered", "38892a36":"TSA hacked",
              "f452267f":"Lockbox data"}


def _read(reader, *args):
    try:
        return reader(*args)
    except ERRORS:
        return None


def evidence(save):
    def unique(*sections):
        return all(sum(index[0] == section for index in save.ents) == 1 for section in sections)

    tags = _read(social.chapter, save) if unique(social.SEC_TAGS) else None
    records = _read(tasks.records, save) if unique(tasks.SEC_COMPLETION) else None
    flow = _read(fixes._lists, save.text(fixes.SEC)) if unique(fixes.SEC) else None
    last = _read(last_mission.control, save)
    last_choice = next((choice for choice in last["options"] if choice["value"] == last["value"]), None) if last else None
    posts = _read(social.read, save.orig) if unique(social.SEC) else None
    repair = _read(fixes.read, save.orig) if unique(fixes.SEC) else None
    reports = {row["key"]: row for row in (posts or {}).get("events", []) + (repair or {}).get("fixes", [])}
    events = []
    for key, name in NAMES.items():
        event = reports.get(key, {})
        state = event.get("state", "unknown")
        allowed = False
        if key == "collab1010":
            flags = event.get("flags")
            allowed = (event.get("canReoffer") is True and event.get("present") is True
                       and state in ("missed", "unopened") and type(flags) is int
                       and flags & social.MODES["read"] != social.MODES["read"])
        elif key == "noPawsClause":
            allowed = state == "missed" and event.get("canReoffer") is True
        elif key == "raulCall":
            allowed = state == "stuck" and event.get("canFix") is True
        offer = allowed and unique(*SECTIONS[key]) and unique(social.SEC_TAGS, tasks.SEC_COMPLETION)
        events.append(dict(key=key, name=name, state=state, offered=offer,
                           experimental=key in ("noPawsClause", "raulCall"),
                           restored=event.get("alreadyOn", False) if key == "noPawsClause" else False))
    report = _read(heistprep.read, save.orig) if unique(heistprep.SEC) else None
    boards = []
    if report and not report.get("problem"):
        for board in report["heists"]:
            entry = dict(name=board["name"], state=board["state"], finale=board["finaleReady"],
                         steps=[dict(number=s["n"], required=s["required"], recorded=s["done"],label=BOARD_LABELS.get(s.get("unlock")))
                                for s in board["steps"] if s["key"] != "towers"])
            if board["key"] == "bank":
                entry.update(towers=report["towers"]["count"], total=report["towers"]["of"],
                             intel=report["intel"]["have"],preparation=heist_fields.controls(save,report))
            boards.append(entry)
    return dict(boards=boards, heistProblem=not bool(boards), chapter=tags[0] if tags else None, completed=tags[1] if tags else None,
                storyCount=len({owner for owner, kind in records if kind in (1, 3)}) if records is not None else None,
                storyTypes=[len({owner for owner, kind in records if kind == code}) for code in (1, 3)] if records is not None else None,
                active=len(flow[2]) if flow else None, finished=len(flow[3]) if flow else None,
                lastTitle=(last_choice.get("title") or last_choice["label"]) if last_choice else None, events=events)


def stage(editor, original, keys, error):
    if not keys:
        return
    offered = {row["key"] for row in evidence(fl.Save(original))["events"] if row["offered"]}
    for key in keys:
        current = editor.working_path.read_bytes()
        save = fl.Save(current)
        still_offered = any(row["key"] == key and row["offered"] for row in evidence(save)["events"])
        if key not in offered or not still_offered:
            raise error("not_editable", "This event cannot be re-offered from the current save.")
        try:
            if key == "raulCall":
                built, log = fixes.apply(current, {key: True})
            else:
                built, log = social.apply(current, {key: "read" if key == "collab1010" else True})
            reopened = fl.Save(built)
        except ERRORS as exc:
            raise error("not_editable", "The event layout could not be verified. No changes applied.") from exc
        if (not log or built == current or [row[0] for row in save.ents] != [row[0] for row in reopened.ents]
                or any(old != new and row[0] not in SECTIONS[key]
                       for row, old, new in zip(save.ents, save.secs, reopened.secs, strict=True))):
            raise error("write_failed", "The event re-offer could not be verified.")
        editor._commit(built, "studio", "story-event/"+key, "Re-offer "+NAMES[key], None, log)
