"""Verified add-only support for Dre’Quan’s SNOOP Dubsta."""

from collections import Counter
import json
import struct

import garage_studio_engine as garage
import garage_records as records

MODEL = 0x462FE277
PRESET = 0x25520C8F
VALUE = "462fe277:25520c8f"
NAME = "Dre’Quan’s Widebody Dubsta · SNOOP"
PLATE = "   SNOOP"
SPECIAL = {0x6B73F22B: ("edition", 1), 0x01C675FB: ("safehouse", 3)}
ERRORS = (garage.fl.FeatureError, garage.money.SaveError, ValueError, TypeError,
          KeyError, IndexError, AttributeError, OverflowError, struct.error)


def recipe():
    info = garage.standout.recipe(MODEL, PRESET)
    if not info or info["saved_preset"] != PRESET or info["checksum"] != 0x3A8DDBC6:
        raise garage.fl.FeatureError("invalid_standout")
    result = garage._standout_build(MODEL, PRESET, info)
    if (garage.REGISTRATION_ITEM, garage.S_REGISTRATION, True) not in result["children"]:
        raise garage.fl.FeatureError("invalid_standout")
    return result


def matches(car, build):
    return car["preset"] == PRESET or (car["model"] == MODEL and car["raw"] and
                                      tuple(garage.record_words(car["raw"]) or ()) == build["parts"])


def allows_special(add, location, index, view, matches_site):
    """Narrow core writer exception. All normal slot and inventory guards still run."""
    build = add["standout"]
    pid = location["pid"]
    return (build["model"] == MODEL and build["preset"] == PRESET and add.get("plate") == PLATE.encode("ascii")
            and (location["kind"], location["capacity"]) == SPECIAL.get(pid)
            and type(index) is int and location["row"] is not None and not location["ambient"] and len(matches_site) == 1
            and not add.get("mods") and not add.get("mmswap") and "bulletproof" not in add
            and not add.get("spot_auto") and add.get("owner", 0) == 0
            and pid in view["owned"] and garage._spot_id(pid, False, index) in spaces(view))


def _verified_spaces(view, siblings, indoor, taken):
    pid = indoor["pid"]
    for loc in siblings:
        for row in view["kids"].get(loc["row"]["guid"], ()):
            if row["list"] != 2:
                return ()
            columns = row["cols"]
            index = garage.SPOT_INDEX.get(row["slot"])
            if (index is None or index >= loc["capacity"] or columns[garage.V_PROP] & garage.M32 != pid
                    or columns[garage.V_PARK] & garage.M32 != row["slot"]):
                return ()
    if any((row["cols"][garage.V_PROP] & garage.M32) == pid
           and (row["cols"][garage.V_PARK] & garage.M32) not in garage.SPOT_INDEX
           for row in view["vehicles"]):
        return ()
    return (index for index in range(indoor["capacity"]) if (pid, False, index) not in taken)


def spaces(view):
    garages = garage._garages(view)
    interiors = Counter(loc["pid"] for loc in garages if not loc["ambient"])
    property_rows = Counter(row["item"] for row in view["rows"]
                            if row["list"] == 1 and row["slot"] == garage.S_PROPERTY
                            and row["parent_guid"] in (view["storage"]["guid"], view["impound"]["guid"]))
    taken = garage._taken(view)
    out = set()
    for loc in garages:
        pid = loc["pid"]
        if (loc["ambient"] or loc["row"] is None or pid in garage.NOT_IN_GAME
                or interiors[pid] != 1 or property_rows[pid] != 1
                or garage.PROPERTIES[pid]["layout"] != "game"
                or view["owned"][pid]["row"]["parent_guid"] != view["storage"]["guid"]):
            continue
        if loc["kind"] != "garage" and (loc["kind"], loc["capacity"]) != SPECIAL.get(pid):
            continue
        siblings = [site for site in garages if site["pid"] == pid]
        out.update(garage._spot_id(pid, False, index) for index in _verified_spaces(view, siblings, loc, taken))
    return out


def _unique_sections(save):
    counts = Counter(row[0] for row in save.ents)
    return all(counts[section] == 1 for section in (garage.SEC_INV, garage.SEC_VEH, garage.fl.STATS, garage.SEC_TRACK))


def available(save, view, cars):
    if not _unique_sections(save):
        return set()
    try:
        build = recipe()
        return set() if any(matches(car, build) for car in cars.values()) else spaces(view)
    except ERRORS:
        return set()


