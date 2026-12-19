"""Saved shop and venue counters, identified by audited location qualifiers."""
from functools import lru_cache
import json
from pathlib import Path
import re

import category_views
import featurelib as fl
import gamelabels
import meanings
import robbery_fields


METRICS = {"numvisits": "Visits", "robbed": "Robberies"}
CATEGORIES = {
    "Bars & nightlife": {"bar", "bartankard", "nightclub", "stripclub"},
    "Clothing & footwear": {"clothesformal", "clothessports", "clothesthrift", "clothing", "shoe", "standaloneclothing"},
    "Electronics": {"electronics", "electronicspawn"},
    "Food & drink": {"deli", "drivethru", "fastfood", "foodtruck", "juicebar"},
    "Gun shops & ranges": {"ammunation", "shootingrange"},
    "Hair & tattoos": {"barber", "tattoo"},
    "Service counters": {"counter"},
    "Souvenirs & retail": {"bargainstore", "souvenir"},
    "Stalls & kiosks": {"kiosk"},
    "Vehicle services": {"autorepairgarage", "bikemodshop", "modshop", "payandspray"},
}
CATEGORY_BY_TYPE = {kind: name for name, types in CATEGORIES.items() for kind in types}


@lru_cache(maxsize=1)
def catalog():
    try:
        raw = json.loads(Path(__file__).with_name("shop_categories.json").read_text(encoding="utf8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(raw, dict) or any(not re.fullmatch(r"[0-9a-f]{8}", key) or type(kind) is not str
                                        or kind not in CATEGORY_BY_TYPE for key, kind in raw.items()):
        return {}
    robbery = robbery_fields.r
    excluded = {0, *robbery_fields.LOCATION_TABS}
    excluded.update(fl.h(robbery_fields.qualifier(tab)) for tab in robbery_fields.PAGES)
    excluded.update(fl.h(kind[0]) for kind in robbery.ALL_TYPES.values())
    rows = {}
    for key, kind in sorted(raw.items()):
        qualifier = int(key, 16)
        if qualifier in excluded:
            continue
        name = gamelabels.QUALIFIER_LABELS.get(qualifier) or meanings.QUALIFIER.get(qualifier) or "Unidentified venue"
        category = CATEGORY_BY_TYPE[kind]
        rows[qualifier] = dict(label=name, description=category, shopCategory=category, sectionName="Shops & venues")
    category_views.distinguish_records(rows.values())
    return rows


def _control(fields, duplicates, qualifier, base):
    cell = category_views.game_stat(fields, fl.STORY, duplicates, METRICS[base], base, "u32", qualifier)
    value = cell["value"]
    if type(value) is int and 0 <= value <= fl.M32:
        return dict(cell, mode="shop_stat")
    return None


def rows(editor):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = category_views.StatFields(editor)
    duplicates = category_views.duplicate_stat_keys(fields.stats)
    found = []
    for qualifier, record in catalog().items():
        values = [cell for base in METRICS if (cell := _control(fields, duplicates, qualifier, base)) is not None]
        if values:
            found.append(dict(record, values=values))
    return sorted(found, key=lambda row: row["label"].casefold())


def control(editor, path):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return None
    fields = category_views.StatFields(editor)
    parts = path.split("/")
    if len(parts) not in (6, 7) or not parts[-1].isdigit():
        return None
    group = fields.stats.groups.get(parts[3])
    index = int(parts[-1])
    if group is None or group["type"] != "u32" or index >= len(group["value"]):
        return None
    base = fields.stats.tables["base"][group["base"][index]]
    qualifier = fields.stats.tables["qual"][group["qual"][index]]
    if qualifier not in catalog():
        return None
    for key in METRICS:
        if fl.h(key) == base:
            cell = _control(fields, category_views.duplicate_stat_keys(fields.stats), qualifier, key)
            return cell if cell and cell["path"] == path else None
    return None
