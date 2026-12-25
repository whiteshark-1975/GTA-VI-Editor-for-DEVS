"""Read race and range milestones with exact typed ContentId identities."""
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
import re

import activities2 as a
import featurelib as fl


VENUES = (
    ("vcgroup", a.VC_POOL_ID, "Hit 'n' Run VC"),
    ("lcgroup", a.LC_POOL_ID, "Animal Crackers"),
    ("gellhornracewaygroup", a.GELLHORN_POOL_ID, "Gellhorn International Raceway"),
    ("hamletboonespeedwaygroup", fl.h("hamletracing"), "Boone Speedway"),
    ("ambrosiagroup", fl.h("ambrosiaracing"), "Ambrosia Raceway Park"),
    ("thrillbillymudclubgroup", a.OFFROAD_POOL_ID, "Thrillbilly Mud Club"),
)
CATALOGUED = {pool: frozenset(ids) for pool, _, _, ids in a.RACE_CONTENT}
PLACES = {a.FIRST: "First", a.SECOND: "Second", a.THIRD: "Third", a.FINISHED: "Finished"}
MILESTONES = {**PLACES, fl.h("dnf"): "DNF", fl.h("failed"): "Failed"}
RANGE_MILESTONES = dict(zip(a.RANGE_PLACES, ("Finished", "Bronze", "Silver", "Gold"), strict=True))
RACE_POOL_LABELS = {
    0x84f50707: ("Hit 'n' Run VC", "Hit 'n' Run VC"),
    0xbaa70621: ("Animal Crackers", "Animal Crackers"),
    0x1db1d389: ("Boone Speedway", "Boone Speedway"),
    0x5817eb3f: ("Ambrosia Raceway Park", "Ambrosia Raceway Park"),
    0x9ec1083f: ("Thrillbilly Mud Club", "Thrillbilly Mud Club"),
    0xbfaffcf7: ("Gellhorn International Raceway", "Gellhorn · Five-course pool"),
    0x1f34d7c2: ("Gellhorn International Raceway", "Gellhorn · CCW pool"),
    0xb787ddc5: ("Gellhorn International Raceway", "Gellhorn · Three-course pool"),
}


