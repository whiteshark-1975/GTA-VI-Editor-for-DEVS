"""Independent favorite records by their saved category and owner."""

import category_views as cv
import featurelib as fl


MODE = "favorite_stat"
OWNERS = {fl.h(fl.STORY): "Total", 0x25350e5c: "Jason", 0xb3634b85: "Lucia"}
ALL = tuple(OWNERS)
PERSONAL = ALL[1:]
TOTAL = ALL[:1]
ID = ("favoriteid",)
LABEL = (*ID, "favoritelabel")
TIME = (*LABEL, "favoritetime")
WEAPON = (*LABEL, "favoritekills", "favoriteheldduration")
FIELDS = {
    "favoriteid": ("Saved ID", "u32"),
    "favoritelabel": ("Saved label ID", "u32"),
    "favoritetime": ("Time · raw", "int64"),
    "favoritekills": ("Kills", "int32"),
    "favoriteheldduration": ("Held time · raw", "int64"),
}
BASES = {fl.h(name): name for name in FIELDS}
# Each category/owner/base combination below is present on the real save
# fixtures. Arcade-owned records have separate controls.
CATEGORIES = {fl.h(name): (name, label, group, owners, fields)
              for name, label, group, owners, fields in (
    ("vehicle", "Vehicle", "Vehicles", ALL, TIME),
    ("landcraft", "Land vehicle", "Vehicles", ALL, TIME),
    ("watercraft", "Watercraft", "Vehicles", ALL, TIME),
    ("aircraft", "Aircraft", "Vehicles", ALL, TIME),
    ("weapon", "Weapon", "Weapons", ALL, WEAPON),
    ("food", "Food", "Food and drinks", ALL, ID),
    ("drink", "Drink", "Food and drinks", ALL, ID),
    ("alcoholicdrink", "Alcoholic drink", "Food and drinks", ALL, ID),
    ("cafe", "Café", "Shops and venues", TOTAL, ID),
    ("bar", "Bar", "Shops and venues", TOTAL, ID),
    ("gunshop", "Gun shop", "Shops and venues", TOTAL, ID),
    ("clothingshop", "Clothing shop", "Shops and venues", TOTAL, ID),
    ("hairshop", "Hair shop", "Shops and venues", TOTAL, ID),
    ("tattooshop", "Tattoo shop", "Shops and venues", TOTAL, ID),
    ("modshop", "Mod shop", "Shops and venues", TOTAL, ID),
    ("ganglocation", "Gang location", "Activities", TOTAL, ID),
    ("robbery", "Robbery", "Activities", TOTAL, LABEL),
    ("exercise", "Exercise", "Health and exercise", ALL, TIME),
    ("healthstate", "Health state", "Health and exercise", PERSONAL, TIME),
)}


def _field(fields, duplicates, qualifier, owner, base):
    token, category, group, _, _ = CATEGORIES[qualifier]
    label, kind = FIELDS[base]
    field = cv.game_stat(fields, owner, duplicates, label, base, kind, qualifier)
    value = field["value"]
    if type(value) is not int or not 0 <= value <= fl.savedit.TYPE_RANGE[kind][1]:
        return None
    who = OWNERS[owner]
    field.update(mode=MODE, recordName=f"{category} · {who}", favoriteField=base,
                 favoriteCategory=token, favoriteOwner=who, favoriteGroup=group)
    if kind == "int64":
        field.update(value=str(value), hint="Raw saved time. Its unit has not been verified.")
    return field


def rows(editor):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    import favorite_catalog

    fields = cv.StatFields(editor)
    duplicates = cv.duplicate_stat_keys(fields.stats)
    result = []
    for q, (token, label, group, owners, bases) in CATEGORIES.items():
        for owner in owners:
            values = [field for base in bases if (field := _field(fields, duplicates, q, owner, base)) is not None]
            if values:
                result.append(dict(label=label, description=OWNERS[owner], sectionName="Favorites", editGroup=group,
                                   favoriteCategory=token, favoriteOwner=OWNERS[owner], favoriteGroup=group,
                                   tab="favorites", values=values))
    favorite_catalog.decorate(editor, result)
    return result


def control(editor, path):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return None
    fields = cv.StatFields(editor)
    parts = path.split("/")
    if len(parts) not in (6, 7) or not parts[-1].isdigit():
        return None
    records = fields.stats.groups.get(parts[3])
    index = int(parts[-1])
    if records is None or index >= len(records["value"]):
        return None
    tables = fields.stats.tables
    qualifier = tables["qual"][records["qual"][index]]
    owner = tables["owner"][records["owner"][index]]
    base = BASES.get(tables["base"][records["base"][index]])
    category = CATEGORIES.get(qualifier)
    if category is None or owner not in category[3] or base not in category[4]:
        return None
    field = _field(fields, cv.duplicate_stat_keys(fields.stats), qualifier, owner, base)
    return field if field and field["path"] == path else None