def _linked_effects(data, before):
    import checklist
    import vehicles_compendium as vehicles

    stats = garage.fl.Stats(before.text(garage.fl.STATS))
    key = tuple(garage.J(part) for part in ("ownednow", "dubsta_base_spec", garage.fl.STORY))
    entries = sum(
        key == tuple(stats.tables[column][index] for column, index in zip(("base", "qual", "owner"), indices))
        for group in stats.groups.values()
        for indices in zip(group["base"], group["qual"], group["owner"], strict=True)
    )
    if entries > 1:
        raise garage.fl.FeatureError("verify_failed")
    owner = stats.row(*key)
    working = before
    if owner is not None and owner["type"] == "bool" and owner["value"] is False:
        stats.set(*key[:2], True, "Dubsta owned now", key[2])
        working = garage.fl.Save(data)
        working.set_text(garage.fl.STATS, stats.apply()[0])
    if sum(row[0] == vehicles.SEC for row in working.ents) != 1:
        raise garage.fl.FeatureError("verify_failed")
    if vehicles.key_of("dubsta") in vehicles._listed(working.text(vehicles.SEC)):
        return working
    if sum(row[0] == vehicles.challenges.SEC for row in working.ents) != 1:
        raise garage.fl.FeatureError("verify_failed")
    learned, log = vehicles.apply(working.build(), {"count": "all", "models": ["dubsta"]})
    if not any(row.get("what") == "compendium_vehicles" and row.get("added") == 1 for row in log):
        raise garage.fl.FeatureError("verify_failed")
    linked, _ = checklist.apply(learned, {"overall": "recompute"})
    return garage.fl.Save(linked)


def verify_target(save, view, cars, spot, build):
    targets = [(guid, car) for guid, car in cars.items() if matches(car, build)]
    if len(targets) != 1:
        raise garage.fl.FeatureError("verify_failed")
    guid, car = targets[0]
    root = garage._s64(int(guid, 16))
    children = view["kids"].get(root, [])
    plate = garage.record_plate(car["raw"])
    entries = garage.fl.payload(save.text(garage.SEC_VEH), garage.SEC_VEH)[garage.K_RECORDS]
    if (not car["linked"] or not car["unique"] or not car["parked"] or car["flags"] != garage.PARKED_BITS
            or car["spot"] != spot or car["model"] != MODEL or car["preset"] != PRESET or car["owner"] != 0
            or struct.unpack_from("<I", car["raw"], 16)[0] != build["spec"]
            or tuple(garage.record_words(car["raw"]) or ()) != build["parts"]
            or not plate or plate[2] != PLATE.encode("ascii")
            or set(build["parts"]) & garage.gpl.PLATE_TEXT_WORDS
            or car["serial"] in garage._tracked_serials(json.loads(save.text(garage.SEC_TRACK)))
            or root in garage._car_trackers(view, entries)
            or Counter((row["item"], row["slot"], row["eq"]) for row in children) != Counter(build["children"])
            or any(row["qty"] != 1 or row["list"] != 1 for row in children)):
        raise garage.fl.FeatureError("verify_failed")
    return root, children, car["key"], entries


def add(data, spot):
    before = garage.fl.Save(data)
    if not _unique_sections(before):
        raise garage.fl.FeatureError("garage_layout")
    view = garage._view(before.text(garage.SEC_INV))
    old_cars, _ = records.inspect(data)
    build = recipe()
    if any(matches(car, build) for car in old_cars.values()) or spot not in spaces(view):
        raise garage.fl.FeatureError("bad_spot")
    result, _ = garage.apply(data, {"experimental": True, "add": [
        {"model": "462fe277", "standout": "25520c8f", "record": "donor", "spot": spot, "plate": PLATE}
    ]})
    after = garage.fl.Save(result)
    new_view = garage._view(after.text(garage.SEC_INV))
    new_cars, _ = records.inspect(result)
    root, children, key, new_records = verify_target(after, new_view, new_cars, spot, build)
    linked = _linked_effects(data, before)
    old_records = garage.fl.payload(before.text(garage.SEC_VEH), garage.SEC_VEH)[garage.K_RECORDS]
    if ([row[:3] for row in before.ents] != [row[:3] for row in after.ents]
            or [row[:3] for row in before.ents] != [row[:3] for row in linked.ents]
            or any(a != b for row, a, b in zip(after.ents, after.secs, linked.secs, strict=True)
                   if row[0] not in (garage.SEC_INV, garage.SEC_VEH))
            or view["owned"] != new_view["owned"]
            or any(new_view["by_guid"].get(guid) != row for guid, row in view["by_guid"].items())
            or any(new_cars.get(guid) != car for guid, car in old_cars.items())
            or len(new_cars) != len(old_cars) + 1
            or len(new_records) != len(old_records) + 1 or new_records[:-1] != old_records
            or new_records[-1][garage.K_REC_ID] & garage.M32 != key
            or new_view["by_guid"].keys() - view["by_guid"].keys() != {root, *(row["guid"] for row in children)}):
        raise garage.fl.FeatureError("verify_failed")
    return result
