"""Saved lifetime money and purchase counters and their existing linked routes."""
import category_views
import featurelib as fl
import fencing
import meanings


EARNED = "lifetimemoneyearned"
SPENT = "lifetimemoneyspent"
LOST = "lifetimemoneylost"
PURCHASED = "numpurchased"
PURCHASE_GROUP = "Purchase counts"
GROUPS = {EARNED: "Earned", SPENT: "Spent", LOST: "Lost", PURCHASED: PURCHASE_GROUP}
BASES = {fl.h(base): base for base in GROUPS}
OWNERS = {fl.h(fl.STORY): "Total", fl.h("charjason"): "Jason", fl.h("charlucia"): "Lucia"}
CONTACTS = {
    "brian": ("Brian Heder", {"soldfence"}),
    "donnie": ("Donnie Carter", {"soldfence"}),
    "dunk": ("Dunk Porter", {"solddrugs", "soldjewelry", "soldcash", "soldfence"}),
    "moses": ("Moses Watkins", {"soldfence"}),
    "pilotpete": ("Pete Wozniak", set()),
    "randy": ("Randy Kozlov", {"soldfence"}),
    "raul": ("Raul", {"solddrugs", "soldjewelry", "soldcash", "soldvehicles", "soldfence"}),
    "tyrone": ("Tyrone Russo", {"solddrugs", "soldjewelry", "soldcash", "soldfence"}),
    "yasmani": ("Yasmani Cabrera", {"solddrugs", "soldjewelry", "soldcash", "soldfence"}),
}
CONTACT_OWNERS = {fl.h(owner): owner for owner in fencing.FENCES if owner in CONTACTS}
SALE_LINES = {qualifier: label.title() for qualifier, _, label in fencing.LINES.values()}
COLLECTION_SALES = {"soldkentontreasures": "Kenton", "soldsportscards": "Collectible Card Sets Found"}

LABELS = {
    EARNED: {
        0: "Total earned", "atm": "ATMs", "buckme": "BuckMe earnings", "interest": "BuckMe savings interest",
        "investment": "BuckMe savings deposits", "lockbox": "Lockboxes", "lootedpeds": "Looting",
        "pickups": "Found in the world", "robberies": "Robbery take", "safe": "Safes", "soldcash": "Marked bills fenced",
        "soldcollectibles": "Collectibles sold", "solddrugs": "Narcotics fenced", "soldfence": "Total fencing proceeds",
        "soldjewelry": "Jewelry fenced", "soldkentontreasures": "Kenton treasure sales", "soldsportscards": "Collectible card sales",
        "soldvehicles": "Vehicles fenced", "tasks": "Task rewards", "till": "Cash registers", "vault": "Vaults",
    },
    SPENT: {
        "activities": "Activities", "alcohol": "Alcohol", "ammo": "Ammunition", "armor": "Body armor",
        "clothes": "Clothing", "dances": "Dances", "drink": "Drinks", "explosives": "Explosives", "fastfood": "Fast food",
        "food": "Food", "fooddrinksnacks": "Food and drink", "grill": "Grillz", "hair": "Hair and facial hair",
        "makeup": "Makeup", "meleeweapon": "Melee weapons", "misc": "Miscellaneous spending", "nails": "Nail services",
        "parachute": "Parachutes", "piercings": "Piercings", "properties": "Garages", "roomservice": "Room service",
        "rydeme": "RydeMe trips", "snacks": "Snacks", "tattoos": "Tattoos", "taxis": "Taxi rides", "tickets": "Attraction tickets",
        "tipping": "Tips", "tippingdancer": "Dancer tips", "tippingdrivers": "Driver tips", "tippinghotel": "Hotel staff tips",
        "tippingwaiters": "Bar and waitstaff tips", "tollbooth": "Road tolls", "transport": "Public transport",
        "vehiclemaintenance": "Vehicle maintenance", "vehiclemods": "Vehicle modifications", "vehiclepurchases": "Vehicle purchases",
        "vehiclerecover": "Vehicle recovery", "vehiclerefuel": "Fuel and recharges", "vehicleregistration": "Vehicle registration",
        "vehiclerepairs": "Vehicle repairs and maintenance", "vehicles": "Vehicles", "weapons": "Weapons",
        "weaponsmods": "Weapon modifications", "zombix": "Zombix",
    },
    LOST: {
        0: "Total lost", "buckme": "BuckMe funds lost", "busted": "Lost on arrest", "mugged": "Mugging losses",
        "pocket": "Pocket cash lost", "respawn": "Respawn losses", "stashbag": "Impounded stash bag value lost", "wasted": "Lost on death",
    },
    PURCHASED: {
        "taxis": "Taxi rides", "transport": "Public transport", "rentals": "Vehicle rentals", "dances": "Dances",
        "rydeme": "RydeMe trips", "vehiclerecharge": "Vehicle recharges", "vehiclerecover": "Vehicle recoveries",
        "vehicleregistration": "Vehicle registrations", "vehiclerefuel": "Vehicle refuels",
    },
}
LABEL_BY_HASH = {base: {fl.h(key): (key, label) for key, label in labels.items()} for base, labels in LABELS.items()}
UNIDENTIFIED = {EARNED: "Unidentified earnings category", SPENT: "Unidentified spending category", LOST: "Unidentified loss category"}


