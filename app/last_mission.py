"""The signed Story Recap last-mission reference, independent of mission state."""
from collections import Counter
import re

import category_views as cv
import featurelib as fl
import tasks


MODE = "last_mission"
SECTION = fl.hexid(fl.STATS)
PATH = "/story-recap/last-mission"
BASE = fl.h("lastmissionname")
LABEL = "Last mission"
UNKNOWN = "Unidentified saved mission"
STORY = fl.h(fl.STORY)
MINIMUM = -(1 << 31)
MAXIMUM = (1 << 31) - 1
READ_ERRORS = (fl.money.SaveError, fl.FeatureError, ValueError, TypeError, IndexError, KeyError)


def options():
    titles = tasks._titles()
    records = [(tab, int(ident, 16)) for tab, keys in cv.STORY_ORDER.items() for ident in keys]
    counts = Counter(ident for _, ident in records)
    verified = [(tab, ident, cv.clean(titles.get(ident), "")) for tab, ident in records if counts[ident] == 1]
    repeated = Counter((tab, title) for tab, _, title in verified if title)
    index = Counter()
    result = {}
    for tab, ident, title in verified:
        if not title:
            continue
        label = f"{title} · {tab.replace('-', ' ').title()}"
        if repeated[tab, title] > 1:
            index[tab, title] += 1
            label += f" · Saved entry {index[tab, title]}"
        signed = ident if ident <= MAXIMUM else ident - (1 << 32)
        result[str(signed)] = dict(value=str(signed), label=label, title=title, tab=tab)
    return result


def _record(save):
    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        return None
    text = save.text(fl.STATS)
    stats = fl.Stats(text)
    row = stats.row(BASE, 0, STORY)
    if not row or row["type"] != "int32" or row["owner"] != 0:
        return None
    if (BASE, 0, STORY) in cv.duplicate_stat_keys(stats):
        return None
    current = row["value"]
    if type(current) is not int or not MINIMUM <= current <= MAXIMUM:
        return None
    path = (fl.CODE, fl.key(fl.STATS), row["group"], fl.savedit.K_VAL)
    root = fl.payload(text, fl.STATS)
    if isinstance(root[row["group"]][fl.savedit.K_VAL], dict):
        path += ("$data",)
    array, _ = fl.walk(text, *path)
    start, end = fl.elements(text, array)[row["row"]]
    if text[start:end] != str(current).encode("ascii"):
        return None
    return text, start, end, str(current), "/" + "/".join((*path, str(row["row"])))


def control(save):
    try:
        record = _record(save)
    except READ_ERRORS:
        return None
    if record is None:
        return None
    _, _, _, value, source_path = record
    known = options()
    current = known.get(value)
    choices = list(known.values())
    if not current:
        current = dict(value=value, label=UNKNOWN, tab="prologue", unknown=True)
        choices.insert(0, current)
    return dict(label=LABEL, recordName=LABEL, lastMission=True, mode=MODE, section=SECTION, path=PATH,
                type="integer", gameType="int32", value=value, expected=value, sourcePath=source_path,
                displayValue=current["label"], missionTab=current["tab"], options=choices)


def update(editor, section, path, value, expected, error):
    if section != SECTION or path != PATH:
        raise error("not_editable", "Unknown last mission reference.")
    save = fl.Save(editor.working_path.read_bytes())
    record = _record(save)
    if record is None:
        raise error("not_editable", "The saved last mission reference could not be verified.")
    text, start, end, current, _ = record
    if type(expected) is not str or expected != current:
        raise error("stale_field", "Reload Story Recap to confirm the saved last mission.")
    if type(value) not in (int, str) or re.fullmatch(r"-?[0-9]{1,10}", str(value)) is None:
        raise error("bad_value", "Choose a mission from Story Recap.")
    value = str(value)
    if value == current:
        return {"changed": False, "value": current}
    known = options()
    if value not in known:
        raise error("bad_value", "Choose a verified mission from Story Recap.")
    save.set_text(fl.STATS, fl.splice(text, start, end, value.encode("ascii")))
    built = save.build()
    parsed = fl.Save(built)
    reopened = _record(parsed)
    if parsed.secs != save.secs or reopened is None or reopened[3] != value or reopened[4] != record[4]:
        raise error("write_failed", "The saved last mission reference could not be verified.")
    previous = known[current]["label"] if current in known else UNKNOWN
    editor._commit(built, section, path, LABEL, previous, known[value]["label"])
    return {"changed": True, "value": value, "history": editor._history[-1]}


def _parts(path):
    return tuple((part.lstrip("0") or "0") if part.isascii() and part.isdecimal() else part
                 for part in path.split("/"))


def check_batch(save, changes, error):
    selected = [c for c in changes if c.get("mode") == MODE]
    if not selected or len(changes) < 2:
        return
    if len(selected) != 1:
        raise error("bad_request", "Choose one last mission reference.")
    field = control(save)
    if not field:
        return
    physical = _parts(field["sourcePath"])
    for change in changes:
        if change.get("mode") == MODE or change.get("section", "").lower() != SECTION:
            continue
        path = _parts(change["path"])
        if physical[:len(path)] == path or path[:len(physical)] == physical:
            raise error("bad_request", "Edit the last mission reference separately from its raw Stats record.")
