"""Saved Story Recap counters, independent of mission completion records."""

import category_views as cv
import featurelib as fl


MODE = "mission_total"
BASE = fl.h("numcompleted")
FENCING = fl.h("fencemissions")
SHARED = {fl.h(key): label for key, label in (
    ("requiredmissions", "Required missions"),
    ("syntheticslabmissions", "Synthetics lab missions"),
    ("othermissions", "Other missions"),
    ("storymissions", "Story missions"),
)}
OWNERS = {fl.h(fl.STORY): "Total", 0x25350e5c: "Jason", 0xb3634b85: "Lucia"}
CONTACTS = {fl.h(owner): label for owner, label in (
    ("raul", "Raul"), ("tyrone", "Tyrone Russo"), ("moses", "Moses Watkins"), ("randy", "Randy Kozlov"),
)}


def _field(fields, duplicates, qualifier, owner, group, record, label):
    field = cv.game_stat(fields, owner, duplicates, label, BASE, "int32", qualifier)
    value = field["value"]
    if type(value) is not int or not 0 <= value <= fl.savedit.TYPE_RANGE["int32"][1]:
        return None
    return dict(field, mode=MODE, missionTotal=True, missionGroup=group, recordName=record)


def _shared_values(fields, duplicates, qualifier):
    identity = [(BASE, qualifier, owner) for owner in OWNERS]
    stats = [fields.stats.row(*key) for key in identity]
    ambiguous = any(key in duplicates for key in identity)
    linked = (not ambiguous and all(r and r["type"] == "int32" and type(r["value"]) is int
                                    and 0 <= r["value"] < 2**31 for r in stats)
              and [r["owner"] for r in stats] == [0, 2, 1]
              and len({r["group"] for r in stats}) == 1
              and stats[0]["value"] == stats[1]["value"] + stats[2]["value"])
    for owner, label in OWNERS.items():
        if ambiguous and label != "Total":
            continue
        field = _field(fields, duplicates, qualifier, owner, "Mission totals", SHARED[qualifier], label)
        if field:
            if linked and label != "Total":
                field["linkedTotal"] = True
            yield field


def _fence_value(fields, duplicates, owner):
    return _field(fields, duplicates, FENCING, owner, "Fence missions", CONTACTS[owner], "Missions completed")


def rows(editor):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = cv.StatFields(editor)
    duplicates = cv.duplicate_stat_keys(fields.stats)
    result = []
    for qualifier, label in SHARED.items():
        values = list(_shared_values(fields, duplicates, qualifier))
        if values:
            result.append(dict(label=label, description="Mission totals", sectionName="Story Recap",
                               missionGroup="Mission totals", values=values))
    for owner, label in CONTACTS.items():
        field = _fence_value(fields, duplicates, owner)
        if field:
            result.append(dict(label=label, description="Fence missions", sectionName="Story Recap",
                               missionGroup="Fence missions", values=[field]))
    return result


def control(editor, path):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return None
    fields = cv.StatFields(editor)
    parts = path.split("/")
    if len(parts) not in (6, 7) or not parts[-1].isdigit():
        return None
    group = fields.stats.groups.get(parts[3])
    index = int(parts[-1])
    if not group or index >= len(group["value"]) or group["type"] != "int32":
        return None
    tables = fields.stats.tables
    if tables["base"][group["base"][index]] != BASE:
        return None
    qualifier, owner = (tables[key][group[key][index]] for key in ("qual", "owner"))
    duplicates = cv.duplicate_stat_keys(fields.stats)
    if qualifier in SHARED and owner in OWNERS:
        return next((field for field in _shared_values(fields, duplicates, qualifier) if field["path"] == path), None)
    if qualifier == FENCING and owner in CONTACTS:
        field = _fence_value(fields, duplicates, owner)
        return field if field and field["path"] == path else None
    return None
