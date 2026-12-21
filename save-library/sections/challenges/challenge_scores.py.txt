"""Scoped edits to verified numeric scores on incomplete menu challenges."""
import json
import math
import re
from collections import defaultdict

import challenge_counters
import challenges as ch
import featurelib as fl
from travel_history import distance_value


MODE = "challenge_score"
SECTION = fl.hexid(ch.SEC)
INTEGER_SCORE = 3423802967
FLOAT_SCORE = 1716046905
BOOL_SCORE = 1108273321
ALL_OF = 4011723164
# These signatures bind the saved token on an incomplete challenge to its
# verified Stats reference. Scores and tracker flags can differ from that source.
SPECS = {
    "9cc2329b": ("criminal", 1, (("holdups", 0, "u32", "Hold-ups score", ""),)),
    "0147271e": ("exploration", 4, (("studied", "vehicles", "int32", "Vehicles studied score", ""),
                                    ("studied", "weapons", "int32", "Weapons studied score", ""))),
    "c58c59c7": ("shopping", 1, (("nummods", "vehicle", "int32", "Vehicle modifications score", ""),)),
    "550fb604": ("shopping", 4, (("lifetimemoneyspentinshoptype", "barber", "int64", "Barber spending score", "money"),)),
    "3bdf17a0": ("shopping", 5, (("cosmetics", "weaponslot_shortarm", "u8", "Sidearm cosmetics score", ""),
                                  ("cosmetics", "weaponslot_longarm", "u8", "Longarm cosmetics score", ""))),
    "2903af4e": ("shopping", 9, (("lifetimemoneyspentinshoptype", "modshop", "int64", "Mod shop spending score", "money"),)),
    "42a0430b": ("survival", 2, (("biggestcaught", "fish", "float", "Largest fish score", ""),)),
    "1862fa69": ("survival", 5, (("studied", "animals", "int32", "Animal studies score", ""),)),
    "7c793100": ("vehicle", 2, (("longestdist", "wheelie", "float", "Longest wheelie score", ""),)),
    "3421d80f": ("vehicle", 6, (("fastestspeed", 0, "float", "Fastest speed score", ""),)),
}
TRACKERS = {
    "9f75f7b8": ("sports", 5, (("hoopscored", "basketballhoopsmarianacounty", "u32", "Mariana County hoops tracker", ""),)),
    "5559283c": ("survival", 9, (("totalcaught", "discoverable_name_mackerel_atlanticspanish",
                                 "int32", "Atlantic Spanish mackerel tracker", ""),)),
    "9ca97a70": ("vehicle", 3, (("raceswon", "sports", "u32", "Sports car win tracker", ""),)),
}
READ_ERRORS = (*challenge_counters.READ_ERRORS, fl.FeatureError)
PREFIX = f"/{fl.CODE}/{fl.key(ch.SEC)}/{ch.K_SETS}"


