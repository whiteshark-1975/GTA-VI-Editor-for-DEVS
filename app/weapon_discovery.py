"""Use the compendium writer for individual weapon sightings."""

import re
from collections import Counter

import category_views as cv
import compendium as c
import featurelib as fl


MODE = "weapon_discovery"
SECTION = "dbf71c51"
PATH = re.compile(r"/discover-weapon/([0-9a-f]{8})")
TOTAL = (c.STUDIED, c.C_WEAPONS)
STANDARD = (c.STUDIED, c.C_STANDARD)
PROGRESS = ("totalprogressmade", "weaponsdiscovered")
READ_ERRORS = (fl.money.SaveError, ValueError, TypeError, KeyError, IndexError, AttributeError)
# Verified flag 1 in the historical console-save corpus. The engine's fixed
# SEEN set predates those captures and still ranks the exact variant as named.
OBSERVED = {0x619a96e0: "weaponkit_autorifle_assault_shop_featured_01"}


def _candidate_map():
    entries = c.CANDIDATES[c.T_WEAPONS]
    counts = Counter(entry["hash"] for entry in entries)
    return {entry["hash"]: entry for entry in entries
            if entry["name"] and entry["label"] and counts[entry["hash"]] == 1
            and entry["name"].startswith(("weaponkit_", "weaponspec_"))
            and fl.h(entry["name"]) == entry["hash"]
            and (entry["grade"] == "seen" or OBSERVED.get(entry["hash"]) == entry["name"])}


def _state(save):
    if any(sum(entry[0] == section for entry in save.ents) != 1 for section in (c.SEC, fl.STATS)):
        raise fl.FeatureError("protected", "Weapon discovery needs unique memory and Stats sections.")
    text = save.text(c.SEC)
    types = [entry[c.K_TYPE] for entry in fl.payload(text, c.SEC)[c.K_LIST]]
    if any(type(kind) is not int for kind in types) or len(set(types)) != len(types) or c.T_WEAPONS not in types:
        raise fl.FeatureError("protected", "Weapon discovery records are missing or ambiguous.")
    lists = c._lists(text)
    weapons = lists[c.T_WEAPONS]
    if any(type(flag) is not int or flag != 1 for _, flag in weapons) or len(dict(weapons)) != len(weapons):
        raise fl.FeatureError("protected", "Weapon discovery flags are ambiguous.")
    stats = fl.Stats(save.text(fl.STATS))
    repeated = cv.duplicate_stat_keys(stats)
    for (base, qualifier), kind in ((TOTAL, "int32"), (STANDARD, "int32"), (PROGRESS, "float")):
        key = (fl.h(base), fl.h(qualifier), fl.h(fl.STORY))
        record = stats.row(*key)
        if not record or record["type"] != kind or key in repeated:
            raise fl.FeatureError("protected", "A related weapon counter could not be verified.")
        if kind == "int32" and (type(record["value"]) is not int or not 0 <= record["value"] < 2**31):
            raise fl.FeatureError("protected", "A weapon counter is outside its saved bounds.")
    progress = stats.value(*PROGRESS)
    if type(progress) is not float or not fl.savedit._same("float", progress, fl.pct32(stats.value(*STANDARD), 50)):
        raise fl.FeatureError("protected", "Standard weapon progress does not match its saved counter.")
    return lists, stats


def eligible(save):
    try:
        lists, stats = _state(save)
        present = dict(lists[c.T_WEAPONS])
        return {key for key, entry in _candidate_map().items() if key not in present
                and ("weapons" not in entry["counts"] or stats.value(*TOTAL) < 2**31 - 1)
                and ("standard" not in entry["counts"] or stats.value(*STANDARD) < 2**31 - 1)}
    except READ_ERRORS:
        return set()


def update(editor, section, path, value, expected, error):
    match = PATH.fullmatch(path)
    if section != SECTION or not match or value is not True:
        raise error("bad_value", "Use the weapon discovery checkbox.")
    raw = editor.working_path.read_bytes()
    save = fl.Save(raw)
    lists, stats = _state(save)
    key = int(match[1], 16)
    if expected is not False or key in dict(lists[c.T_WEAPONS]):
        raise error("stale_field", "Reload the weapon before checking discovery.")
    candidate = _candidate_map().get(key)
    if not candidate or key not in eligible(save):
        raise error("not_editable", "This weapon discovery could not be verified.")
    amounts = {TOTAL: stats.value(*TOTAL) + int("weapons" in candidate["counts"]),
               STANDARD: stats.value(*STANDARD) + int("standard" in candidate["counts"])}
    if "standard" in candidate["counts"]:
        amounts[PROGRESS] = fl.pct32(amounts[STANDARD], 50)
    for stat, amount in amounts.items():
        stats.set(*stat, amount, candidate["label"])
    expected_stats, _ = stats.apply()
    expected_memory = c._append(save.text(c.SEC), c.T_WEAPONS, [key], 1)
    built, _ = c.apply(raw, {"groups": ["weapons"], "ids": [key], "flag": 1,
                             "unverified_ok": key in OBSERVED})
    checked = fl.Save(built)
    sections = list(save.secs)
    sections[save.index(c.SEC)] = expected_memory
    sections[save.index(fl.STATS)] = expected_stats
    if [entry[0] for entry in checked.ents] != [entry[0] for entry in save.ents]:
        raise error("write_failed", "Weapon discovery changed the save layout.")
    if checked.secs != sections or c._lists(checked.text(c.SEC))[c.T_WEAPONS] != [*lists[c.T_WEAPONS], (key, 1)]:
        raise error("write_failed", "Weapon discovery changed unexpected data.")
    editor._commit(built, SECTION, path, candidate["label"] + " · Discovered", False, True)
    return {"changed": True, "value": True, "history": editor._history[-1]}


def check_batch(editor, changes, error):
    edits = [edit for edit in changes if edit.get("mode") == MODE]
    if not edits or len(changes) == len(edits):
        return
    candidates = _candidate_map()
    roles = set()
    for edit in edits:
        match = PATH.fullmatch(edit["path"])
        if match and (key := int(match[1], 16)) in candidates:
            roles.update(candidates[key]["counts"])
    specs = []
    if "weapons" in roles:
        specs.append(TOTAL)
    if "standard" in roles:
        specs.extend((STANDARD, PROGRESS))
    stats = cv.StatFields(editor)
    linked = {field["path"] for spec in specs if (field := stats.get("", *spec))}
    for edit in changes:
        if edit.get("mode") == MODE or not edit.get("section"):
            continue
        prefix, _, index = edit["path"].rpartition("/")
        if not index.isdecimal():
            continue
        try:
            if int(edit["section"],16) & fl.M32 == fl.STATS and f"{prefix}/{int(index)}" in linked:
                raise error("bad_request", "Apply the discovery separately from the weapon counter it updates.")
        except ValueError:
            continue
