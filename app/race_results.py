"""Read race milestones without assigning ContentIds to Stats races."""
from collections import defaultdict
import json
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


def _milestones(text, offset, pool):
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
            state = "verified" if distinct <= MILESTONES.keys() else "unsupported"
            places = [name for key, name in MILESTONES.items() if key in distinct]
        records.append(dict(index=index, id=str(content), catalogued=content in CATALOGUED.get(pool, ()),
                            state=state, places=places))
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
    best_state, best = _read(_vc_best, save)
    return dict(state=state, pools=pools, vcBest=dict(state=best_state, records=best if best is not None else []))
