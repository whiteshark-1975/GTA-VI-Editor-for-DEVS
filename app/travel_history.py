"""Saved movement totals by activity and owner, separate from model records."""
from decimal import Decimal
import math
import re

import category_views
import featurelib as fl
import money_history


OWNERS = {fl.h(fl.STORY): "Total", fl.h("charjason"): "Jason", fl.h("charlucia"): "Lucia"}
INTEGER_TYPES = {"time":"int64", "timesentered":"int32", "timedriving":"int64",
                 "numbercrashes":"u32", "stolenvehicletype":"int32", "timepass":"int64",
                 "numused":"u32"}
THEFT_TIMES = {"timeinstolen":"Stolen time", "timeincarjacked":"Carjacked time",
               "timeinstolenorcarjacked":"Combined time"}
INTEGER_TYPES.update({base:"int64" for base in THEFT_TIMES})
INTEGER_TYPES.update({"carjackings":"u32", "hotwired":"u32", **{base:"int32" for base in (
    "stolen", "stolenvehiclesbymethod", "vehiclesimpounded", "exitedvehicles", "stolendestroyed",
    "destroyedvehiclesrepaired","vehiclesincapacitated","nummods","destroyed","exploded")}})
BASES = {fl.h(base): base for base in ("dist", "distdriving", "distpass", "totaldamage",
                                      "averagespeed", "fastestspeed", *INTEGER_TYPES)}
MOVEMENT = (
    ("travelled", "Travelled"), ("travelledfoot", "On foot"), ("walking", "Walking"), ("jogging", "Jogging"),
    ("running", "Running"), ("sprinting", "Sprinting"), ("swimming", "Swimming"), ("underwater", "Underwater"),
)
TRANSPORT = (
    ("invehicle", "In vehicles"), ("landcraft", "Land vehicles"), ("aircraft", "Aircraft"), ("watercraft", "Watercraft"),
)
VEHICLES = (
    ("car", "Car"), ("bike", "Motorcycle"), ("bicycle", "Bicycle"), ("quadbike", "Quad bike"),
    ("boat", "Boat"), ("canoe", "Canoe"), ("heli", "Helicopter"), ("plane", "Plane"), ("train", "Train"),
)
ACTIVITIES = (
    ("combatfocus", "Combat Focus"), ("cover", "In cover"), ("stealth", "Stealth"), ("stealthrunning", "Running in stealth"),
    ("parachute", "Parachuting"), ("dancing", "Dancing"),
)
VEHICLE_ACTIVITIES = (
    ("drivingnocrash", "Driving without a crash"), ("stoppie", "Stoppie"), ("twowheel", "On two wheels"),
    ("vehiclejump", "Vehicle jump"), ("wheelie", "Wheelie"),
)
SPECS = {
    (base, fl.h(qualifier)): (group, f"{name} · {metric}")
    for group, qualifiers, metrics in (
        ("Movement", MOVEMENT, (("dist", "Distance"), ("time", "Time"), ("timesentered", "Starts"))),
        ("Transport", TRANSPORT, (("dist", "Distance"), ("time", "Time"), ("timesentered", "Entries"))),
        ("Transport", VEHICLES, (("dist", "Distance"), ("distdriving", "Driving distance"), ("distpass", "Passenger distance"),
                                 ("timedriving", "Driving time"), ("timepass", "Passenger time"),
                                 ("numbercrashes", "Crashes"), ("stolenvehicletype", "Stolen"))),
        ("Transport", (("taxis", "Taxis"), ("transport", "Transport")), (("numpurchased", "Purchases"),)),
        ("Transport", (("passengertaxi", "Taxi passenger"),), (("numused", "Uses"),)),
        ("Activities", ACTIVITIES, (("dist", "Distance"), ("time", "Time"), ("timesentered", "Starts"))),
        ("Activities", VEHICLE_ACTIVITIES, (("dist", "Distance"),)),
    )
    for qualifier, name in qualifiers for base, metric in metrics
}
DIST_TRAVELLED = ("dist", fl.h("travelled"))
THEFT = "Vehicle theft"
DAMAGE = "Damage & repairs"
THEFT_CLASSES = {fl.h(k): name for k,name in (
    ("vehicle","All vehicles"),("copveh","Police vehicles"),("copcar","Police cars"))}
for qualifier, name in THEFT_CLASSES.items():
    SPECS["stolen",qualifier] = (THEFT, name+" · Stolen")
    for base, metric in THEFT_TIMES.items():
        SPECS[base,qualifier] = (THEFT, name+" · "+metric+" (raw)")
for qualifier, name in (("smashedwindow","Smashed window"),("clonekey","Cloned key"),("slimjim","Slim jim")):
    SPECS["stolenvehiclesbymethod",fl.h(qualifier)] = (THEFT,"Theft method · "+name)
