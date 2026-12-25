"""Exact UnlockedWorldEvents membership; independent of cooldowns and completions."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re

import featurelib as fl
from ambient_interactions import _unique


SEC = 0x749dffa7
SECTION = fl.hexid(SEC)
MODE = "world_event_membership"
PREFIX = "/world-event/"
FIELD = "$0x948aee30"
READ_ERRORS = (OSError, ValueError, TypeError, KeyError, IndexError, fl.FeatureError, fl.money.SaveError)


@lru_cache(maxsize=1)
def catalog():
    rows = json.loads(Path(__file__).with_name("world-event-catalog.json").read_text(encoding="utf8"), object_pairs_hook=_unique)
    if len(rows) != 1489 or any(not re.fullmatch(r"[0-9a-f]{16}", key) or
            row["lookup"] and fl.h(row["lookup"].lower()) != int(row["eventKey"], 16) for key, row in rows.items()):
        raise ValueError("Invalid world event catalogue")
    return rows


def inspect(save):
    if sum(e[0] == SEC for e in save.ents) != 1:
        raise fl.FeatureError("layout_changed")
    text = save.text(SEC)
    json.loads(text, object_pairs_hook=_unique)
    wrapper = fl.walk(text, fl.CODE, fl.key(SEC), FIELD)
    obj = json.loads(text[slice(*wrapper)])
    if set(obj) != {"$content", "$data"} or obj["$content"] != "int64_array" or not isinstance(obj["$data"], list):
        raise fl.FeatureError("layout_changed")
    start, end = fl.walk(text, fl.CODE, fl.key(SEC), FIELD, "$data")
    records = []
    for left, right in fl.elements(text, start):
        token = text[left:right]
        value = json.loads(token)
        if type(value) is not int or not 0 <= value < 2**64 or not re.fullmatch(rb"[0-9]+", token):
            raise fl.FeatureError("layout_changed")
        records.append((f"{value:016x}", token))
    if [int(key, 16) for key, _ in records] != obj["$data"]:
        raise fl.FeatureError("layout_changed")
    return text, start, end, records


def snapshot(save):
    try:
        text, _, _, records = inspect(save)
        revision = hashlib.sha256(text).hexdigest()
        counts = Counter(key for key, _ in records)
        known = catalog()
        rows = []
        for key, entry in sorted(known.items(), key=lambda pair: (pair[1]["group"], pair[1]["name"].casefold())):
            value = key in counts
            row = {k: entry[k] for k in ("group", "name", "lookup", "source")}
            row["recorded"] = value
            if counts[key] <= 1:
                row["control"] = dict(mode=MODE, section=SECTION, path=PREFIX + key, type="boolean", value=value,
                                      expected=[revision, value], recordName=entry["name"], label="World event unlock")
            rows.append(row)
        return dict(rows=rows, unknown=sum(key not in known for key, _ in records), duplicates=sum(n for n in counts.values() if n > 1))
    except READ_ERRORS:
        return dict(rows=[], problem="Saved world event unlocks could not be verified.")


def check_conflicts(changes, error):
    if any(c.get("mode") != MODE and (str(c.get("section", "")).lower().removeprefix("0x") == SECTION
            or c.get("mode") == "encounter_expiry") for c in changes):
        raise error("bad_request", "Review world event membership separately from encounter cooldowns and raw section edits.")


def apply(stage, original, changes, error):
    try:
        save = fl.Save(stage.working_path.read_bytes())
        text, start, end, records = inspect(save)
        if text != inspect(fl.Save(original))[0]:
            raise error("stale_field", "Review the saved world event unlocks again.")
        offered = {r["control"]["path"]: r["control"] for r in snapshot(save)["rows"] if "control" in r}
        chosen = {}
        effects = []
        for c in changes:
            item = offered.get(c["path"])
            if not item or c["section"] != SECTION or c["expected"] != item["expected"] or type(c["expected"][-1]) is not bool:
                raise error("stale_field", "Review the saved world event unlocks again.")
            key = c["path"].removeprefix(PREFIX)
            value = c["value"]
            if key in chosen or type(value) is not bool or item["value"] == value:
                raise error("bad_value", "Choose each changed event once.")
            chosen[key] = value
            effects.append(item["recordName"] + " · World unlock " + ("added" if value else "removed"))
        output = [record for record in records if chosen.get(record[0], True)]
        output.extend((key, str(int(key, 16)).encode("ascii")) for key, value in chosen.items() if value)
        changed = fl.splice(text, start, end, b"[" + b",".join(token for _, token in output) + b"]")
        save.set_text(SEC, changed)
        built = save.build()
        parsed = fl.Save(built)
        verified, _, _, after = inspect(parsed)
        if parsed.secs != save.secs or verified != changed or after != output:
            raise fl.FeatureError("verify_failed")
        stage._commit(built, SECTION, PREFIX, "World event unlock membership", None, effects)
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable", "Saved world event unlocks could not be verified.") from exc