@lru_cache(maxsize=1)
def activity_identities():
    path = Path(__file__).with_name("activity-content-identities.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []


@lru_cache(maxsize=1)
def race_stat_identities():
    return {r["qualifier"]: r for r in activity_identities() if r["kind"] == "Race" and r["qualifier"]}


@lru_cache(maxsize=1)
def content_identities():
    return {(int(r["pool"], 16), int(r["content"])): r for r in activity_identities()}
VC_BEST_KEYS = frozenset(a.VC_BEST)

# ScriptPersistent.RaceChallenge score_key entries in the save-library hash catalog.
TRIAL_MAP_KEYS = {fl.h(qualifier): key for qualifier, key in (
    ("mudclubmudovalambienttimetrial", 0xa3ca2e98),   # acrc_tmc_oval
    ("hamletambienttimetrial", 0x6366ba65),           # acrc_ham_track
    ("ambrosiaambienttimetrial", 0xa12fb8e9),         # acrc_amb_track
    ("mudclubmxambienttimetrial", 0xaad39990),        # acrc_tmc_mx
    ("gellhornracewayambienttimetrial", 0x3740a1c1),  # acrc_gr_track
    ("gellhornracewaydragstrip", 0x88bf5d7b),         # acrc_gr_drag
    ("mountkalagadownhillmtb", 0x64b79a65),          # acrc_mk_dwn
    ("hamletbackyardbmx", 0xc3de0511),               # acrc_ham_bmx
    ("waningsandsmx", 0x0cd2f333),                   # acrc_ws_track
    ("mudclubairtime", 0x889230e4),                  # acrc_tmc_jump
    ("mudclubhillclimb", 0xfbf1d0c7),                # acrc_tmc_hill
    ("mudclubswamprun", 0x588d7b11),                 # acrc_tmc_swmp
    ("mudclubdragstrip", 0x20d51907),                # acrc_tmc_drag
)}


class _Missing(KeyError):
    pass


class _Ambiguous(ValueError):
    pass


def _read(reader, *args):
    try:
        return "available", reader(*args)
    except _Missing:
        return "missing", None
    except _Ambiguous:
        return "ambiguous", None
    except (fl.money.SaveError, ValueError, TypeError, KeyError, IndexError):
        return "unsupported", None


def _section(save, key):
    matches = sum(entry[0] == key for entry in save.ents)
    if matches == 0:
        raise _Missing(key)
    if matches > 1:
        raise _Ambiguous(key)
    return save.text(key)


def _member(text, offset, key):
    found = [(start, end) for name, start, end in fl.members(text, offset) if name == key]
    if not found:
        raise _Missing(key)
    if len(found) != 1:
        raise _Ambiguous(key)
    return found[0]


def _hex(text, span):
    key = json.loads(text[slice(*span)])
    if not isinstance(key, str) or not re.fullmatch(r"(?:0x)?[0-9a-f]{8}", key, re.I):
        raise ValueError("Invalid record key")
    return int(key, 16)


def _pool_index(save):
    text = _section(save, a.POOLS)
    root = _member(text, 0, fl.CODE)[0]
    block = _member(text, root, fl.key(a.POOLS))[0]
    array = _member(text, block, fl.key(a.K_POOL_STATES))[0]
    offsets = defaultdict(list)
    for start, _ in fl.elements(text, array):
        offsets[_hex(text, _member(text, start, "$key"))].append(start)
    return text, offsets


def _milestones(text, offset, pool, allowed=MILESTONES):
    array, _ = _member(text, offset, fl.key(a.K_CONTENT_UNLOCKS))
    for start, _ in fl.elements(text, array):
        content = json.loads(text[slice(*_member(text, start, fl.key(a.K_CONTENT_ID)))])
        if type(content) is not int or not 0 <= content < 2**64:
            raise ValueError("Invalid unsigned ContentId")
        unlock, _ = _member(text, start, fl.key(a.K_UNLOCK))
        _hex(text, _member(text, unlock, "$data"))

    grouped = defaultdict(list)
    pairs, _ = a._pool_pairs(text, offset)
    for content, unlock in pairs:
        grouped[content].append(unlock)
    records = []
    for index, (content, unlocks) in enumerate(sorted(grouped.items()), 1):
        distinct = set(unlocks)
        if len(distinct) != len(unlocks):
            state, places = "ambiguous", []
        else:
            state = "verified" if distinct <= allowed.keys() else "unsupported"
            places = [name for key, name in allowed.items() if key in distinct]
        identity = content_identities().get((pool, content))
        records.append(dict(index=index, id=str(content), catalogued=content in CATALOGUED.get(pool, ()),
                            state=state, places=places, name=identity["name"] if identity and identity["name"] else None,
                            poolLabel=RACE_POOL_LABELS.get(pool, (None, None))[1]))
    return records


def _persistent_int_rows(save):
    text = _section(save, a.SCRIPT_PERSISTENT)
    root = _member(text, 0, fl.key(0x24d043f2))[0]
    block = _member(text, root, fl.key(a.SCRIPT_PERSISTENT))[0]
    persistent = _member(text, block, fl.key(0x45a134ec))[0]
    array = _member(text, persistent, fl.key(0x0924889d))[0]
    for offset, _ in fl.elements(text, array):
        key_start, _ = _member(text, offset, fl.key(0x6098a50e))
        key = _hex(text, _member(text, key_start, "$data"))
        yield text, offset, key


def _trial_map_records(save):
    qualifiers = {key: qualifier for qualifier, key in TRIAL_MAP_KEYS.items()}
    records = defaultdict(list)
    for text, offset, key in _persistent_int_rows(save):
        if key in qualifiers:
            records[qualifiers[key]].append(_read(_trial_map_record, text, offset)[1])
    return {qualifier: matches[0] for qualifier, matches in records.items()
            if len(matches) == 1 and matches[0] is not None}


def _trial_map_record(text, offset):
    start, end = _member(text, offset, fl.key(0xf4e53011))
    value = json.loads(text[start:end])
    if type(value) is not int or not 0 <= value < 2**63:
        raise ValueError("Invalid map trial best")
    return start, end, value


def trial_map_records(save):
    """Verified existing score or time integers, with byte spans for edits."""
    return _read(_trial_map_records, save)[1] or {}


def _vc_best(save):
    results = defaultdict(list)
    for text, offset, key in _persistent_int_rows(save):
        if key in VC_BEST_KEYS:
            state, value = _read(_best_place, text, offset)
            results[key].append((state, value))
    rows = []
    for index, (key, values) in enumerate(sorted(results.items()), 1):
        state, place = values[0] if len(values) == 1 else ("ambiguous", None)
        rows.append(dict(index=index, id=str(key), state="verified" if state == "available" else state, place=place))
    return rows


def _best_place(text, offset):
    value = json.loads(text[slice(*_member(text, offset, fl.key(0xf4e53011)))])
    if type(value) is not int or not -(2**31) <= value <= fl.M32 or (value & fl.M32) not in PLACES:
        raise ValueError("Unverified best finish")
    return PLACES[value & fl.M32]


def inspect(save):
    """Return verified independent race-pool milestones and VC best-finish records."""
    state, data = _read(_pool_index, save)
    pools = []
    for venue, pool, label in VENUES:
        present, pool_state, records = None, state, []
        if data is not None:
            text, offsets = data
            matches = offsets.get(pool, ())
            present = bool(matches)
            if not matches:
                pool_state = "absent"
            elif len(matches) > 1:
                pool_state = "ambiguous"
            else:
                result, rows = _read(_milestones, text, matches[0], pool)
                pool_state = {"available": "present", "missing": "unsupported"}.get(result, result)
                records = rows if rows is not None else []
        pools.append(dict(venue=venue, poolId=str(pool), label=label, state=pool_state,
                          present=present, records=records))
    additional = []
    if data is not None:
        text, offsets = data
        for pool in (0x1f34d7c2, 0xb787ddc5):
            matches = offsets.get(pool, ())
            status, records = _read(_milestones, text, matches[0], pool) if len(matches) == 1 else (
                "ambiguous" if matches else "absent", None)
            additional.append(dict(label=RACE_POOL_LABELS[pool][1], state="present" if status == "available" else status,
                                   records=records or []))
    best_state, best = _read(_vc_best, save)
    return dict(state=state, pools=pools, additionalPools=additional, vcBest=dict(state=best_state, records=best if best is not None else []))


def range_tier_results(save):
    state, data = _read(_pool_index, save)
    if data is None:
        return {}
    text, offsets = data
    result = {}
    for pool in a.RANGE_CONTENT:
        matches = offsets.get(pool, ())
        status, rows = _read(_milestones, text, matches[0], pool, {**RANGE_MILESTONES, fl.h("dnf"): "DNF", fl.h("failed"): "Failed"}) if len(matches) == 1 else (
            "ambiguous" if matches else "absent", None)
        by_content = {r["id"]: r for r in rows or []}
        for (p, content), identity in content_identities().items():
            if p != pool or identity["kind"] != "Range" or content not in a.RANGE_CONTENT[pool]:
                continue
            row = by_content.get(str(content))
            key = identity["owner"], identity["qualifier"]
            result[key] = dict(state=row["state"] if row else "verified" if status == "available" else status,
                               places=[p for p in row["places"] if p in RANGE_MILESTONES.values()] if row else [],
                               history=[p for p in row["places"] if p in ("DNF", "Failed")] if row else [])
    return result


RANGE_MATCH_MODE = "range_milestone_match"


def range_match_controls(save, results=None):
    import category_views as cv
    results = range_tier_results(save) if results is None else results
    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        return {}
    stats = fl.Stats(save.text(fl.STATS))
    duplicates = cv.duplicate_stat_keys(stats)
    controls = {}
    for (owner, tier), result in results.items():
        key = (fl.h("highestmedal"), int(tier, 16), int(owner, 16))
        saved = stats.row(*key)
        if (result["state"] != "verified" or key in duplicates or not saved or saved["type"] != "u8"
                or type(saved["value"]) is not int or saved["value"] not in range(1, 5)):
            continue
        medal = saved["value"]
        places = list(RANGE_MILESTONES.values())[:medal]
        if not set(result["places"]) < set(places):
            continue
        controls[owner, tier] = dict(section=fl.hexid(a.POOLS), path=f"/range-match/{owner}/{tier}",
                                     mode=RANGE_MATCH_MODE, value=True,
                                     expected=dict(medal=medal, places=result["places"], history=result["history"]),
                                     missing=[place for place in places if place not in result["places"]])
    return controls


def apply_range_matches(stage, original, changes, error):
    prior = range_match_controls(fl.Save(original))
    current = range_match_controls(stage._save)
    targets = {control["path"]: (key, control) for key, control in prior.items()}
    save = fl.Save(stage.working_path.read_bytes())
    text, offsets = _pool_index(save)
    additions = defaultdict(list)
    effects = []
    for edit in changes:
        pair = targets.pop(edit["path"], None)
        if not pair or edit["section"] != fl.hexid(a.POOLS) or edit["value"] is not True:
            raise error("stale_field", "Review the saved range milestone again.")
        key, control = pair
        if control != current.get(key) or control["expected"] != edit["expected"]:
            raise error("stale_field", "Apply medal changes separately and review the saved milestones again.")
        (pool, content), identity = next((pair, r) for pair, r in content_identities().items()
                                          if (r["owner"], r["qualifier"]) == key and r["kind"] == "Range")
        additions[pool].extend((content, code) for code, label in RANGE_MILESTONES.items() if label in control["missing"])
        effects.append(identity["name"] + " · Added " + ", ".join(control["missing"]))
    for pool, new in additions.items():
        pairs, array = a._pool_pairs(text, offsets[pool][0])
        if any(pair in pairs for pair in new):
            raise error("stale_field", "The saved range milestone changed.")
        text = a._append(text, array, [a._pair_json(*pair) for pair in new])
        save.set_text(a.POOLS, text)
        text, offsets = _pool_index(save)
        confirmed, _ = a._pool_pairs(text, offsets[pool][0])
        if confirmed != pairs + new:
            raise error("write_failed", "Range milestones could not be verified.")
    built = save.build()
    if fl.Save(built).secs != save.secs:
        raise error("write_failed", "Range milestones could not be verified.")
    stage._commit(built, fl.hexid(a.POOLS), "/range-match", "Range milestones matched", None, effects)
    return effects
