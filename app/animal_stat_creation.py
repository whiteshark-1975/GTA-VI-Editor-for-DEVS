"""Experimental creation of two known, per-animal Total counters."""
from collections import Counter
import json
import re

import category_views as cv
import compendium as c
import featurelib as fl


MODE = "animal_stat_create"
SECTION = fl.hexid(fl.STATS)
SPECS = {
    "photographed": ("Photos", "u32", "$0x40ee3695"),
    "attackedby": ("Attacks on player", "int32", "$0x085ee24c"),
}
PATH = re.compile(r"/animal-stat/([0-9a-f]{8})/(photographed|attackedby)")
VALUE = re.compile(r"[0-9]{1,10}")
STATS = fl.savedit
COLUMNS = (STATS.K_BASE, STATS.K_QUAL, STATS.K_OWNER, STATS.K_VAL)
OWNER = fl.h(fl.STORY)
READ_ERRORS = (fl.money.SaveError, fl.FeatureError, OSError, ValueError, TypeError, KeyError, IndexError)


def _members(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise fl.FeatureError("layout_changed")
    return result


def _array(entry, length):
    if (type(entry) is not dict or set(entry) != {"$content", "$data"}
            or entry["$content"] != "int_array" or type(entry["$data"]) is not list
            or len(entry["$data"]) != length or not all(type(v) is int for v in entry["$data"])):
        raise fl.FeatureError("layout_changed")
    return entry["$data"]


def _at(root, keys):
    for key in keys:
        root = root[key]
    return root


def _context(save):
    if sum(e[0] == fl.STATS for e in save.ents) != 1:
        raise fl.FeatureError("layout_changed")
    text = save.text(fl.STATS)
    doc = json.loads(text, object_pairs_hook=_members)
    root = _at(doc, STATS.STAT_PATH)
    stats = fl.Stats(text)
    for key, name in ((STATS.T_BASE, "base"), (STATS.T_QUAL, "qual"), (STATS.T_OWNER, "owner")):
        values = _array(root[key], len(stats.tables[name]))
        if any(not 0 <= v <= fl.M32 for v in values) or len(set(values)) != len(values):
            raise fl.FeatureError("layout_changed")
    if stats.tables["owner"][0] != OWNER:
        raise fl.FeatureError("layout_changed")
    for base, (_, kind, group) in SPECS.items():
        template = stats.groups[group]
        if template["type"] != kind or set(root[group]) != set(COLUMNS):
            raise fl.FeatureError("layout_changed")
        count = len(template["value"])
        for column in COLUMNS:
            _array(root[group][column], count)
        for column in ("base", "qual", "owner"):
            if not all(0 <= index < len(stats.tables[column]) for index in template[column]):
                raise fl.FeatureError("layout_changed")
        base_index = stats.tables["base"].index(fl.h(base))
        if not any(b == base_index and owner == 0 for b, owner in zip(template["base"], template["owner"], strict=True)):
            raise fl.FeatureError("layout_changed")
    return text, doc, stats


def _species():
    # The same animal ID is used as the Stats qualifier on existing menu records.
    import animal_discovery

    menu, _ = animal_discovery._catalogs()
    candidates = c.CANDIDATES[c.T_ANIMALS]
    counts = Counter(entry["hash"] for entry in candidates)
    return {fl.hexid(entry["hash"]): entry["label"] for entry in candidates
            if entry["hash"] in menu and counts[entry["hash"]] == 1 and entry["label"]}


def _missing(ident, base, name):
    label, kind, _ = SPECS[base]
    return dict(section=SECTION, mode=MODE, path=f"/animal-stat/{ident}/{base}", expected=[ident, base, "missing"],
                label=label, recordName=f"{name} · {label}", type="integer", gameType=kind, value=0,
                missingRecord=True, experimental=True, animalStatBase=base, animalStatId=ident,
                hint="No saved record. A nonzero value creates the typed counter experimentally.")


def missing_controls(save, ids):
    try:
        _, _, stats = _context(save)
        catalog = _species()
        return {ident: {base: _missing(ident, base, catalog[ident]) for base in SPECS
                        if stats.row(base, int(ident, 16), OWNER) is None}
                for ident in ids if ident in catalog}
    except READ_ERRORS:
        return {}


def update(editor, section, path, value, expected, error):
    match = PATH.fullmatch(path)
    if section != SECTION or match is None:
        raise error("not_editable", "This path does not match an animal counter.")
    ident, base = match.groups()
    name = _species().get(ident)
    if not name:
        raise error("not_editable", "This animal does not match a verified menu entry.")
    if expected != [ident, base, "missing"]:
        raise error("stale_field", "Reload the animal's saved counters.")
    label, kind, group = SPECS[base]
    if type(value) not in (int, str) or VALUE.fullmatch(str(value)) is None:
        raise error("bad_value", "Enter a nonnegative whole number.")
    number = int(value)
    if number > STATS.TYPE_RANGE[kind][1]:
        raise error("out_of_range", "The counter exceeds its saved storage range.")

    save = fl.Save(editor.working_path.read_bytes())
    original, expected_doc, stats = _context(save)
    qualifier = int(ident, 16)
    if stats.row(base, qualifier, OWNER) is not None:
        raise error("stale_field", "The saved counter now exists. Reload before editing.")
    if number == 0:
        return {"changed": False, "value": 0}
    qualifiers = stats.tables["qual"]
    positions = {}
    if qualifier in qualifiers:
        qual_index = qualifiers.index(qualifier)
    else:
        qual_index = len(qualifiers)
        positions[(STATS.T_QUAL,)] = qualifier
    row = (stats.tables["base"].index(fl.h(base)), qual_index, 0, number)
    positions.update({(group, column): val for column, val in zip(COLUMNS, row, strict=True)})
    patches = []
    for keys, val in positions.items():
        members = (*STATS.STAT_PATH, *keys)
        start, _ = fl.walk(original, *members)
        patches.append((start, str(val).encode("ascii")))
        _at(expected_doc, members)["$data"].append(val)
    changed = original
    for start, token in sorted(patches, reverse=True):
        changed = fl.typed_append(changed, start, [token])
    save.set_text(fl.STATS, changed)
    built = save.build()
    result = fl.Save(built)
    final_text, _, final = _context(result)
    current = final.row(base, qualifier, OWNER)
    if (result.secs != save.secs or json.loads(final_text) != expected_doc or not current
            or current["type"] != kind or current["group"] != group or current["value"] != number
            or current["row"] != len(stats.groups[group]["value"])):
        raise error("write_failed", "The created animal counter could not be verified.")
    editor._commit(built, section, path, f"{name} · {label}", 0, number)
    return {"changed": True, "value": number, "history": editor._history[-1]}


def check_batch(changes, error):
    selected = {c["path"] for c in changes if c.get("mode") == MODE}
    if not selected or len(changes) < 2:
        return
    structural = {STATS.T_BASE, STATS.T_QUAL, STATS.T_OWNER, *COLUMNS[:-1]}
    for change in changes:
        if change.get("mode") == "animal_stat" and type(change["expected"]) is list:
            selector = "/animal-stat/" + "/".join(str(v) for v in change["expected"][:2])
            if selector in selected:
                raise error("bad_request", "Choose one edit for this animal counter.")
        if change.get("mode") is None and (change.get("section") or "").lower() == SECTION:
            if structural.intersection(change["path"].split("/")):
                raise error("bad_request", "Apply raw Stats table changes separately from animal counter creation.")


def verify_batch(save, changes, error):
    selected = [c for c in changes if c.get("mode") == MODE and int(c["value"]) != 0]
    if not selected:
        return
    _, _, stats = _context(save)
    repeated = cv.duplicate_stat_keys(stats)
    for change in selected:
        ident, base = PATH.fullmatch(change["path"]).groups()
        key = (fl.h(base), int(ident, 16), OWNER)
        row = stats.row(*key)
        if not row or key in repeated or row["type"] != SPECS[base][1] or row["value"] != int(change["value"]):
            raise error("write_failed", "The created animal counter did not survive the combined edits.")


def comparison(save):
    from editor import ANIMAL_PAGES

    try:
        _, _, stats = _context(save)
        animals = _species()
    except READ_ERRORS:
        return
    repeated = cv.duplicate_stat_keys(stats)
    for tab, ids in ANIMAL_PAGES.items():
        for ident in ids:
            if ident not in animals:
                continue
            qualifier = int(ident, 16)
            for base, (label, kind, group) in SPECS.items():
                if (fl.h(base), qualifier, OWNER) in repeated:
                    continue
                saved = stats.row(base, qualifier, OWNER)
                if saved is None:
                    yield (tab, ident, base), f"{animals[ident]} · {label}", 0, _missing(ident, base, animals[ident])["path"], MODE
                elif (saved["type"] == kind and saved["group"] == group and type(saved["value"]) is int
                      and 0 <= saved["value"] <= STATS.TYPE_RANGE[kind][1]):
                    path = "/" + "/".join((*STATS.STAT_PATH, group, STATS.K_VAL, "$data", str(saved["row"])))
                    yield (tab, ident, base), f"{animals[ident]} · {label}", saved["value"], path, "animal_stat"