SPECS["hotwired",fl.h("vehicle")] = (THEFT,"Vehicles · Hotwired")
SPECS["nummods",fl.h("vehicle")] = ("Transport","Vehicles · Modifications")
for base, group, name in (
        ("carjackings",THEFT,"Vehicles · Carjackings"),
        ("averagespeed","Transport","Average speed · raw"),
        ("fastestspeed","Transport","Top speed · raw"),
        ("exitedvehicles","Transport","Vehicles · Exits"),
        ("vehiclesimpounded","Transport","Vehicles · Impounded"),
        ("stolendestroyed",DAMAGE,"Stolen vehicles · Destroyed"),
        ("destroyedvehiclesrepaired",DAMAGE,"Destroyed vehicles · Repaired"),
        ("vehiclesincapacitated",DAMAGE,"Vehicles · Incapacitated")):
    SPECS[base,0]=(group,name)
for qualifier,name in VEHICLES:
    SPECS["totaldamage",fl.h(qualifier)]=(DAMAGE,name+" · Total damage")
for qualifier,name in (*TRANSPORT[1:], ("copveh","Police vehicles")):
    for base,label in (("destroyed","Destroyed"),("exploded","Exploded")):
        SPECS[base,fl.h(qualifier)]=(DAMAGE,name+" · "+label)
TOTAL_ONLY = set(BASES.values()) - {"dist","distdriving","distpass","time","timesentered","numpurchased","stolen","carjackings"}


def distance_text(value):
    return format(value, ".6f").rstrip("0").rstrip(".") if value else "0"


def distance_value(value, error):
    if type(value) is str:
        if not re.fullmatch(r"[0-9]{1,13}(?:\.[0-9]{1,6})?", value):
            raise error("bad_value", "Enter a nonnegative value with up to six decimal places.")
    elif type(value) is int:
        if not 0 <= value <= fl.savedit.TYPE_RANGE["float"][1]:
            raise error("out_of_range", "Value exceeds the saved field range.")
    elif type(value) is not float or not math.isfinite(value):
        raise error("bad_value", "Enter a nonnegative value with up to six decimal places.")
    amount = Decimal(str(value))
    if not 0 <= amount <= fl.savedit.TYPE_RANGE["float"][1]:
        raise error("out_of_range", "Value exceeds the saved field range.")
    number = float(amount)
    if Decimal(distance_text(number)) != amount:
        raise error("bad_value", "Use a value representable with six decimal places.")
    return number


def _cell(fields, duplicates, base, qualifier, owner):
    group, label = SPECS[base, qualifier]
    if base in TOTAL_ONLY and owner != fl.h(fl.STORY):
        return None
    if base == money_history.PURCHASED:
        # Share the Money history control and pending path, including linked totals.
        item = money_history._cell(fields, duplicates, base, qualifier, owner)
        if item:
            item.update(moneyName=item["recordName"], moneyGroup=money_history.PURCHASE_GROUP,
                        recordName=label, travelGroup=group)
        return item
    kind = INTEGER_TYPES.get(base, "float")
    field = category_views.game_stat(fields, owner, duplicates, OWNERS[owner], base, kind, qualifier)
    value = field["value"]
    if kind != "float":
        if type(value) is not int or not 0 <= value <= fl.savedit.TYPE_RANGE[kind][1]:
            return None
        if kind != "int64":
            return dict(field, mode="travel_stat", unit="", value=str(value), recordName=label, travelGroup=group)
        if base in THEFT_TIMES:
            return dict(field, mode="travel_stat", unit="", value=str(value), recordName=label, travelGroup=group,
                        theftClass=THEFT_CLASSES[qualifier], theftTime=base)
        return dict(field, mode="travel_stat", unit="ms", trialTime=True, value=str(value), recordName=label, travelGroup=group)
    if type(value) is not float or not 0 <= value <= fl.savedit.TYPE_RANGE[kind][1] or float(distance_text(value)) != value:
        return None
    unit="m" if base in ("dist","distdriving","distpass") else ""
    return dict(field, mode="travel_stat", unit=unit, value=distance_text(value), recordName=label, travelGroup=group)


def rows(editor):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = category_views.StatFields(editor)
    duplicates = category_views.duplicate_stat_keys(fields.stats)
    result = []
    for (base, qualifier), (group, label) in SPECS.items():
        values = [field for owner in OWNERS if (field := _cell(fields, duplicates, base, qualifier, owner)) is not None]
        if values:
            description = "Total includes vehicles. Each character records on-foot travel." if (base, qualifier) == DIST_TRAVELLED else ""
            result.append(dict(label=label, description=description, editGroup=group, sectionName="Travel", values=values))
    return result


def control(editor, path):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return None
    fields = category_views.StatFields(editor)
    parts = path.split("/")
    if len(parts) not in (6, 7) or not parts[-1].isdigit():
        return None
    group = fields.stats.groups.get(parts[3])
    index = int(parts[-1])
    if group is None or index >= len(group["value"]):
        return None
    base = BASES.get(fields.stats.tables["base"][group["base"][index]])
    qualifier = fields.stats.tables["qual"][group["qual"][index]]
    owner = fields.stats.tables["owner"][group["owner"][index]]
    if (base, qualifier) not in SPECS or owner not in OWNERS:
        return None
    field = _cell(fields, category_views.duplicate_stat_keys(fields.stats), base, qualifier, owner)
    return field if field and field["path"] == path else None
