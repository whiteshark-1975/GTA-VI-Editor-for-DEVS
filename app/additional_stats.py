"""Independently stored Stats with verified identities outside the primary forms."""
from collections import defaultdict
import re

import category_views as cv
import equipment_inventory
import featurelib as fl
from travel_history import distance_text, distance_value


MODE = "additional_stat"
SECTION = fl.hexid(fl.STATS)
TOTAL = (fl.h(fl.STORY), "Total")
OWNERS = (TOTAL, (0x25350E5C, "Jason"), (0xB3634B85, "Lucia"))
READ_ERRORS = (fl.money.SaveError, fl.FeatureError, ValueError, TypeError, IndexError, KeyError)
BOUNDS = {**fl.savedit.TYPE_RANGE, "u8": (0, 255)}

ALL_STATS = ("stats", "all-stats")
MONEY = ("stats", "money-history")
COMBAT = ("stats", "combat")
WANTED = ("stats", "wanted")
TRAVEL = ("stats", "travel")
FAVORITES = ("stats", "favorites")
DRIVING = ("vehicles", "driving-history")
FISHING = ("animals", "fishing")

SHOPS = (
    ("tattoo", "Tattoo shops"), ("clothingitems", "Clothing items"), ("modshop", "Modification shops"),
    ("weaponsshop", "Weapon shops"), ("barber", "Barbers"), (0xA6C3A1AF, "Unidentified shop type"),
    (0xDC73FF17, "Convenience stores"),
)
STATIONS = {
    str(0x5869FB39): "The Chamber 106.6",
    str(0xA7E557A1): "VCRR",
    str(0xFD094486): "Thrillbilly Mud Club Radio",
}
RADIO_CHOICES = {
    fl.h("mostfavoritestation"): STATIONS,
    fl.h("leastfavoritestation"): {"0": "No station ID stored", **STATIONS},
}
REGISTRY = {}


def _register(route, group, label, base, qualifier, kind, unit=None, owners=(TOTAL,), developer=False):
    for owner, owner_label in owners:
        key = (fl.h(base), fl.h(qualifier) if qualifier else 0, owner)
        assert key not in REGISTRY
        name = f"{label} · {owner_label}" if len(owners) > 1 else label
        REGISTRY[key] = (route, group, name, kind, unit, developer,
                         base if type(base) is str else None,
                         qualifier if type(qualifier) is str else None, owner_label)


for base, group, kind, unit in (
    ("moneyspentinshoptypeatonce", "Shop spending at once", "int64", "money"),
    ("itemboughtcount", "Items bought", "u32", None),
    ("lifetimemoneyspentinshoptype", "Lifetime shop spending", "int64", "money"),
):
    for qualifier, label in SHOPS:
        _register(MONEY, group, label, base, qualifier, kind, unit)
_register(MONEY, "Bank history", "Highest recorded bank balance", "bankmoneymax", 0, "int64", "money")

for qualifier, label in (
    ("watercraft", "Watercraft"), ("law", "Law enforcement"), ("aircraft", "Aircraft"),
    ("landcraft", "Landcraft"), ("lawk9policeunit", "Police K-9 unit"),
    ("vehicle", "Vehicles"), ("onfoot", "On foot"),
):
    _register(WANTED, "Lifetime incidents evaded", label, "lifetimeincidentsevaded", qualifier, "u32")
for base, label in (("lifetimeheatareaduration", "Time in heat areas"), ("lifetimeheatduration", "Time with heat")):
    _register(WANTED, "Heat history", label, base, 0, "int64")

_register(COMBAT, "Combat history", "Kills by a fall", 0x39BD984E, 0, "u32", owners=OWNERS)
_register(COMBAT, "Combat history", "Unarmed hits on pedestrians", "unarmedpedhits", 0, "u32", owners=OWNERS)
for base, label in (
    ("numgradingsnonlethal", "Nonlethal gradings"),
    ("numgradingslethal", "Lethal gradings"),
    ("numgradingshighcasualties", "High casualty gradings"),
):
    _register(COMBAT, "Combat gradings", label, base, 0, "u32", owners=OWNERS)
for base, qualifier, label, kind, unit in (
    ("longestkillspreekillcount", 0, "Longest kill spree · Kills", "int32", None),
    ("longestkillspreetimems", 0, "Longest kill spree · Time", "int64", "ms"),
    ("shottime", "vehdb", "Time shooting while driving", "int64", None),
    ("shottime", "passvehdb", "Time shooting as a passenger", "int64", None),
    ("specialabilityactivetime", 0, "Special ability active time", "int64", None),
):
    _register(COMBAT, "Combat history", label, base, qualifier, kind, unit)

for qualifier, label in ((0, "Explosive damage hits"), ("enemy", "Explosive damage hits · Enemies")):
    _register(COMBAT, "Explosive hits without knockouts", label, "explosivedamagehitsnotknockedout", qualifier, "u32")
