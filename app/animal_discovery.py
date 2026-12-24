"""Add verified missing animal sightings as Seen or Examined."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
import re

import category_views
import checklist
import compendium as c
import featurelib as fl


PAGES = ("hunting", "fishing", "mammals", "cats-dogs", "reptiles-amphibians", "birds", "aquatic", "other")
ID = re.compile(r"[0-9a-f]{8}")
ACTION = re.compile(r"/animals(-examined)?/([0-9a-f]{8})")
STUDIED = (c.STUDIED, c.C_ANIMALS)
TABS = (c.STUDIED, c.C_ANIMALS2)
PROGRESS = (checklist.TP, "animalsdiscovered")
# The female turkey's exact catalogue alias was contradicted by the earlier Progress screen matrix.
# Its saved flag is editable, but its presence alone is insufficient to count or add the parent.
UNCONFIRMED_COUNT = frozenset({0xe9712689})
READ_ERRORS = (fl.money.SaveError, OSError, ValueError, TypeError, KeyError, IndexError, AttributeError)


def target(path):
    """Resolve an offered discovery action to the animal ID and stored flag."""
    match = ACTION.fullmatch(path) if isinstance(path, str) else None
    if match:
        return match[2], 3 if match[1] else 1
    return None


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise fl.FeatureError("protected", "The save contains duplicate fields.")
    return result


@lru_cache(maxsize=1)
def _catalogs():
    pages = json.loads(Path(__file__).with_name("animal-pages.json").read_text(encoding="utf8"),
                       object_pairs_hook=_unique_object)
    ids = [ident for page in PAGES for ident in pages[page]]
    if (len(ids) != c.ANIMAL_TABS + len(c.ANIMAL_OTHER)
            or any(type(ident) is not str or not ID.fullmatch(ident) for ident in ids) or len(set(ids)) != len(ids)):
        raise fl.FeatureError("protected", "The animal page catalog is unavailable.")
    menu = frozenset(int(ident, 16) for ident in ids)
    other = frozenset(int(ident, 16) for ident in pages["other"])
    if other != c.ANIMAL_OTHER:
        raise fl.FeatureError("protected", "The Other animal catalog does not match the compendium.")
    candidates = c.CANDIDATES[c.T_ANIMALS]
    occurrences = Counter(entry["hash"] for entry in candidates)
    supported = frozenset(entry["hash"] for entry in candidates if occurrences[entry["hash"]] == 1
                          and "animals" in entry["counts"] and entry["label"])
    if not menu <= supported:
        raise fl.FeatureError("protected", "Some animal page entries could not be verified.")
    return menu, other


@lru_cache(maxsize=1)
def _variant_parents():
    import animal_study

    raw = json.loads(Path(__file__).with_name("animal-variants.json").read_text(encoding="utf8"),
                     object_pairs_hook=_unique_object)
    if not isinstance(raw, dict) or not raw or any(
            not ID.fullmatch(child) or type(parent) is not str or not ID.fullmatch(parent)
            for child, parent in raw.items()):
        raise fl.FeatureError("protected", "The animal variant catalog could not be verified.")
    menu, _ = _catalogs()
    relations = {int(child, 16): int(parent, 16) for child, parent in raw.items()}
    for parent, refs in animal_study.catalog().items():
        for ref in refs:
            child=ref["id"]
            if child==parent:
                continue
            child_key,parent_key=int(child,16),int(parent,16)
            if child_key in relations and relations[child_key]!=parent_key:
                raise fl.FeatureError("protected","The animal reference catalogue has conflicting aliases.")
            relations[child_key]=parent_key
    if relations.keys() & menu or not set(relations.values()) <= menu:
        raise fl.FeatureError("protected", "The animal variant catalog does not match the compendium.")
    return relations


def _evidence(animals, menu):
    direct = animals & menu
    alternates = {parent for child, parent in _variant_parents().items() if child in animals and child not in UNCONFIRMED_COUNT}
    return direct | alternates, alternates - direct


def unconfirmed_sightings(save):
    """Recorded aliases with conflicting historical count evidence and no other sighting."""
    menu,_ = _catalogs()
    animals = _memory(save.text(c.SEC))
    present,_ = _evidence(animals,menu)
    return {parent for child,parent in _variant_parents().items() if child in UNCONFIRMED_COUNT and child in animals} - present


def sightings(save):
    """Return distinct discovered menu animals and the subset seen only via variants."""
    if sum(entry[0] == c.SEC for entry in save.ents) != 1:
        raise fl.FeatureError("protected", "The compendium section could not be verified.")
    menu, _ = _catalogs()
    return _evidence(_memory(save.text(c.SEC)), menu)


def _array(group, key):
    obj = group[key]
    if not isinstance(obj, dict) or obj.get("$content") != "int_array" or set(obj) - {"$content", "$data"}:
        raise fl.FeatureError("protected", "The compendium arrays could not be verified.")
    values = obj.get("$data", [])
    if not isinstance(values, list) or any(type(value) is not int or not 0 <= value <= fl.M32 for value in values):
        raise fl.FeatureError("protected", "The compendium contains an unsupported value.")
    return values


def _memory(text):
    doc = json.loads(text, object_pairs_hook=_unique_object)
    memory = doc[fl.CODE][fl.key(c.SEC)][c.K_LIST]
    if (not isinstance(memory, list) or len(memory) != 7
            or any(type(group[c.K_TYPE]) is not int for group in memory)
            or {group[c.K_TYPE] for group in memory} != set(range(7))):
        raise fl.FeatureError("protected", "The compendium groups could not be verified.")
    for group in memory:
        names, flags = (_array(group, key) for key in (c.K_NAMES, c.K_FLAGS))
        if len(set(names)) != len(names) or len(names) != len(flags):
            raise fl.FeatureError("protected", "The compendium contains duplicate or mismatched records.")
        if group[c.K_TYPE] == c.T_ANIMALS:
            if any(flag not in (1, 3) for flag in flags):
                raise fl.FeatureError("protected", "The compendium contains an unsupported animal flag.")
            animals = set(names)
    return animals


def _animal_columns(text):
    array, _ = fl.walk(text, fl.CODE, fl.key(c.SEC), c.K_LIST)
    for offset, _ in fl.elements(text, array):
        kind = fl.member(text, offset, c.K_TYPE)
        if int(text[slice(*kind)]) != c.T_ANIMALS:
            continue
        names, flags = (fl.member(text, offset, key)[0] for key in (c.K_NAMES, c.K_FLAGS))
        if names >= flags:
            raise fl.FeatureError("protected", "The animal compendium columns are out of order.")
        return names, flags
    raise fl.FeatureError("protected", "The animal compendium was not found.")


def _stat(stats, repeated, target, kind):
    base, qualifier = target
    row = stats.row(*target)
    if (not row or row["type"] != kind or (fl.h(base), fl.h(qualifier), fl.h(fl.STORY)) in repeated):
        raise fl.FeatureError("protected", "The linked animal and checklist stats could not be verified.")
    value = row["value"]
    if kind == "int32" and type(value) is int and 0 <= value <= fl.savedit.TYPE_RANGE[kind][1]:
        return value
    if kind == "float" and type(value) in (int, float) and 0 <= value <= 100:
        return value
    raise fl.FeatureError("protected", "The linked animal and checklist stats contain an unsupported value.")


def _has_other_offset(present, variant_only, other, studied, tabs):
    # Both captures have 241 direct sightings, a counter of 240 and every
    # standard entry. Further verified Other additions retain that difference.
    return (not variant_only and len(present) >= 241 and studied == len(present) - 1
            and tabs == len(present - other) == c.ANIMAL_TABS)


def _state(raw):
    menu, other = _catalogs()
    save = fl.Save(raw)
    if any(sum(entry[0] == sec for entry in save.ents) != 1 for sec in (c.SEC, fl.STATS)):
        raise fl.FeatureError("protected", "The compendium and stats sections could not be verified.")
    memory = save.text(c.SEC)
    present, variant_only = _evidence(_memory(memory), menu)
    _animal_columns(memory)
    text = save.text(fl.STATS)
    json.loads(text, object_pairs_hook=_unique_object)
    stats = fl.Stats(text)
    repeated = category_views.duplicate_stat_keys(stats)
    studied = _stat(stats, repeated, STUDIED, "int32")
    tabs = _stat(stats, repeated, TABS, "int32")
    progress = _stat(stats, repeated, PROGRESS, "float")
    overall = _stat(stats, repeated, checklist.OVERALL, "float")
    percentages = {line["key"]: _stat(stats, repeated, (checklist.TP, line["qual"]), "float")
                   for line in checklist.LINES}
    for group in {stats.row(*target)["group"] for target in (STUDIED, TABS, PROGRESS, checklist.OVERALL)}:
        fl.savedit._val_span(text, group, len(stats.groups[group]["value"]))
    counts_agree = (studied, tabs) == (len(present), len(present - other))
    if (not (counts_agree or _has_other_offset(present, variant_only, other, studied, tabs))
            or abs(progress - fl.pct32(studied, c.FOR_100["animals"])) > .0001
            or abs(overall - checklist.overall_of(percentages)) > .0001):
        raise fl.FeatureError("protected", "Animal discovery counters do not agree with the recorded sightings.")
    return save, stats, menu - present - unconfirmed_sightings(save), studied, tabs, percentages


def discrepancy(save):
    """Explain blocked discovery without treating unlisted type-1 entries as progress."""
    try:
        _, other = _catalogs()
        present, variant_only = sightings(save)
        unconfirmed=unconfirmed_sightings(save)
        stats = fl.Stats(save.text(fl.STATS))
        main, standard = stats.value(*STUDIED), stats.value(*TABS)
        if ((len(present), len(present - other)) != (main, standard)
                and not _has_other_offset(present, variant_only, other, main, standard)):
            return (f"Discovery paused. {len(present)} menu animals recorded, counter {main}. "
                    f"{len(present-other)} standard animals recorded, counter {standard}."+
                    (" Female turkey alias has conflicting discovery evidence." if unconfirmed else ""))
        if unconfirmed:
            return "Female turkey alias is recorded; its discovery count is unconfirmed. Parent discovery is unavailable."
    except READ_ERRORS:
        return "Animal records could not be verified."
    return ""


def other_offset_note(save):
    """Describe the preserved offset only after the full write guard verifies."""
    try:
        _, _, missing, studied, _, _ = _state(save.orig)
        menu, _ = _catalogs()
    except READ_ERRORS:
        return ""
    recorded = len(sightings(save)[0])
    if recorded == studied + 1:
        return (f"The save records {recorded} animals and a counter of {studied}. "
                "Adding Other animals preserves the one-sighting difference.")
    return ""


def eligible(raw):
    """Return exact IDs that can be added on this save."""
    try:
        _, _, missing, _, _, _ = _state(raw)
        return {fl.hexid(ident) for ident in missing}
    except READ_ERRORS:
        return set()


def _expected_memory(text, selected, examined):
    """Independent byte check: append only the chosen names and their exact flags."""
    names, flags = _animal_columns(text)
    text = fl.typed_append(text, flags, [b"3" if ident in examined else b"1" for ident in selected])
    return fl.typed_append(text, names, [str(ident).encode("ascii") for ident in selected])


def _expected_stats(text, stats, expected):
    """Build a comparison oracle from the original stat tokens and the four allowed values."""
    changes = defaultdict(dict)
    for target, new in expected.items():
        row = stats.row(*target)
        if not fl.savedit._same(row["type"], row["value"], new):
            changes[row["group"]][row["row"]] = fl.savedit._fmt(row["type"], new)
    patches = []
    for group, values in changes.items():
        count = len(stats.groups[group]["value"])
        start, end = fl.savedit._val_span(text, group, count)
        tokens = text[start:end].split(b",")
        for index, value in values.items():
            tokens[index] = value
        patches.append((start, end, b",".join(tokens)))
    for start, end, value in sorted(patches, reverse=True):
        text = text[:start] + value + text[end:]
    return text


def apply(raw, ids, *, examined=()):
    """Add missing sightings and optionally examine a subset in the same write."""
    def distinct(values):
        return (isinstance(values, (list, tuple)) and all(type(ident) is str and ID.fullmatch(ident) for ident in values)
                and len(set(values)) == len(values))

    if not ids or not distinct(ids) or not distinct(examined) or not set(examined) <= set(ids):
        raise fl.FeatureError("bad_value", "Select one discovery option for each missing compendium animal.")
    try:
        before, stats, missing, studied, tabs, percentages = _state(raw)
        menu, other = _catalogs()
    except fl.FeatureError:
        raise
    except READ_ERRORS as exc:
        raise fl.FeatureError("protected", "The animal compendium could not be verified.") from exc
    wanted = {int(ident, 16) for ident in ids}
    if not wanted <= menu:
        raise fl.FeatureError("not_editable", "Select animals from a supported compendium page.")
    if not wanted <= missing:
        raise fl.FeatureError("stale_field", "An animal is already recorded. Reload the compendium.")

    ordered = [entry["hash"] for entry in c.CANDIDATES[c.T_ANIMALS] if entry["hash"] in wanted]
    examined_ids = {int(ident, 16) for ident in examined}
    common_flag = 3 if examined_ids == wanted else 1
    progress = fl.pct32(studied + len(wanted), c.FOR_100["animals"])
    # The checklist reader sees the stored decimal after the compendium writer runs.
    if not fl.savedit._same("float", percentages["animals"], progress):
        percentages["animals"] = float(fl.savedit._fmt("float", progress))
    expected = {STUDIED: studied + len(wanted), TABS: tabs + len(wanted - other), PROGRESS: progress,
                checklist.OVERALL: checklist.overall_of(percentages)}
    expected_memory = _expected_memory(before.text(c.SEC), ordered, examined_ids)
    expected_stats = _expected_stats(before.text(fl.STATS), stats, expected)

    candidate, _ = c.apply(raw, {"groups": ["animals"], "ids": list(ids), "flag": common_flag})
    result = fl.Save(candidate)
    if examined_ids and common_flag == 1:
        # One canonical engine append updates the linked counters once for either flag.
        text, raised = c._raise_flags(result.text(c.SEC), c.T_ANIMALS, examined_ids, 3)
        if raised != len(examined_ids):
            raise fl.FeatureError("write_failed", "The selected examined flags did not verify.")
        result.set_text(c.SEC, text)
    linked = fl.Stats(result.text(fl.STATS))
    checklist.refresh_overall(linked)
    result.set_text(fl.STATS, linked.apply()[0])
    built = result.build()
    checked = fl.Save(built)
    sections = list(before.secs)
    sections[before.index(c.SEC)] = expected_memory
    sections[before.index(fl.STATS)] = expected_stats
    if ([e[0] for e in checked.ents] != [e[0] for e in before.ents] or checked.secs != sections):
        raise fl.FeatureError("write_failed", "Animal sightings or linked stats did not verify.")
    return built


def stage_examinations(editor, changes, error):
    """Coalesce verified Seen-to-Examined choices without rebuilding per sighting."""
    candidates = [change for change in changes if change["mode"] == "memory_flag"
                  and change["section"].lower() == fl.hexid(c.SEC) and change["value"] is True]
    if not candidates or sum(e[0] == c.SEC for e in editor._save.ents) != 1:
        return set()
    save = editor._save
    memory = category_views.memory_flags(save, c.T_ANIMALS)
    menu, _ = _catalogs()
    parents=_variant_parents()
    supported=menu|parents.keys()
    direct = {path:(ident,flag) for ident,(flag,path) in memory.items() if ident in supported}
    selected, want = set(), set()
    for change in candidates:
        path = change["path"]
        if path not in direct:
            continue
        ident, flag = direct[path]
        if change["expected"] != [str(ident),flag]:
            raise error("stale_field", "The animal sighting changed. Reload before editing.")
        if flag == 1:
            selected.add(path)
            want.add(ident)
    if not selected:
        return selected
    paths = Counter("/".join(str(int(part)) if re.fullmatch(r"[0-9]{1,14}",part) else part
                             for part in change["path"].split("/")) for change in changes
                    if str(change.get("section") or "").lower().removeprefix("0x") == fl.hexid(c.SEC))
    if any(paths[path] != 1 for path in selected):
        raise error("bad_request", "Choose one edit for each examined flag.")
    original = save.text(c.SEC)
    changed,count = c._raise_flags(original,c.T_ANIMALS,want,3)
    if count != len(want):
        raise error("write_failed", "The examined flags could not be verified.")
    candidate = fl.Save(editor.working_path.read_bytes())
    candidate.set_text(c.SEC,changed)
    built = candidate.build()
    verified = fl.Save(built)
    after = category_views.memory_flags(verified,c.T_ANIMALS)
    expected = {ident:(3 if ident in want else flag,path) for ident,(flag,path) in memory.items()}
    if verified.secs != candidate.secs or after != expected:
        raise error("write_failed", "The examined flags could not be verified.")
    import animal_study
    labels={entry["hash"]:entry["label"] for entry in c.CANDIDATES[c.T_ANIMALS]}
    names=[]
    for ident in sorted(want):
        parent=parents.get(ident)
        if parent is None:
            names.append(labels.get(ident,"Animal"))
        else:
            ref=next((r for r in animal_study.catalog().get(fl.hexid(parent),[]) if r["id"]==fl.hexid(ident)),None)
            names.append(labels.get(parent,"Animal")+" · "+(ref["label"] if ref else "Variant record"))
    editor._commit(built,fl.hexid(c.SEC),"/animals-examined","Animals examined",[],names)
    return selected