def _unique_members(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise fl.FeatureError("layout_changed")
    return result


def _record_paths(text):
    sets, _ = fl.walk(text, fl.CODE, fl.key(ch.SEC), ch.K_SETS)
    paths = {}
    for group_index, (group, _) in enumerate(fl.elements(text, sets)):
        rows, _ = fl.member(text, group, ch.K_LIST)
        for index, (start, _) in enumerate(fl.elements(text, rows)):
            paths[start] = f"{PREFIX}/{group_index}/{ch.K_LIST}/{index}"
    return paths


def _params(text, record):
    start, end = record["param"]
    param = json.loads(text[start:end], object_pairs_hook=_unique_members)
    if type(param) is not dict:
        return
    if param.get("$type") == ALL_OF and set(param) == {"$type", ch.K_SUB}:
        part, _ = fl.member(text, start, ch.K_SUB)
        entries = [(p, item, f"/{ch.K_SUB}/{i}") for i, ((p, _), item) in enumerate(
            zip(fl.elements(text, part), param[ch.K_SUB], strict=True))]
    else:
        entries = [(start, param, "")]
    for pos, entry, suffix in entries:
        if (type(entry) is dict and entry.get("$type") in (INTEGER_SCORE, FLOAT_SCORE, BOOL_SCORE)
                and set(entry) == {"$type", ch.K_SCORE, ch.K_SRC}
                and type(entry[ch.K_SCORE]) in (int, float, bool)):
            yield fl.member(text, pos, ch.K_SCORE), entry["$type"], suffix


def _literal(token, kind):
    if kind == "float":
        return re.fullmatch(r"[0-9]{1,13}(?:\.[0-9]{1,6})?", token) and float(token) <= fl.savedit.TYPE_RANGE[kind][1]
    return re.fullmatch(r"[0-9]{1,19}", token) and int(token) <= fl.savedit.TYPE_RANGE[kind][1]


def _snapshot(save, tab=None):
    text, records = challenge_counters._record_context(save)
    stats, repeated = challenge_counters._stat_context(save)
    stats_root = fl.payload(stats.txt, fl.STATS)
    physical = _record_paths(text)
    scores = {}
    for record in records:
        ident = fl.hexid(record["id"])
        tracker = ident in TRACKERS
        spec = TRACKERS[ident] if tracker else SPECS.get(ident)
        if not spec or record["done"]:
            continue
        category, number, expected_keys = spec
        if (record["set"] not in ch.CATEGORY_OF or category != ch.CATEGORY_OF[record["set"]][0]
                or record["index"] + 1 != number or (tab is not None and category != tab)):
            continue
        signatures = {(fl.h(base), fl.h(qual) if qual else 0, ch.STORY): (kind, label, unit)
                      for base, qual, kind, label, unit in expected_keys}
        observed = ch._scores(text, *record["param"])
        spans = {span: (kind, suffix) for span, kind, suffix in _params(text, record)}
        keys = [key for _, _, key in observed]
        if len(set(keys)) != len(keys):
            continue
        for slot, (start, end, key) in enumerate(observed, 1):
            if key not in signatures or (start, end) not in spans or key in repeated:
                continue
            stat_kind, label, unit = signatures[key]
            kind = "bool" if tracker else stat_kind
            param_type, suffix = spans[start, end]
            source = stats.row(*key)
            wanted_type = {"float": FLOAT_SCORE, "bool": BOOL_SCORE}.get(kind, INTEGER_SCORE)
            if param_type != wanted_type or not source or source["type"] != stat_kind:
                continue
            source_value = source["value"]
            if kind == "float":
                if type(source_value) not in (int, float) or not math.isfinite(source_value):
                    continue
            elif type(source_value) is not int:
                continue
            token = text[start:end].decode("ascii")
            if kind == "bool":
                if token not in ("true", "false"):
                    continue
                value, control_type = token == "true", "boolean"
            else:
                if not _literal(token, kind) or (kind != "float" and type(json.loads(token)) is not int):
                    continue
                value, control_type = token, "number" if kind == "float" else "integer"
            record_path = physical[record["rec"][0]]
            path = f"/challenge-score/{ident}/{slot}"
            challenge_name = ch._label(record)
            identity = "/".join(fl.hexid(part) for part in key)
            control = dict(mode=MODE, section=SECTION, path=path, expected=[token, str(source_value), identity],
                           label=label, recordName=f"{challenge_name} · {label}", gameType=kind, value=value,
                           type=control_type, unit=unit,
                           sourcePath=f"{record_path}/{ch.K_PARAM}{suffix}/{ch.K_SCORE}",
                           sourceStatPath=challenge_counters._source_path(stats_root, source),
                           challengeScore=True, challengeTab=category)
            scores[path] = (control, start, end, record_path)
    return text, scores


def controls(save, tab=None):
    try:
        _, scores = _snapshot(save, tab)
    except READ_ERRORS:
        return {}
    result = defaultdict(list)
    for field, _, _, _ in scores.values():
        ident = field["path"].split("/")[2]
        result[ident].append(field)
    return dict(result)


def _token(value, kind, error):
    if kind == "bool":
        if type(value) is not bool:
            raise error("bad_value", "Use the saved tracker checkbox.")
        return "true" if value else "false"
    if kind == "float":
        amount = distance_value(value, error)
        return f"{amount:.6f}".rstrip("0").rstrip(".") + (".0" if amount.is_integer() else "")
    if type(value) not in (str, int) or not _literal(str(value), kind):
        raise error("bad_value", "Enter a nonnegative whole number within the saved score range.")
    return str(int(value))


def update(editor, section, path, value, expected, error):
    if section != SECTION:
        raise error("not_editable", "Unknown challenge score.")
    save = fl.Save(editor.working_path.read_bytes())
    text, scores = _snapshot(save)
    if path not in scores:
        raise error("not_editable", "The incomplete challenge score could not be verified.")
    field, start, end, _ = scores[path]
    if expected != field["expected"]:
        raise error("stale_field", "Reload the saved challenge score and its source before editing.")
    old = field["expected"][0]
    new = _token(value, field["gameType"], error)
    if json.loads(old) == json.loads(new):
        return {"changed": False, "value": field["value"]}
    changed = fl.splice(text, start, end, new.encode("ascii"))
    save.set_text(ch.SEC, changed)
    built = save.build()
    result = fl.Save(built)
    final_text, final_scores = _snapshot(result)
    if (result.secs != save.secs or final_text != changed or path not in final_scores
            or final_scores[path][0]["expected"] != [new, *expected[1:]]):
        raise error("write_failed", "The saved challenge score could not be verified.")
    result_value = final_scores[path][0]["value"]
    editor._commit(built, section, path, field["recordName"], field["value"], result_value)
    return {"changed": True, "value": result_value, "history": editor._history[-1]}


def _parts(path):
    return tuple((part.lstrip("0") or "0") if part.isascii() and part.isdecimal() else part for part in path.split("/"))


def check_batch(save, changes, error):
    edits = [c for c in changes if c.get("mode") == MODE]
    if not edits:
        return
    paths = {c["path"] for c in edits}
    if len(paths) != len(edits):
        raise error("bad_request", "Choose one value for each saved challenge score.")
    _, scores = _snapshot(save)
    for edit in edits:
        path = edit["path"]
        if path not in scores or edit["section"] != SECTION:
            raise error("not_editable", "The incomplete challenge score could not be verified.")
        field, _, _, record_path = scores[path]
        if edit["expected"] != field["expected"]:
            raise error("stale_field", "Reload the saved challenge score and its source before editing.")
        ident = path.split("/")[2]
        parent = _parts(record_path)
        source = _parts(field["sourceStatPath"])
        for change in changes:
            if change.get("mode") == "challenge" and change["path"] == f"/challenge/{ident}":
                raise error("bad_request", "Edit the saved score separately from completing this challenge.")
            if change.get("section") == SECTION and change.get("mode") is None:
                raw = _parts(change["path"])
                if raw[:len(parent)] == parent or parent[:len(raw)] == raw:
                    raise error("bad_request", "Edit the saved score separately from raw changes to this challenge.")
            if change.get("section") == fl.hexid(fl.STATS) and _parts(change["path"]) == source:
                raise error("bad_request", "Edit the saved score separately from its source statistic.")