def _existing_route(base, category, owner):
    if base != EARNED:
        return None
    name = CONTACT_OWNERS.get(owner)
    if name and category in CONTACTS[name][1]:
        return dict(area="contacts", query=CONTACTS[name][0], label="Open contact")
    if category == "soldkentontreasures" and OWNERS.get(owner) == "Total":
        return dict(area="contacts", query="Kenton Rees", label="Open contact")
    if category in COLLECTION_SALES or (category in SALE_LINES and OWNERS.get(owner) == "Total"):
        return dict(area="stats", tab="completion", query=SALE_LINES.get(category) or COLLECTION_SALES[category],
                    label="Open Completion")
    return None


def _linked(base, category, owner):
    return base == EARNED and (owner in CONTACT_OWNERS or category in SALE_LINES or category == "soldfence"
                               or category in COLLECTION_SALES)


def _linked_purchase_total(fields, duplicates, qualifier):
    base = fl.h(PURCHASED)
    identities = [(base, qualifier, fl.h(owner)) for owner in (fl.STORY, "charlucia", "charjason")]
    if any(key in duplicates for key in identities):
        return False
    records = [fields.stats.row(*key) for key in identities]
    if not all(row and row["type"] == "u32" and type(row["value"]) is int
               and 0 <= row["value"] <= fl.M32 for row in records):
        return False
    total, lucia, jason = records
    return (total["group"] == lucia["group"] == jason["group"]
            and [row["owner"] for row in records] == [0, 1, 2]
            and total["value"] == lucia["value"] + jason["value"])


def _cell(fields, duplicates, base, qualifier, owner):
    if base == PURCHASED:
        category = LABEL_BY_HASH[base].get(qualifier)
        if category is None:
            return None
        _, label = category
        field = category_views.game_stat(fields, owner, duplicates, OWNERS[owner], base, "u32", qualifier)
        value = field["value"]
        if type(value) is not int or not 0 <= value <= fl.M32:
            return None
        item = dict(field, mode="money_stat", value=str(value), unit="", recordName=label,
                    purchaseCount=True, sourcePath=field["path"])
        if owner != fl.h(fl.STORY) and _linked_purchase_total(fields, duplicates, qualifier):
            item["linkedTotal"] = True
        return item
    category, label = LABEL_BY_HASH[base].get(qualifier, (None, meanings.QUALIFIER.get(qualifier, UNIDENTIFIED[base])))
    owner_label = OWNERS.get(owner, "Proceeds")
    field = category_views.game_stat(fields, owner, duplicates, owner_label, base, "int64", qualifier)
    value = field["value"]
    if type(value) is not int or not 0 <= value <= fl.savedit.TYPE_RANGE["int64"][1]:
        return None
    route = _existing_route(base, category, owner)
    if route or _linked(base, category, owner):
        return dict(label=owner_label, value=str(value), type="integer", unit="money", readOnly=True,
                    sourcePath=field["path"], hint="Linked sale record", **({"moneySource": route} if route else {}))
    return dict(field, mode="money_stat", unit="money", value=str(value), recordName=label)


def rows(editor):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = category_views.StatFields(editor)
    duplicates = category_views.duplicate_stat_keys(fields.stats)
    keys = sorted({(base, q, owner if owner in CONTACT_OWNERS else None) for bhash, q, owner in fields.stats.where
                   if (base := BASES.get(bhash)) and (owner in OWNERS or (base == EARNED and owner in CONTACT_OWNERS))
                   and (base != PURCHASED or q in LABEL_BY_HASH[PURCHASED])},
                  key=lambda key: (key[0], key[1], key[2] or 0))
    result = []
    for base, qualifier, contact in keys:
        values = [cell for owner in ((contact,) if contact else OWNERS)
                  if (cell := _cell(fields, duplicates, base, qualifier, owner)) is not None]
        if not values:
            continue
        label = values[0]["recordName"] if base == PURCHASED else LABEL_BY_HASH[base].get(
            qualifier, (None, meanings.QUALIFIER.get(qualifier, UNIDENTIFIED[base])))[1]
        group = GROUPS[base]
        description = group
        if contact:
            description = label
            label = CONTACTS[CONTACT_OWNERS[contact]][0]
            group = "Contact sales"
        result.append(dict(label=label, description=description, editGroup=group, sectionName="Money history", values=values))
    category_views.distinguish_records(result)
    order = (*GROUPS.values(), "Contact sales")
    return sorted(result, key=lambda row: (order.index(row["editGroup"]), row["label"].casefold(), row["description"].casefold()))


def control(editor, path):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return None
    fields = category_views.StatFields(editor)
    parts = path.split("/")
    if len(parts) not in (6, 7) or not parts[-1].isdigit():
        return None
    group = fields.stats.groups.get(parts[3])
    index = int(parts[-1])
    if group is None or group["type"] not in ("int64", "u32") or index >= len(group["value"]):
        return None
    base = BASES.get(fields.stats.tables["base"][group["base"][index]])
    owner = fields.stats.tables["owner"][group["owner"][index]]
    if not base or owner not in OWNERS:
        return None
    qualifier = fields.stats.tables["qual"][group["qual"][index]]
    field = _cell(fields, category_views.duplicate_stat_keys(fields.stats), base, qualifier, owner)
    return field if field and field.get("path") == path else None