for qualifier, label in (("animal", "Animals"), ("human", "Humans"), ("enemy", "Enemies")):
    _register(COMBAT, "Fire hits without knockouts", label, "litonfirenotknockedout", qualifier, "int32")
for qualifier, label in (("tank", "Tanks"), ("copveh", "Police vehicles"), ("total", "Total")):
    _register(COMBAT, "Vehicle destruction spree", label, "vehdestructionspree", qualifier, "int32")
_register(COMBAT, "Vehicle damage", "Vehicle windows smashed", "windowssmashed", "vehicle", "u32")
_register(COMBAT, "Weapon loot", "Law trunk weapons looted", "looted", "lawtrunkweapon", "int32")

for base, label in (
    ("timeinwater", "Time in water"),
    ("timenotdrowninwater", "Time in water without drowning"),
    ("timefullyinwater", "Time fully in water"),
    ("timepartiallyinwater", "Time partially in water"),
):
    _register(TRAVEL, "Water and taxi travel", label, base, 0, "int64")
_register(TRAVEL, "Water and taxi travel", "Distance as a taxi passenger", "dist", "passengertaxi", "float", "m")
_register(TRAVEL, "Towing", "Distance towing occupied law vehicles", "dist", "towedoccupiedlawvehicle", "float")
_register(TRAVEL, "Air travel", "Skydives survived", "numsurvivedskydives", 0, "int32")
for base, label, kind in (
    ("farthest100mphstreak", "Farthest streak above 100 mph", "float"),
    ("longest100mphstreak", "Longest streak above 100 mph", "int64"),
    ("planelandingsontrain", "Plane landings on trains", "int32"),
    ("bikelandingsontrain", "Bike landings on trains", "int32"),
    ("owneddestroyed", "Owned vehicles destroyed", "int32"),
    ("ambientdestroyed", "Ambient vehicles destroyed", "int32"),
):
    _register(DRIVING, "Overall driving records", label, base, 0, kind)
_register(DRIVING, "Overall driving records", "Longest trip distance · Rhino tank", "maxtripdist", "rhinotank", "int32")

for label, qualifier in equipment_inventory.LURES.items():
    _register(FISHING, "Fish caught by lure", label, "fishcaughtwithbait", qualifier, "int32")

for base, label in (("mostfavoritestation", "Most favorite station"), ("leastfavoritestation", "Least favorite station")):
    _register(FAVORITES, "Radio favorites", label, base, 0, "u32")
for base, label in (("screenwidth", "Recorded screen width"), ("screenheight", "Recorded screen height")):
    _register(ALL_STATS, "Recorded display dimensions", label, base, 0, "u32")

for qualifier, label in (("holes18", "18 holes"), ("holes09", "9 holes")):
    _register(ALL_STATS, "Golf games completed or quit", label, "gamescompletedorquit", qualifier, "int32")
_register(ALL_STATS, "Recreation", "Pool triple bank shots", "triplebankshots", "pool", "int32")
_register(ALL_STATS, "Fitness", "Unique gyms used", "uniquegymsused", 0, "u8")
_register(ALL_STATS, "Character history", "Current honor", "honorcurrent", 0, "int32")

# Keep stable developer numbers where the name is missing, ambiguous, or
# conflicts with observed save changes.
UNVERIFIED_LABELS = (
    (6, 0x09544EC5, 0, "int32"),
    (7, 0x53CCC733, "cardio", "int32"),
    (8, 0x53CCC733, "muscle", "int32"),
    (15, "studied", 0x0C2ADC23, "int32"),
    (16, "studied", 0x8B30431D, "int32"),
    (28, "minorityreport", 0, "u32"),
)
for index, base, qualifier, kind in UNVERIFIED_LABELS:
    _register(ALL_STATS, "Unverified saved values", f"Unverified saved value {index:02d}", base, qualifier, kind,
              developer=True)


ROUTES = {spec[0] for spec in REGISTRY.values()}


def _values(save, route=None):
    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        return
    text = save.text(fl.STATS)
    stats = fl.Stats(text)
    duplicates = cv.duplicate_stat_keys(stats)
    root = fl.payload(text, fl.STATS)
    protected = fl.savedit.money_bases(stats.tables["base"])
    for key, spec in REGISTRY.items():
        page, group, label, kind, unit, developer, base_name, qualifier_name, owner_name = spec
        if route is not None and page != route:
            continue
        row = stats.row(*key)
        if (not row or row["type"] != kind or key in duplicates
                or fl.savedit.is_protected(row["group"], row["base"], protected)):
            continue
        number = row["value"]
        lower, upper = BOUNDS[kind]
        if kind == "float":
            if type(number) not in (int, float) or not lower <= number <= upper:
                continue
            value = distance_text(number)
            if float(value) != number:
                continue
        else:
            if type(number) is not int or not lower <= number <= upper:
                continue
            value = str(number)
        group_key, index = row["group"], str(row["row"])
        members = (fl.CODE, fl.key(fl.STATS), group_key, fl.savedit.K_VAL)
        if isinstance(root[group_key][fl.savedit.K_VAL], dict):
            members += ("$data",)
        path = "/" + "/".join((*members, index))
        area, tab = page
        item = dict(label=label, recordName=label, section=SECTION, mode=MODE, path=path,
                    sourcePath=path, expected=[*key, kind, value], type="number" if kind == "float" else "integer",
                    gameType=kind, value=value, unit=unit, additionalGroup=group, additionalArea=area,
                    additionalTab=tab, ownerName=owner_name, developerOnly=developer)
        if base_name:
            item["statName"] = base_name
        if qualifier_name:
            item["statQualifier"] = qualifier_name
        if unit == "ms":
            item["trialTime"] = True
        if key[0] in RADIO_CHOICES:
            item["options"] = dict(RADIO_CHOICES[key[0]])
            if value not in item["options"]:
                item["options"][value] = "Unidentified saved station"
        yield item


def controls(save, domain=None, tab=None):
    if domain is not None and (domain, tab) not in ROUTES:
        return []
    try:
        return list(_values(save, (domain, tab) if domain is not None else None))
    except READ_ERRORS:
        return []


def rows(save, domain, tab):
    by_group = defaultdict(list)
    inventory = equipment_inventory.extra_inventory(save) if (domain, tab) == FISHING else None
    for field in controls(save, domain, tab):
        if inventory is not None and field["label"] in equipment_inventory.LURES:
            field["lureInventory"] = {who: owner["tools"][field["label"]] for who, owner in inventory.items()}
        by_group[field["additionalGroup"]].append(field)
    return [dict(label=group, developerOnly=values[0]["developerOnly"], values=values,
                 description=("Developer values. Their in-game meaning is unverified." if values[0]["developerOnly"]
                              else "Saved total catches by lure. Inventory shows each character’s saved tool entries."
                              if group == "Fish caught by lure" else "Saved Stats records. Editing these fields only changes their stored values."))
            for group, values in by_group.items()]


def update(editor, section, path, value, expected, error):
    if section != SECTION:
        raise error("not_editable", "Unknown additional Stats field.")
    save = fl.Save(editor.working_path.read_bytes())
    field = next((f for f in controls(save) if f["path"] == path), None)
    if field is None:
        raise error("not_editable", "The saved Stats field could not be verified.")
    if (type(expected) is not list or [type(v) for v in expected] != [int, int, int, str, str]
            or expected != field["expected"]):
        raise error("stale_field", "Reload the saved statistic before editing.")
    kind = field["gameType"]
    if kind == "float":
        new = distance_value(value, error)
        shown = distance_text(new)
        token = f"{new:.6f}".encode("ascii")
    else:
        if type(value) not in (str, int) or re.fullmatch(r"[0-9]{1,19}", str(value)) is None:
            raise error("bad_value", "Enter a nonnegative whole number.")
        new = int(value)
        lower, upper = BOUNDS[kind]
        if not lower <= new <= upper:
            raise error("out_of_range", "The value exceeds its saved storage range.")
        if expected[0] in RADIO_CHOICES and str(new) not in RADIO_CHOICES[expected[0]] and str(new) != field["value"]:
            raise error("bad_value", "Choose a verified station.")
        shown = str(new)
        token = shown.encode("ascii")
    old = field["value"]
    if old == shown:
        return {"changed": False, "value": old}
    text = save.text(fl.STATS)
    members = path.split("/")[1:]
    array, _ = fl.walk(text, *members[:-1])
    start, end = fl.elements(text, array)[int(members[-1])]
    save.set_text(fl.STATS, fl.splice(text, start, end, token))
    built = save.build()
    parsed = fl.Save(built)
    reopened = next((f for f in controls(parsed) if f["path"] == path), None)
    if (parsed.secs != save.secs or reopened is None or reopened["expected"] != [*expected[:-1], shown]):
        raise error("write_failed", "The saved Stats value could not be verified.")
    old_display = field.get("options", {}).get(old, old)
    new_display = reopened.get("options", {}).get(shown, shown)
    label = f"{field['additionalGroup']} · {field['recordName']}"
    editor._commit(built, section, path, label, old_display, new_display)
    return {"changed": True, "value": shown, "history": editor._history[-1]}


def _parts(path):
    return tuple((part.lstrip("0") or "0") if part.isascii() and part.isdecimal() else part
                 for part in path.split("/"))


def check_batch(changes, error):
    edits = [c for c in changes if c.get("mode") == MODE]
    if not edits or len(changes) < 2:
        return
    for index, edit in enumerate(changes):
        if edit.get("mode") != MODE:
            continue
        selected = _parts(edit["path"])
        for other, change in enumerate(changes):
            if other == index or (change.get("section") or "").lower() != SECTION:
                continue
            path = _parts(change["path"])
            if selected[:len(path)] == path or path[:len(selected)] == selected:
                raise error("bad_request", "Choose one edit for this additional Stats record.")
