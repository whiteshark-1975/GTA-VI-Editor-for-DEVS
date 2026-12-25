"""Game-facing projections of verified save-library records."""
import json
import re
from pathlib import Path
from collections import Counter

import activities
import activities2
import money
import challenges
import challenge_counters
import collectibles2
import compendium
import discovery
import featurelib
import gyms
import gym_fields
import hoops
from collections import defaultdict
import gamelabels
import garagevariants
import standoutdata
import sidemissions
import storyblock
import tasks
import scan_records
import progress_fields as pf
import race_results
import vehicles_compendium as vehicles


def clean(text, fallback):
    if not text or "_" in text or re.search(r"(?i)\b(?:0x)?[0-9a-f]{8}\b", text):
        return fallback
    return text


def row(label, description, actual, **facts):
    values = []
    for key, value in {"Actual in save": actual, **facts}.items():
        if isinstance(value, bool):
            value = "Yes" if value else "No"
        values.append({"label": key, "value": "Unknown" if value is None else value,
                       "type": "string", "readOnly": True,
                       "tone": "good" if key == "Actual in save" and value is not None else None})
    return {"label": label, "description": description, "sectionName": description, "values": values}


CATALOG = Path(__file__).resolve().parents[1] / "save-library" / "generated"
CAR_CATEGORIES = ("Coupes", "Muscle", "Off-road", "Pickups", "Sedans", "Sports", "Supercars", "SUVs", "Vans")
SERVICE_CATEGORIES = ("Trucks", "Utility", "Emergency", "Military", "Industrial", "Transport")
PAIRINGS = json.loads(Path(__file__).with_name("unverified-pairings.json").read_text(encoding="utf8"))
STANDOUTS = json.loads(Path(__file__).with_name("standout-pages.json").read_text(encoding="utf8"))
VEHICLE_ORDER = json.loads(Path(__file__).with_name("vehicle-order.json").read_text(encoding="utf8"))
MODEL_RANK = {model: i for i, model in enumerate(m for page in VEHICLE_ORDER.values() for m in page)}
STANDOUT_RANK = {key: i for i, key in enumerate(STANDOUTS)}

# Garage recipes use the bare preset. Discovery uses the prefixed preset.
PRESET_NAMES = {}
for recipes in (standoutdata.RECIPES, garagevariants.STANDOUTS):
    for (_, bare), recipe in recipes.items():
        PRESET_NAMES.setdefault(bare, set()).add(recipe["name"])


# Website reward descriptions identify one restoration per collectibles2.WYMAN
# model. The discovery key is separate from the collectible and shell IDs.
WYMAN_REWARDS = {
    "transgressor": ("transgressor", "Axanthic Transgressor"),
    "wymankitcar": ("kitcar", "Revival Kit Car"),
    "deviant": ("deviant", "Born Free Deviant"),
    "mambagt": ("mamba", "Endurance Mamba GT"),
    "riataclassic": ("riata", "Survivor Riata"),
}


def standout_source(preset, label):
    key = int(preset["hash"], 16)
    for model, (car, name) in WYMAN_REWARDS.items():
        if (car in collectibles2.WYMAN and name == label
                and preset["internal"] == f"vehiclepreset_{model}_excon_projectcars_preset1"
                and vehicles.key_of(preset["internal"]) == key):
            return "Wyman restoration reward"
    if gamelabels.QUALIFIER_LABELS.get(key, "").casefold() == label.casefold():
        return "Game label"
    internal = preset["internal"]
    if key == 0x6EE4BCE0 and not internal:
        # The merged library hash map fills this blank in ref-unique-vehicles.
        internal = "vehiclepreset_emerus_cmp_cartheftring_preset1"
    if not internal.startswith("vehiclepreset_") or vehicles.key_of(internal) != key:
        return None
    # Chapter 15 documents all three Squalo presets and their Progress labels.
    if (key == 0x1139BFBD and label == "Typhoon Squalo"
            and internal == "vehiclepreset_squalo_char_jason_scuba_se_boat_preset1"):
        return "Squalo model elimination"
    names = PRESET_NAMES.get(vehicles.key_of(internal.removeprefix("vehiclepreset_")), set())
    if {name.casefold() for name in names} == {label.casefold()} or (key == 0x35B11E27 and names == {"Cheetah 1010"} and label == "1010 Cheetah"):
        return "Garage preset"
    if (key == 0xFBC312FD and internal == "vehiclepreset_dominatorbuggy_pv_preset1"
            and label == "Wyman's '67 Dominator Buggy" and gamelabels.QUALIFIER_LABELS.get(key) == "Vapid Dominator Buggy"):
        return "Ultimate Edition kit"
    return None


def verified_standout_key(preset, label):
    """Keep only exact Progress preset identities backed by a verified label source."""
    ident = preset["hash"]
    internal = preset["internal"] or (
        "vehiclepreset_emerus_cmp_cartheftring_preset1" if ident == "6ee4bce0" else "")
    return (ident in STANDOUTS and internal.startswith("vehiclepreset_")
            and vehicles.key_of(internal) == int(ident,16) and bool(standout_source(preset,label)))
STORY_ORDER = json.loads(Path(__file__).with_name("story-order.json").read_text(encoding="utf8"))
# The Save Library's mission research records these branches and stats owners.
# Keep the original chapter index as the source for existing chapter placements.
STORY_CATALOGUE = STORY_ORDER.pop("catalogue")
STORY_CHAPTER = {int(key, 16): page for page, keys in STORY_ORDER.items() for key in keys}
STORY_PARTS = {
    item["id"]: [(tuple(int(key, 16) for key in part["records"]), int(part["owner"], 16))
                 for part in item["parts"]]
    for item in STORY_CATALOGUE
}
STORY_COMPLETION_IDS = {key for parts in STORY_PARTS.values() for aliases, _ in parts for key in aliases}
STORY_STATS_OWNERS = {owner for parts in STORY_PARTS.values() for _, owner in parts}

DRONE_STATES = {0:"No finish", 1:"Flown", 3:"Par beaten"}
DRONE_VENUES = ("Hamlet", "Watson Bay", "Capri", "Buckskin Swamp", "Balsero", "Downtown",
                "Dalton Island", "Vice Beach", "Waning Sands", "Ambrosia", "Port Gellhorn",
                "Draper Island", "Moreau Sawmill", "Millport")
POOL_VENUES = {
    "poolrustyanchor": "The Rusty Anchor", "poolskeetersbar": "Skeeter's",
    "poolzoticos": "Zotico's", "poolthethirstywolf": "The Thirsty Wolf",
    "pooljacobstavernbar": "Jacob's Tavern", "pooldelights": "Delights Cabaret",
    "poolkowaachobee": "Kowaachobee Cafe & Bar",
}
POOL_TABLE_LABELS = {
    **POOL_VENUES, "poolbillionairepenthouse": "Penthouse", "pooldaltonisland": "Dalton Island",
    "poolfleamarket": "Flea Market", "poolflemingkey": "Fleming Key",
    "poolgrandmajestic": "Grand Majestic", "poolislatropical": "Isla Tropical",
    "poolsandsoftime": "Sands of Time", "pooltikitouchdownbar": "Tiki Touchdown",
    "poolwhiteclam": "White Clam", 0xc99909b7: "Unidentified table",
}


POOL_COUNTERS = (("Started","gamesstarted"),("Won","gameswon"),("Lost","gameslost"),
                 ("Opponents defeated","opponentsdefeated"))



SPORT_HISTORY = {
    "Mini golf": tuple((label, tuple((name, base, qualifier, "int32") for name, base in (
        ("Rounds started", "gamesstarted"), ("Rounds completed", "gamescompleted"), ("With partner", "gameswithpartner"),
    ))) for label, qualifier in (("9 holes", "holes09"), ("18 holes", activities2.HOLES18))),
    "Basketball": (("Basketball", (("Challenges completed flag", "challengescompleted", "basketball", "bool"),
                                    ("Farthest scored distance", "farthestdistancescored", "basketball", "float"))),),
    "Pool totals": (("Pool", (("With partner", "gameswithpartner", "pool", "int32"),
                              ("Wins on break", "gameswononbreak", "pool", "int32"))),),
}


def sport_history_rows(fields, duplicates, group):
    """Independent aggregate history, outside venue/activity credit."""
    records = []
    for label, specs in SPORT_HISTORY[group]:
        values = []
        for name, base, qualifier, storage in specs:
            control = sport_stat(fields, duplicates, name, base, qualifier, storage)
            value = control["value"]
            if type(value) is not {"bool": bool, "float": float}.get(storage, int):
                continue
            if storage != "bool":
                low, high = featurelib.savedit.TYPE_RANGE[storage]
                if not low <= value <= high:
                    continue
            control.update(sportHistory=True, sportGroup=group, recordName=label)
            if storage == "float":
                control.update(unit="raw", hint="Saved distance. The display unit is unverified.")
            values.append(control)
        if values:
            records.append(dict(label=label, description="Independent saved counters", sectionName=group,
                                editGroup=group, values=values))
    return records

def sport_stat(fields, duplicates, label, base, qualifier, kind):
    return game_stat(fields,"story000",duplicates,label,base,kind,qualifier)


GYM_EXERCISES = {
    "benchpress": "Bench press",
    "bike": "Bike",
    "cablecrossover": "Cable crossover",
    "chestfly": "Chest fly",
    "deadlift": "Deadlift",
    "dips": "Dips",
    "dumbbellcurls": "Dumbbell curls",
    "dumbbellshoulderpress": "Dumbbell shoulder press",
    "hipthrust": "Hip thrust",
    "kettlebell": "Kettlebell",
    "latpulldown": "Lat pulldown",
    "legextension": "Leg extension",
    "legpress": "Leg press",
    "pullup": "Pull-up",
    "punchingbag": "Punching bag",
    "squat": "Squat",
    "tireflip": "Tire flip",
    "treadmill": "Treadmill",
    0x08c198c4: "Unidentified exercise",
}
GYM_OWNERS = (("Total", "story000"), ("Jason", 0x25350e5c), ("Lucia", 0xb3634b85))
GYM_ACTIVITY = (
    ("At the gym", "totaltime", "atgym", "int64"),
    ("Exercising", "totaltime", "exercising", "int64"),
    ("Workouts", "numworkouts", 0, "u32"),
    ("Gym exercises completed", "numworkoutscompleted", 0, "u32"),
    ("Unique workouts", "uniqueworkouts", 0, "u8"),
)


def _gym_row(fields, duplicates, label, qualifier, specs):
    values = []
    for heading, base, kind, owner in specs:
        item = game_stat(fields, owner, duplicates, heading, base, kind, qualifier)
        value = item["value"]
        maximum = 255 if kind == "u8" else featurelib.savedit.TYPE_RANGE[kind][1]
        if type(value) is not int or not 0 <= value <= maximum:
            continue
        item.update(recordName=label, gymExercise=True)
        if kind == "int64":
            item.update(value=str(value), unit="ms", trialTime=True)
        values.append(item)
    return dict(label=label, sectionName="Gym exercises", description="", values=values)


def gym_exercise_rows(fields, duplicates, *, times=False):
    specs = tuple((f"{name} time", "totaltime", "int64", owner) for name, owner in GYM_OWNERS) if times else (
        *((f"{name} best", "gympersonalbest", "u32", owner) for name, owner in GYM_OWNERS),
        ("Equipment uses", "gymequipmentused", "u32", "story000"),
    )
    rows = [_gym_row(fields, duplicates, label, qualifier, specs) for qualifier, label in GYM_EXERCISES.items()]
    return [row for row in rows if row["values"]]


def gym_membership_counter(fields, duplicates):
    item = game_stat(fields, featurelib.STORY, duplicates, "Total", "gymmembershipowned", "u8")
    if type(item["value"]) is int and 0 <= item["value"] <= 255:
        return dict(item, recordName="Gym memberships purchased", gymMembershipCounter=True,
                    sourcePath=item["path"], minimum=0, maximum=255,
                    hint="Edits the stored counter separately from membership documents.")
    return None


def gym_activity_rows(fields, duplicates):
    rows = [_gym_row(fields, duplicates, label, qualifier, [(name, base, kind, owner) for name, owner in GYM_OWNERS])
            for label, base, qualifier, kind in GYM_ACTIVITY]
    count = gym_membership_counter(fields, duplicates)
    if count:
        rows.append(dict(label=count["recordName"], description="Stored counter", sectionName="Gyms", values=[count]))
    return [row for row in rows if row["values"]]


SHOT_STATS = (("Shots",*hoops.SHOTS,"u32"), ("Jump shots",*hoops.JUMP_SHOTS,"u32"),
              ("Layups",*hoops.LAYUPS,"u32"), ("Best streak",*hoops.STREAK,"int32"))
HOOP_AREAS = ((hoops.ALL,"All locations"), *hoops.COUNTIES)


def basketball_rows(fields, duplicates):
    def control(*spec):
        return sport_stat(fields,duplicates,*spec)

    def actual(items):
        return sum(items) if all(type(item) is bool for item in items) else None

    flags = defaultdict(list)
    for n in range(hoops.N_HOOPS):
        name = hoops.hoop_name(n)
        county = hoops.COUNTY_OF[n]
        found = control("Found","hoopfound",name,"bool")
        scored = control("Scored","hoopscored",name,"bool")
        if found.get("path") and scored.get("path"):
            pair = dict(number=n+1,found=found["value"],scored=scored["value"],
                        foundPath=found["path"],scoredPath=scored["path"])
            found["hoopPair"]=scored["hoopPair"]=pair
        for area in (hoops.ALL,county):
            flags[area].append((found["value"],scored["value"]))
        result = scored["value"] if scored["type"]=="boolean" else None
        yield attach(row(f"Basketball hoop {n+1}",hoops.LABEL[county],result),found,scored,group="Basketball")
    for area, name in HOOP_AREAS:
        found, scored = map(actual,zip(*flags[area]))
        total = len(flags[area])
        evidence = f"{found} found · {scored} scored" if None not in (found,scored) else None
        record = row(name,f"{total} hoops",evidence)
        a = control("Found counter","hoopfound",area,"u32")
        b = control("Scored counter","hoopscored",area,"u32")
        record["hoopMismatch"] = any(type(saved) is int and count is not None and count!=saved
                                      for count,saved in [(found,a["value"]),(scored,b["value"])])
        yield attach(record,a,b,group="Hoop totals")
    yield attach(dict(label="Basketball",description="Shot records",sectionName="Shots",values=[]),
                 *(control(*spec) for spec in SHOT_STATS),group="Shots")


RACE_TRIALS = {
    "ambrosiaambienttimetrial": "Ambrosia Raceway", "hamletbackyardbmx": "Hamlet BMX",
    "hamletambienttimetrial": "Boone Speedway", "gellhornracewayambienttimetrial": "Gellhorn Raceway",
    "gellhornracewaydragstrip": "Gellhorn drag strip", "mountkalagadownhillmtb": "Mount Kalaga downhill",
    "mudclubairtime": "Mud Club air time", "mudclubdragstrip": "Mud Club drag strip",
    "mudclubhillclimb": "Mud Club hill climb", "mudclubmxambienttimetrial": "Mud Club dirt track",
    "mudclubmudovalambienttimetrial": "Mud Club oval", "mudclubswamprun": "Mud Club swamp run",
    "waningsandsmx": "Waning Sands motocross",
}


TRIAL_REWARD = {featurelib.h(name):"coal_roll" if name.startswith("mudclub") else "red_headlights"
                for name in RACE_TRIALS}
SCORE_TRIALS = {featurelib.h(q) for q in ("hamletbackyardbmx","waningsandsmx","mudclubairtime")}


def trial_best(stats, repeated, qualifier):
    q=featurelib.h(qualifier)
    if q in SCORE_TRIALS:
        label,base,kind="Best score","bestscore","u32"
    else:
        label,base,kind="Best time","besttime","int64"
    row=stats.row(base,q)
    valid=(row and row["type"]==kind and type(row["value"]) is int and row["value"]>=0
           and (featurelib.h(base),q,featurelib.h("story000")) not in repeated)
    return label,base,row["value"] if valid else None


def race_medal_counts(rows):
    """Count only complete, unambiguous groups of known challenge records."""
    seen = {}
    for row in rows:
        key = row.get("trialKey")
        if key not in TRIAL_REWARD or key in seen:
            return {}
        values = row.get("values")
        seen[key] = values[0].get("value") if values else None
    counts = {}
    for mode, needed in (("coal_roll", 6), ("red_headlights", 7)):
        medals = [seen.get(key) for key,group in TRIAL_REWARD.items() if group==mode]
        if len(medals)==needed and all(m in ("none","passed","bronze","silver","gold") for m in medals):
            counts[mode] = medals.count("gold")
    return counts


def activity_label(names, ident, fallback):
    return next((label for name, label in names.items()
                 if ident in (name, f"{featurelib.h(name):08x}")), fallback)


def menu_order(records, column, titles):
    rank = {label: n for n, label in enumerate(titles)}
    return sorted(records, key=lambda record: rank.get(record[column], len(rank)))


def distinguish_records(rows):
    """Keep distinct saved rows identifiable even when names and descriptions coincide."""
    counts = Counter((r["label"], r.get("description")) for r in rows)
    seen = Counter()
    for record in rows:
        key = record["label"], record.get("description")
        if counts[key] > 1:
            seen[key] += 1
            suffix = f"Record {seen[key]} of {counts[key]}"
            record["description"] = f"{key[1]} · {suffix}" if key[1] else suffix

# Project-supplied Save Garage 1.61.0 corrections, retained in 1.63.1.
# Both keys can coexist. Only the compendium key carries the discovery state.
VEHICLE_KEYS = vehicles.KEY_ALIASES


def catalog(name):
    return json.loads((CATALOG / (name + ".json")).read_text(encoding="utf8"))


def base_catalog():
    """Split chapter 35 into base records, named standout kits and unresolved models."""
    source = CATALOG.parents[1] / "35-base-vehicles.md"
    if not source.is_file():
        source = CATALOG.parent / source.name
    records = {}
    unnamed = []
    standout_names = {}
    presets = {int(p["hash"], 16) for p in catalog("ref-unique-vehicles")["items"]}
    category = ""
    for line in source.read_text(encoding="utf8").splitlines():
        if line.startswith("## "):
            category = line[3:].strip()
        if category == "No hash" or not line.startswith("| ") or line.startswith(("| Name |", "| Category |")):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) == 4:
            page, model, name, cell = cells
        else:
            name, model, cell = cells
            page = category
        if not cell:
            unnamed.append((page, name))
            continue
        ident = cell.strip("`").split()[0]
        key = int(ident, 16)
        if key in presets:
            standout_names[key] = name
            continue
        # Accept either revision of chapter 35, without falling back to model flags.
        if model in VEHICLE_KEYS and key in VEHICLE_KEYS[model]:
            key = VEHICLE_KEYS[model][1]
        elif (not model and key not in (vehicles.TAXI_KEY, 0x7FC98542)) or (model and key != vehicles.key_of(model)):
            unnamed.append((page, name))
            continue
        if key in records:
            previous = records[key]
            if name != previous["name"] and name not in previous["aliases"]:
                previous["aliases"].append(name)
            if page != "Not in Progress library" and page not in previous["page"]:
                previous["page"] += " / " + page
            continue
        if page == "Not in Progress library" and model == "inflatableflamingo":
            continue
        records[key] = {"page": page, "name": name, "model": model, "aliases": []}
    return records, unnamed, standout_names


def standout_families(models, presets):
    """Use matching preset and base-spec names for display families only."""
    import progression_catalog

    names = progression_catalog.catalog()["unlockNames"]
    specs = set()
    for ident, name in names.items():
        match = re.fullmatch(r"vehiclespec_(.+)_base_spec(?:_item)?", name)
        if match and featurelib.h(name) == int(ident, 16):
            specs.add(match.group(1))
    eligible = [(key, record) for key, record in models.items() if record["model"] in specs]
    families = {}
    for preset in presets:
        ident = preset["hash"]
        name = names.get(ident, "")
        reference = preset["internal"] or (
            "vehiclepreset_emerus_cmp_cartheftring_preset1" if ident == "6ee4bce0" else "")
        if name != reference or not name.startswith("vehiclepreset_") or featurelib.h(name) != int(ident, 16):
            continue
        matches = [(key, model) for key, model in eligible if name.startswith(f"vehiclepreset_{model['model']}_")]
        if len(matches) == 1:
            key, model = matches[0]
            families[ident] = {"key": f"{key:08x}", "name": model["name"]}
    return families


def memory_flags(save, kind):
    data = save.text(compendium.SEC)
    memory = featurelib.payload(data, compendium.SEC)[compendium.K_LIST]
    records = compendium._lists(data).get(kind, [])
    index = next((i for i, group in enumerate(memory) if group[compendium.K_TYPE] == kind), None)
    if index is None:
        return {}
    prefix = f"/{featurelib.CODE}/{featurelib.key(compendium.SEC)}/{compendium.K_LIST}/{index}/{compendium.K_FLAGS}/$data"
    counts = Counter(key for key, _ in records)
    return {key: (flag, f"{prefix}/{i}") for i, (key, flag) in enumerate(records) if counts[key] == 1}


def memory_control(key, record, label):
    flag, path = record
    return {"section": "dbf71c51", "path": path, "type": "boolean", "mode": "memory_flag",
            "expected": [str(key), flag], "label": label, "value": flag == 3}



def vehicle_discovery_target(path):
    """Resolve the two supported actions to the exact compendium key and flag."""
    match = re.fullmatch(r"/discover(-driven)?/([0-9a-f]{8})", path) if isinstance(path, str) else None
    if match:
        return int(match[2], 16), 3 if match[1] else 1
    return None


def vehicle_memory_lists(save):
    if sum(entry[0] == compendium.SEC for entry in save.ents) != 1:
        raise featurelib.FeatureError("layout_changed")
    text = save.text(compendium.SEC)
    groups = featurelib.payload(text, compendium.SEC)[compendium.K_LIST]
    kinds = [group[compendium.K_TYPE] for group in groups]
    if kinds.count(compendium.T_VEHICLES) != 1 or len(set(kinds)) != len(kinds):
        raise featurelib.FeatureError("layout_changed")
    return compendium._lists(text)

def can_discover(key, model):
    return (model in vehicles.ORDER and vehicles.grade(model) == "confirmed"
            and vehicles.key_of(model) == key)


SEDAN_COUNTER = 0xb34a29b2
SEDAN_KEYS = {vehicles.key_of(model) for model, (_, qualifier) in vehicles.PAGE_OF.items()
              if qualifier == SEDAN_COUNTER}


def sedan_refill_room(current, records):
    """At the exact Sedan cap, allow only holes in its complete model list."""
    cap = vehicles.CAPS[SEDAN_COUNTER]
    if type(current) is not int or current != cap or len(SEDAN_KEYS) != cap:
        return 0
    sedans = [(key, flag) for key, flag in records if key in SEDAN_KEYS]
    if len(dict(sedans)) != len(sedans) or any(flag not in (1, 3) for _, flag in sedans):
        return 0
    return cap - len(sedans)


def base_vehicle_page(key, model):
    """Only compendium models belong to the six Service and nine Cars groups."""
    if key == vehicles.TAXI_KEY or model in vehicles.TRANSPORT_MODELS:
        return "Transport"
    page = vehicles.PAGE_OF.get(model, (None,))[0]
    return {"Muscle Cars": "Muscle", "Off-Road Vehicles": "Off-road"}.get(page, page)


def vehicle_rows(editor, tab, choice):
    if tab == "standouts" and choice in EXTRA_KIT_CHOICES:
        return extra_vehicle_kit_rows(editor, choice)
    seen = memory_flags(editor._save, compendium.T_VEHICLES)
    listed = vehicles._listed(editor._save.text(vehicles.SEC))
    models, _, standout_names = base_catalog()
    presets = catalog("ref-unique-vehicles")["items"]
    families = standout_families(models, presets)
    family_counts = Counter(family["key"] for family in families.values())
    result = []
    counters = None
    transport_valid = False
    sedan_room = 0
    if tab != "standouts":
        try:
            counters = featurelib.Stats(editor._save.text(featurelib.STATS))
            if tab == "service":
                _, transport_valid = vehicles.transport_status(vehicle_memory_lists(editor._save)[compendium.T_VEHICLES],
                    counters.value(vehicles.STUDIED, vehicles.TRANSPORT_COUNTER))
            if tab == "cars":
                current = counters.value(vehicles.STUDIED, SEDAN_COUNTER)
                if current == vehicles.CAPS[SEDAN_COUNTER]:
                    sedan_room = sedan_refill_room(current, vehicle_memory_lists(editor._save)[compendium.T_VEHICLES])
        except (featurelib.FeatureError, featurelib.money.SaveError, KeyError, TypeError, ValueError):
            pass

    def add(key, label, page, unverified=False):
        status = seen.get(key)
        flag = status[0] if status else None
        record = {"label": label, "description": page, "sectionName": "Vehicles", "vehicleKey": f"{key:08x}",
                  "unverified": unverified, "values": []}
        if flag in (1, 3):
            record["values"] = [
                {"label": "Discovered", "type": "boolean", "value": True,
                 "readOnly": True, "hint": "Discovered in the save. Changing Driven preserves discovery."},
                memory_control(key, status, "Driven"),
            ]
        elif key in listed:
            record["description"] += " · unresolved save state"
            record["discoveryBlock"] = "The saved record has an unresolved flag or duplicate key"
        elif key in models and can_discover(key, models[key]["model"]):
            model = models[key]["model"]
            group, qualifier = vehicles.PAGE_OF[model]
            old = counters.value(vehicles.STUDIED, qualifier) if counters else None
            totals = [counters.value(vehicles.STUDIED, q) for q in (vehicles.C_BASE, vehicles.C_VEHICLES)] if counters else []
            reason = ""
            if vehicles.has_legacy_key(model, listed):
                reason = "An older model key is present. The paired discovery record needs review."
            elif old is None or any(n is None for n in totals):
                reason = "Linked discovery counters could not be verified"
            elif qualifier == vehicles.TRANSPORT_COUNTER and not transport_valid:
                reason = "Transport counter disagrees with saved discoveries"
            elif qualifier in vehicles.CAPS:
                cap = vehicles.CAPS[qualifier]
                limit = "Off-road legacy page limit · 7 discoveries" if group == "Off-Road Vehicles" else f"{group} page limit · {cap} discoveries"
                refill = sedan_room if qualifier == SEDAN_COUNTER else 0
                record["discoveryLimit"] = {"group":group,"room":refill or max(0, cap-old),"reason":limit}
                if refill:
                    record["discoveryRefill"] = True
                elif old >= cap:
                    reason = limit
            if reason:
                record["discoveryBlock"] = reason
                record["values"].append({"label": "Discovered", "type": "boolean", "value": False,
                                         "readOnly": True, "hint": reason})
            else:
                record["values"].append({"label": "Discovered", "type": "boolean", "value": False,
                                     "section": "dbf71c51", "path": f"/discover/{key:08x}",
                                     "mode": "vehicle_discovery", "expected": False, "discoveryGroup": group})
                if tab != "standouts":
                    record["discoverDriven"] = dict(label="Discover + Driven", recordName=label, type="boolean", value=False,
                                                section="dbf71c51", path=f"/discover-driven/{key:08x}",
                                                mode="vehicle_discovery", expected=False)
        else:
            model = models.get(key, {}).get("model")
            grade = vehicles.grade(model)
            if grade == "likely":
                reason = "Likely mapping · game-written discovery unverified"
            elif model in vehicles.NOT_OFFERED:
                why = vehicles.NOT_OFFERED[model]
                reason = ("Legacy mapping · discovery key unverified" if why.startswith("key weak") else
                          "Edition or pack entitlement · discovery grant unavailable")
            else:
                reason = "Individual discovery unavailable"
            record["discoveryBlock"] = reason
            record["values"].append({"label": "Discovered", "type": "boolean", "value": False,
                                     "readOnly": True, "hint": reason})
        result.append(record)

    if tab == "standouts":
        presets = sorted(presets,
                         key=lambda item: STANDOUT_RANK.get(item["hash"], len(STANDOUT_RANK)))
        qualifiers = standout_kit_qualifiers(presets)
        stats = None
        if sum(entry[0] == featurelib.STATS for entry in editor._save.ents) == 1:
            try:
                stats = StatFields(editor)
                duplicates = duplicate_stat_keys(stats.stats)
            except (ValueError, KeyError, TypeError, IndexError, money.SaveError):
                stats = None
        for n, preset in enumerate(presets, 1):
            ident = preset["hash"]
            match = STANDOUTS.get(ident)
            if choice and (not match or match["group"] != choice):
                continue
            key = int(ident, 16)
            label = match["name"] if match else f"Unresolved standout {n}"
            group = match["group"].replace("-and-", " & ").replace("-", " ").title() if match else "Unclassified"
            add(key, standout_names.get(key, label), group)
            if ident in families:
                result[-1]["baseFamily"] = families[ident]
                result[-1]["searchAliases"] = families[ident]["name"]
            source = standout_source(preset, result[-1]["label"])
            if source == "Wyman restoration reward":
                result[-1]["description"] += " · Wyman’s Classic Car Collection"
            result[-1].update(inferred=not source, pairingSource=source)
            if key not in seen and key not in listed and key not in models and verified_standout_key(preset,result[-1]["label"]):
                control = dict(section="dbf71c51", mode="standout_discovery", type="boolean",
                               value=False, expected=False,
                               hint="Compendium flag only. Standout counters and garage inventory stay unchanged.")
                result[-1]["values"] = [dict(control, label="Discovered", path=f"/discover-standout/{ident}")]
                result[-1]["discoverDriven"] = dict(control, label="Discover + Driven", recordName=result[-1]["label"],
                                                     path=f"/discover-driven-standout/{ident}")
            if stats is not None and ident in qualifiers:
                attach(result[-1], kit_collected_field(stats, duplicates, qualifiers[ident]))
        return result

    def rank(pair):
        key, record = pair
        return MODEL_RANK.get("taxi" if key == vehicles.TAXI_KEY else record["model"], len(MODEL_RANK))

    for key, model in sorted(models.items(), key=rank):
        page = base_vehicle_page(key, model["model"])
        if not page:
            continue
        if page in CAR_CATEGORIES:
            group = "cars"
        elif page in SERVICE_CATEGORIES:
            group = "service"
        else:
            group = page.lower()
        if group != tab or (choice and group in ("cars", "service") and page.lower() != choice):
            continue
        add(key, model["name"], " · ".join([page, *model["aliases"]]))
        if model["model"]:
            result[-1]["garageModel"] = f'{vehicles.key_of(model["model"]):08x}'
        family_key = f"{key:08x}"
        if family_key in family_counts:
            result[-1]["standoutCount"] = family_counts[family_key]
    return result


MEDALS = {n: activities2._medal_name(n).title() for n in range(5)}


class StatFields:
    """Resolve the current save's stat addresses without positional assumptions."""
    def __init__(self, editor):
        text = editor._save.text(featurelib.STATS)
        self.stats = featurelib.Stats(text)
        self.root = json.loads(text)["$0x7a47cb05"]["$0x0635cbd9"]
        self.path = editor._stat_value_path

    def get(self, label, base, qualifier=0, owner="story000", unit=None, options=None):
        saved = self.stats.row(base, qualifier, owner)
        if saved is None:
            return None
        value = saved["value"]
        kind = "boolean" if type(value) is bool else "integer" if type(value) is int else "number"
        field = dict(label=label, type=kind, value=value, unit=unit, section="0635cbd9",
                     path=self.path(self.root, saved["group"], saved["row"]))
        if options and value in options:
            field.update(options=options, mode="race_medal")
        return field


def attach(record, *fields, group=None):
    if group:
        record["editGroup"] = group
    record["values"].extend(f for f in fields if f is not None)
    return record


# Hashmap dee150bcfbe7. Series numbers identify save records, not map order.
# Do not use the historical random venue suggestions to target edits.
RACE_SERIES = {
    f"{money.joaat(prefix + format(index, '02d')):08x}": (series, index + 1)
    for prefix, series, count in (("motosportparktrack", "Motorsport Park", 8),
                                  ("offroadracebeachdriving", "Beach off-road", 6))
    for index in range(count)
}


RACE_STATS = (("Entered","racesplayed"), ("Completed","racescompleted"),
              ("Won","raceswon"), ("Lost","raceslost"), ("Cash won","cashwon"))
RACE_HISTORY = (
    ("Unique races completed", "uniqueracescompleted", 0),
    ("Total races lost", "raceslost", 0),
    ("Races won · Super", "raceswon", "super"),
    ("Races won · Sports", "raceswon", "sports"),
    ("Races won · Muscle", "raceswon", "muscle"),
)


def duplicate_stat_keys(stats):
    tables = stats.tables
    duplicates = set()
    if len(stats.where) != sum(len(g["value"]) for g in stats.groups.values()):
        seen = set()
        for g in stats.groups.values():
            for b,q,o in zip(g["base"],g["qual"],g["owner"],strict=True):
                key = (tables["base"][b],tables["qual"][q],tables["owner"][o])
                if key in seen:
                    duplicates.add(key)
                seen.add(key)
    return duplicates


def verified_trial_medals(fields):
    """Map unique challenge qualifiers to their exact editable medal controls."""
    duplicates = duplicate_stat_keys(fields.stats)
    result = {}
    for key in TRIAL_REWARD:
        identity = (featurelib.h("highestmedal"), key, featurelib.h("story000"))
        row = fields.stats.row("highestmedal", key)
        if (row and identity not in duplicates and row["type"]=="u8"
                and type(row["value"]) is int and row["value"] in MEDALS):
            result[key] = fields.get("Medal", "highestmedal", key, options=MEDALS)
    return result


def race_records(items, groups, fields):
    """Match immutable race qualifiers even when a save has spare or repeated rows."""
    from race_course_names import COURSES
    order = {featurelib.hexid(q):i for i,q in enumerate(activities2.RACES,1)}
    multiplicity = Counter(item["id"] for item in items)
    stats = fields.stats
    duplicates = duplicate_stat_keys(stats)
    result = []
    for ident in sorted(multiplicity):
        known = [g["label"] for g in groups if ident in g["mapped_races"]]
        series,number = RACE_SERIES.get(ident,(None,order.get(ident,0)))
        label = f"{series or 'Race'} {number}" if number else "Unmatched race"
        group = known[0] if len(known)==1 else None
        identity = race_results.race_stat_identities().get(ident)
        pool_label = None
        if identity:
            group, pool_label = race_results.RACE_POOL_LABELS[int(identity["pool"], 16)]
            label = identity["name"] or label
        record = row(label,pool_label or group or ("Venue unconfirmed" if series else "Unassigned"),None)
        record["editGroup"] = group or series or record["description"]
        record["raceOrder"] = number
        alias = COURSES.get(ident)
        if alias and ident in order and money.joaat(alias)==int(ident,16):
            record["courseCode"] = alias.removeprefix("course_").replace("_"," ").upper()
            record["courseAlias"] = alias
        record["unverified"] = not (identity or group or series)
        blocked = ident not in order or multiplicity[ident]!=1 or (not identity and len(known)>1)
        repeated = multiplicity[ident] > 1
        if not blocked:
            q = int(ident,16)
            for _,base in RACE_STATS:
                saved = stats.row(base,q)
                if (not saved or saved["type"]!="u32" or
                        (featurelib.h(base),q,featurelib.h("story000")) in duplicates):
                    repeated |= (featurelib.h(base),q,featurelib.h("story000")) in duplicates
                    blocked = True
                    break
        if blocked:
            record["lockedRace"] = "Duplicate race ID" if repeated else "Missing or ambiguous race data"
            record["description"] = "Read only"
            record["values"] = [dict(label=name,type="string",value="—",readOnly=True) for name,_ in RACE_STATS]
        else:
            record["values"] = [dict(fields.get(name,base,q,unit="money" if name=="Cash won" else None),
                                     sectionName=label,raceUnsigned=True) for name,base in RACE_STATS]
            record["raceVenue"] = group
        result.append(record)
    return result


# Unqualified game stats only. Cabinet leaderboards, world flags and qualified
# character/level stats have separate identities and are not mirrors.
ARCADE_STATS = {
    "arcadegametenebrae": [
        ("End seen","endseen","bool"), ("No puzzle failures","completewithoutfailingpuzzle","bool"),
        ("Fourth wall broken","brokefourthwall","bool"), ("Door to Beyond entered","entereddoortobeyond","bool")],
    "arcadegamesurvivor": [
        ("Kills","kills","int32"), ("Deaths","deaths","u32"), ("Extractions","extractions","u32"),
        ("Highest level","highestcharacterlevel","u32"), ("Core cards","corecardsunlocked","u32"),
        ("Obsidian cards","obsidiancardsunlocked","u32")],
    "arcadegametimejackersrewind": [
        ("Kills","kills","int32"), ("Chronos collected","chronoscollected","int32"),
        ("Under 20 minutes","completewithin20minutes","bool"),
        ("Pistol only in the past","completepastusingonlypistol","bool"),
        ("Data vault and back to slums","reachdatavaultandreturntoslums","bool")],
    "arcadegamebangforyourbuck": [
        ("Stages completed","stagescompleted","int32"), ("Crates found","cratesdiscovered","int32"),
        ("Top-scoring cabinets","cabinetswithtopscore","int32"), ("Shots","shots","int32"),
        ("Hits","hits","int32"), ("Headshots","headshots","int32"),
        ("Average accuracy","averageaccuracy","float"), ("Total earnings","totalearnings","int64"),
        ("Stage cleared after killing all does","completestagedespitekillingalldoes","bool")],
}


def game_stat(fields, owner, duplicates, name, base, kind, qualifier=0):
    key = (featurelib.h(base),featurelib.h(qualifier) if qualifier else 0,featurelib.h(owner))
    saved = fields.stats.row(base,qualifier,owner)
    if not saved or key in duplicates or saved["type"] != kind:
        return dict(label=name,type="string",value="Unknown",readOnly=True)
    unit = {"totalplayingtimems":"ms","averageaccuracy":"percent"}.get(base)
    # A sibling can have the same value or move into this address after a rebuild.
    identity = [*key,kind,str(saved["value"])]
    return dict(fields.get(name,base,qualifier,owner,unit),gameType=kind,mode="game_stat",expected=identity)


TRIAL_HIGHEST_JUMPS = {featurelib.h(q) for q in ("mudclubairtime", "hamletbackyardbmx", "waningsandsmx")}
STUNT_PERFORMANCE = {
    "jumps": (
        ("Farthest distance", "farthestdist", "stuntjumps", "m"),
        ("Most height gained", "mostheightgained", "stuntjumps", "m"),
    ),
    "base": (
        ("Longest skydive", "longestskydive", 0, None),
        ("Longest survived freefall", "longestsurvivedfreefall", 0, None),
        ("Longest survived freefall from ejection", "longestsurvivedfreefallfromejection", 0, None),
    ),
}
ACTIVITY_FLOAT_MAX = 3.4028234663852886e38


def activity_float_value(stats, duplicates, base, qualifier):
    identity = (featurelib.h(base), featurelib.h(qualifier), featurelib.h(featurelib.STORY))
    row = stats.row(*identity)
    if row and row["type"] == "float" and identity not in duplicates:
        value = row["value"]
        if type(value) is float and 0 <= value <= ACTIVITY_FLOAT_MAX:
            return value
    return None


def activity_performance_field(fields, duplicates, name, base, qualifier, unit=None):
    if activity_float_value(fields.stats, duplicates, base, qualifier) is None:
        return None
    item = game_stat(fields, featurelib.STORY, duplicates, name, base, "float", qualifier)
    return dict(item, unit=unit, activityPerformance=True, sourcePath=item["path"])


def stunt_performance(fields, duplicates, choice):
    for name, base, qualifier, unit in STUNT_PERFORMANCE.get(choice, ()):
        item = activity_performance_field(fields, duplicates, name, base, qualifier, unit)
        if item:
            yield item


def _race_history(fields, duplicates):
    controls = []
    for label, base, qualifier in RACE_HISTORY:
        item = game_stat(fields, featurelib.STORY, duplicates, label, base, "u32", qualifier)
        value = item["value"]
        if type(value) is int and 0 <= value <= featurelib.savedit.TYPE_RANGE["u32"][1]:
            controls.append(dict(item, raceHistory=True, sourcePath=item["path"]))
    return controls


def race_history(editor):
    if sum(entry[0] == featurelib.STATS for entry in editor._save.ents) != 1:
        return []
    fields = StatFields(editor)
    return _race_history(fields, duplicate_stat_keys(fields.stats))


def standout_kit_qualifiers(presets):
    # Verified name in generated/standout-pairings.tsv for the compendium
    # entry whose reference label has no internal preset name.
    corrections = {"6ee4bce0": "vehiclepreset_emerus_cmp_cartheftring_preset1"}
    ids = Counter(preset["hash"] for preset in presets)
    pairs = []
    for preset in presets:
        ident = preset["hash"]
        name = corrections.get(ident, preset.get("internal"))
        if ident in STANDOUTS and name and name.startswith("vehiclepreset_"):
            pairs.append((ident, featurelib.h(name)))
    qualifiers = Counter(qualifier for _, qualifier in pairs)
    return {ident: qualifier for ident, qualifier in pairs if ids[ident] == qualifiers[qualifier] == 1}


def kit_collected_field(fields, duplicates, qualifier):
    field = game_stat(fields, "story000", duplicates, "Kit collected", "kitcollected", "bool", qualifier)
    if type(field["value"]) is bool:
        return dict(field, mode="kit_collected",
                    hint="Saved kit flag. Discovery, ownership and collection totals are separate.")
    return None


EXTRA_KIT_CHOICES = {
    "kit-modifications": ("vehiclemod_", "Saved modification"),
    "kit-presets": ("vehiclepreset_", "Saved preset"),
}


def extra_vehicle_kit_rows(editor, choice):
    import vehicle_kit_records

    if sum(entry[0] == featurelib.STATS for entry in editor._save.ents) != 1:
        return []
    try:
        fields = StatFields(editor)
        duplicates = duplicate_stat_keys(fields.stats)
    except (ValueError, KeyError, TypeError, IndexError, money.SaveError):
        return []
    prefix, description = EXTRA_KIT_CHOICES[choice]
    rows = []
    for qualifier, (internal, model, detail) in vehicle_kit_records.BY_ID.items():
        if not internal.startswith(prefix):
            continue
        field = kit_collected_field(fields, duplicates, qualifier)
        if field:
            rows.append(dict(label=f"{model} · {detail}", description=description,
                             sectionName="Vehicles", values=[field], vehicleKit=True))
    return sorted(rows, key=lambda row: row["label"].casefold())


def kit_collected_controls(editor, paths):
    """Resolve all requested kit fields against one current stat snapshot."""
    import variant_fields
    import vehicle_kit_records

    if sum(entry[0] == featurelib.STATS for entry in editor._save.ents) != 1:
        return {}, None
    fields = StatFields(editor)
    owners = Counter(iter(variant_fields.CATALOG))
    owners.update(standout_kit_qualifiers(catalog("ref-unique-vehicles")["items"]).values())
    owners.update(iter(vehicle_kit_records.BY_ID))
    duplicates = duplicate_stat_keys(fields.stats)
    controls = {}
    for path in paths:
        parts = path.split("/")
        if len(parts) not in (6, 7) or not parts[-1].isascii() or not parts[-1].isdigit() or len(parts[-1]) > 10:
            continue
        group = fields.stats.groups.get(parts[3])
        index = int(parts[-1])
        if group is None or group["type"] != "bool" or index >= len(group["value"]):
            continue
        base = fields.stats.tables["base"][group["base"][index]]
        owner = fields.stats.tables["owner"][group["owner"][index]]
        if base != featurelib.h("kitcollected") or owner != featurelib.h("story000"):
            continue
        qualifier = fields.stats.tables["qual"][group["qual"][index]]
        if owners[qualifier] != 1:
            continue
        field = kit_collected_field(fields,duplicates,qualifier)
        if field and field["path"] == path:
            controls[path] = field
    return controls, fields.stats


def kit_collected_control(editor, path):
    return kit_collected_controls(editor,[path])[0].get(path)


GOLF_NAMES = {
    "dinogolf":"Dino Golf Challenge",
    "leaflinksgolf":"Leaf Links Golf Challenge",
    "mounthailesgolf":"Mount Hailes Golf Challenge",
}


def challenge_course(fields,owner,label,duplicates):
    def stat(name,base,kind="int32",q=0):
        return dict(game_stat(fields,owner,duplicates,name,base,kind,q),challengeGolf=True)
    done=stat("Completed","coursecompleted","bool")
    record=row(label,"Golf challenge",done["value"] if done["type"]=="boolean" else None)
    record["editGroup"]="Golf challenges"
    record["values"].extend([done,stat("Full challenge","fullchallengecompleted","bool"),
                             stat("Best score","bestscore"),stat("Holes in one","holesinone"),
                             stat("Longest drive","longestdrive","float")])
    record["holes"]=[
        [stat(f"Hole {index+1} · {name}",base,q=f"locationshole{index}")
         for name,base in [("Best score","bestscore"),("Holes in one","holesinone"),("Raw best time","besttime")]]
        for index in range(18)]
    return record


DRONE_GLOBAL = (("Venue counter","droneracesfound","u8"),("Route counter","droneracesroutescompleted","int32"))
DRONE_SITE = (("Found","found","bool"),("Counter","routescompleted","u8"),("Venue best","besttime","int64"))
DRONE_ROUTE = (("Route result","completionstate","u8"),("Attempts","attempts","int32"),("Best time","besttime","int64"))


def drone_stats(fields,duplicates,owner,route=None):
    schema = DRONE_ROUTE if route else DRONE_GLOBAL if owner=="story000" else DRONE_SITE
    for label,base,kind in schema:
        entry = game_stat(fields,owner,duplicates,label,base,kind,route or 0)
        if base=="completionstate":
            if entry["type"]!="integer" or entry["value"] not in DRONE_STATES:
                yield dict(label=label,value="Unknown",readOnly=True,type="string")
                continue
            entry["options"]=dict(DRONE_STATES)
        if base=="besttime":
            entry.update(unit="ms",trialTime=True)
        yield entry


def game_control(editor, path):
    fields = StatFields(editor)
    duplicates = duplicate_stat_keys(fields.stats)
    if sum(entry[0] == featurelib.STATS for entry in editor._save.ents) == 1:
        import stats_progression
        for control in stats_progression.standalone_controls(fields, duplicates):
            if control["path"] == path:
                return control
        for field in _race_history(fields, duplicates):
            if field["path"] == path:
                return field
        for qualifier in TRIAL_HIGHEST_JUMPS:
            jump = activity_performance_field(fields, duplicates, "Highest jump", "highestjump", qualifier)
            if jump and jump["path"] == path:
                return jump
        for choice in STUNT_PERFORMANCE:
            for field in stunt_performance(fields, duplicates, choice):
                if field["path"] == path:
                    return field
        story = story_result_control(editor._save, fields, duplicates, path)
        if story:
            return story
        import animal_history
        import bottle_records
        animal_history_field = animal_history.control(fields, duplicates, path)
        if animal_history_field:
            if tuple(animal_history_field["expected"][:3]) == animal_history.BRET_SPECIES_SOLD:
                return _bret_species_sold(fields, duplicates)
            return animal_history_field
        bottle_field = bottle_records.control(fields, duplicates, path)
        if bottle_field:
            return bottle_field
        for qualifier, label in EQUIPMENT:
            acquired = equipment_acquired_control(fields, duplicates, qualifier, label)
            if acquired and acquired["path"] == path:
                return acquired
            time_used = equipment_time_control(fields, duplicates, qualifier, label)
            if time_used and time_used["path"] == path:
                return time_used
        count = equipment_acquired_count(fields, duplicates)
        if count and count["path"] == path:
            return count
        for qualifier, label in EQUIPMENT + EQUIPMENT_USAGE_SUMMARY:
            usage = equipment_usage_control(fields, duplicates, qualifier, label)
            if usage and usage["path"] == path:
                return usage
        for group in SPORT_HISTORY:
            for row in sport_history_rows(fields, duplicates, group):
                for entry in row["values"]:
                    if entry["path"] == path:
                        return entry
        for row in (gym_exercise_rows(fields, duplicates) + gym_exercise_rows(fields, duplicates, times=True)
                    + gym_activity_rows(fields, duplicates)):
            for entry in row["values"]:
                if entry["path"] == path:
                    return entry
    for owner in ("story000",*activities2.DRONE_VENUES):
        for route in ((None,) if owner=="story000" else (None,*activities2.DRONE_ROUTES)):
            for entry in drone_stats(fields,duplicates,owner,route):
                if entry.get("path")==path and entry.get("mode")=="game_stat":
                    return entry
    specs = [(label,base,"pool","int32") for label,base in POOL_COUNTERS]
    for q in activities2.POOL_VENUES:
        specs.extend([("Opponent flag",activities2.B_POOL_FLAG,q,"bool"),("Wins","gameswon",q,"int32")])
    specs.extend(("Completed","tablecompleted",q,"bool") for q in POOL_TABLE_LABELS)
    specs.append(("Course counter","golfcoursescompleted",0,"int32"))
    specs.extend(SHOT_STATS)
    for q, _ in HOOP_AREAS:
        specs.extend([("Found counter","hoopfound",q,"u32"),("Scored counter","hoopscored",q,"u32")])
    for n in range(hoops.N_HOOPS):
        q = hoops.hoop_name(n)
        specs.extend([("Found","hoopfound",q,"bool"),("Scored","hoopscored",q,"bool")])
    for spec in specs:
        entry = sport_stat(fields,duplicates,*spec)
        if entry.get("path")==path and entry.get("mode")=="game_stat":
            return entry
    for entry in arcade_totals(fields,duplicates):
        if entry.get("path")==path and entry.get("mode")=="game_stat":
            return entry
    for entries, reader in [(activities2.ARCADE,arcade_record),(activities2.MINIGOLF,golf_record),
                            (GOLF_NAMES.items(),challenge_course)]:
        for owner, name in entries:
            row = reader(fields,owner,name,duplicates)
            for entry in [*row["values"], *(v for pair in row.get("holes",[]) for v in pair)]:
                if entry.get("path")==path and entry.get("mode")=="game_stat":
                    return entry
    if sum(entry[0] == featurelib.STATS for entry in editor._save.ents) == 1:
        for row in _contact_total_rows(fields, duplicates):
            for field in row["values"]:
                if field["path"] == path:
                    return field
        for values in _contact_counters(fields, duplicates).values():
            for field in values:
                if field.get("path") == path and field.get("mode") == "game_stat":
                    return field
    return None


def golf_record(fields, owner, label, duplicates):
    def stat(name, base, qualifier=0, kind="int32"):
        return game_stat(fields,owner,duplicates,name,base,kind,qualifier)

    done = stat("Completed","coursecompleted",kind="bool")
    record = row(label,"Mini golf",done["value"] if done["type"]=="boolean" else None)
    record["editGroup"] = "Mini golf"
    record["values"].extend([done,stat("Play time","totalplayingtimems",kind="int64"),
                             stat("Wins","gameswon"),stat("Losses","gameslost"),
                             stat("Within par","gameswithinpar"),stat("Holes in one","holesinone")])
    for size, qualifier in [(9,"holes09"),(18,activities2.HOLES18)]:
        for name,base in [("Rounds","gamescompleted"),("Best score","bestscore"),("With partner","gameswithpartner")]:
            record["values"].append(stat(f"{size} holes · {name}",base,qualifier))
    record["holes"] = [
        [stat(f"Hole {index+1} · {name}",base,f"locationshole{index}")
         for name,base in [("Best score","bestscore"),("Holes in one","holesinone")]]
        for index in range(18)]
    return record


def arcade_totals(fields, duplicates):
    specs = [("Any started","started","bool"), ("Any completed","completed","bool"),
             ("Started counter",activities2.B_GAMES_PLAYED,"u8"),
             ("Completed counter",0x57e18f3a,"u8"), ("Total play time","totalplayingtimems","int64")]
    return [game_stat(fields,activities2.ARCADE_ANY,duplicates,*spec) for spec in specs]


def arcade_record(fields, owner, label, duplicates):
    schema = [("Started","started","bool"), ("Completed","completed","bool"),
              ("Play time","totalplayingtimems","int64"), *ARCADE_STATS.get(owner, ())]
    values = [game_stat(fields,owner,duplicates,*spec) for spec in schema]
    done = values[1]["value"]
    record = row(label,"Arcade game completed",done if type(done) is bool else None)
    import arcade_fields
    for group, name, base, kind, qualifier in arcade_fields.schema(owner):
        entry=game_stat(fields,owner,duplicates,name,base,kind,qualifier)
        entry["cabinetGroup"]=group
        if name.startswith("Unidentified "):
            entry["cabinetGroup"]="Unmapped · "+group
            entry["qualifierId"]=f"0x{qualifier:08x}"
        values.append(entry)
    if owner=="arcadegamesurvivor":
        flag = fields.stats.row("bestscore",0,owner)
        key = (featurelib.h("bestscore"),0,featurelib.h(owner))
        record["unverifiedScoreFlag"] = flag["value"] if flag and flag["type"]=="bool" and key not in duplicates else None
    record["values"].extend(values)
    return record


def activity_rows(data, tab, editor):
    import drone_route_milestones
    fields = StatFields(editor)
    game_duplicates = duplicate_stat_keys(fields.stats) if tab in ("games","sports","top-fun-drones","racing-challenges") else set()
    stat = fields.get
    trials = {activities2._name(q): q for q, _ in activities2.RACE_CHALLENGES}
    verified = verified_trial_medals(fields) if tab=="racing-challenges" else {}
    map_results = race_results.trial_map_records(editor._save) if tab=="racing-challenges" else {}
    drone_milestones = drone_route_milestones.snapshot(editor._save) if tab=="top-fun-drones" else {}
    pool = {activities2._name(q): q for q in activities2.POOL_VENUES}
    lines = {"sports": ("minigolf", "pool"), "racing": ("races",),
             "racing-challenges": ("racechallenges",), "shooting-ranges": ("shootingranges",),
             "games": ("videogames",), "top-fun-drones": ("drones",)}
    result = []
    groups = catalog("race-groups-map")["groups"] if tab == "racing" else []
    for line in activities2.read(data)["lines"]:
        key = line["key"]
        if key not in lines.get(tab, ()):
            continue
        if key == "races":
            result.extend(race_records(line["items"],groups,fields))
            continue
        for n, item in enumerate(line["items"], 1):
            if key == "racechallenges":
                label = activity_label(RACE_TRIALS, item["id"], clean(item["label"], f"Race challenge {n}"))
                q = trials[item["id"]]
                saved_medal = verified.get(featurelib.h(q))
                known = saved_medal is not None and saved_medal["value"]==item["medal"]
                medal = saved_medal if known else dict(
                    label="Medal", value="Unknown", readOnly=True, type="string")
                title,base,best=trial_best(fields.stats,game_duplicates,q)
                control=(stat(title,base,q,unit="ms" if base=="besttime" else None)
                         if best is not None else dict(label=title,value="Unknown",readOnly=True,type="string"))
                if best is not None:
                    control["mode"]="trial_time" if base=="besttime" else "trial_score"
                map_result = map_results.get(featurelib.h(q))
                control["mapBest"] = map_result[2] if map_result else None
                result.append(attach(row(label, "Race challenge", item["medalName"] if known else "Unknown"),
                    medal,control))
                result[-1]["trialKey"] = featurelib.h(q)
                if featurelib.h(q) in TRIAL_HIGHEST_JUMPS and sum(entry[0] == featurelib.STATS for entry in editor._save.ents) == 1:
                    jump = activity_performance_field(fields, game_duplicates, "Highest jump", "highestjump", q)
                    if jump:
                        result[-1]["values"].append(dict(jump, recordName=label))
                if medal is not None:
                    medal["rewardGroup"] = TRIAL_REWARD.get(featurelib.h(q))
            elif key == "shootingranges":
                record = row(item["rangeLabel"], f"{item['venue'].title()} · {item['tier'].title()}",
                             item["medalName"] if type(item["medal"]) is int and item["medal"] in MEDALS else "Unknown", **{"Best score": item["bestScore"]})
                record["medal"] = item["medal"]
                record["course"] = item["id"]
                record["venue"] = item["venue"]
                record["difficulty"] = item["tier"]
                result.append(record)
            elif key == "drones":
                venue = next((name for name in DRONE_VENUES if name.lower().replace(" ", "") == item["id"]),
                             f"Drone venue {n}")
                for route in item["routes"]:
                    q, owner = route["route"], item["id"]
                    state, attempts, best = drone_stats(fields,game_duplicates,owner,q)
                    rec = row(venue,q.replace("route","Route ").title(),DRONE_STATES.get(state["value"]))
                    rec.update(droneOwner=owner,droneRouteId=q)
                    rec["droneMilestones"] = drone_route_milestones.compare(drone_milestones.get((owner,q)), state["value"])
                    result.append(attach(rec,state,attempts,best))
            elif key == "pool":
                venue = activity_label(POOL_VENUES, item["id"], f"Pool opponent {n}")
                q = pool[item["id"]]
                flag = sport_stat(fields,game_duplicates,"Opponent flag",activities2.B_POOL_FLAG,q,"bool")
                wins = sport_stat(fields,game_duplicates,"Wins","gameswon",q,"int32")
                result.append(attach(row(venue, "Pool opponent", flag["value"] if flag["type"]=="boolean" else None),
                                     flag, wins, group="Pool"))
            elif key == "minigolf":
                result.append(golf_record(fields,item["id"],item["label"],game_duplicates))
            elif key == "videogames":
                result.append(dict(arcade_record(fields,item["id"],item["label"],game_duplicates),
                                   arcadeOwner=item["id"]))
                if item["id"]=="arcadegamesurvivor":
                    import arcade_fields
                    result[-1]["values"].extend(arcade_fields.survivor_fields(editor._save))
    if tab == "racing-challenges":
        return menu_order(result, "label", RACE_TRIALS.values())
    if tab == "top-fun-drones":
        return menu_order(result, "label", DRONE_VENUES)
    if tab == "shooting-ranges":
        return menu_order(result, "label", ("Saloon Range", "Hunting Range", "Zombie Range",
                          "Cops & Robbers Range", "Market Range", "Alien Range", "3-Point Range",
                          "Hook Range", "Loop Range", "Maze Range", "Compound Range", "Villa Range"))
    if tab == "racing":
        result.sort(key=lambda r: r["raceOrder"] or 999)
        return menu_order(result, "editGroup", ("Hit 'n' Run VC", "Motorsport Park", "Beach off-road"))
    if tab == "games":
        access=pf.arcade_access_fields(editor._save)
        for game in result:
            game["values"].append(access.get(game.pop("arcadeOwner"),
                                         dict(label="Unlocked",type="string",value="Unknown",readOnly=True)))
        return menu_order(result, "label", ("Tenebrae Lux", "Street Trash III Dezombifier (survivor)",
                          "Time Jackers Rewind", "Bang for Your Buck"))
    if tab == "sports":
        pool = menu_order([r for r in result if r.get("editGroup") == "Pool"],
                          "label", POOL_VENUES.values())
        result = [r for r in result if r.get("editGroup") != "Pool"]
        result.extend(challenge_course(fields,owner,label,game_duplicates) for owner,label in GOLF_NAMES.items())
        result.extend(basketball_rows(fields,game_duplicates))
        result.extend(pool)
        pool_totals = [sport_stat(fields, game_duplicates, label, base, "pool", "int32") for label, base in POOL_COUNTERS]
        if sum(entry[0] == featurelib.STATS for entry in editor._save.ents) == 1:
            pool_totals.extend(value for history in sport_history_rows(fields, game_duplicates, "Pool totals")
                               for value in history["values"])
        result.append(attach(dict(label="Pool", description="Independent saved counters", sectionName="Pool totals", values=[]),
                             *pool_totals, group="Pool totals"))
        for q, venue in POOL_TABLE_LABELS.items():
            done = sport_stat(fields,game_duplicates,"Completed","tablecompleted",q,"bool")
            result.append(attach(row(venue,"Pool table",done["value"] if done["type"]=="boolean" else None),
                                 done,group="Pool tables"))
        try:
            docs, count, reason = gym_fields.inspect_save(data)
        except (featurelib.FeatureError, money.SaveError, KeyError, ValueError, IndexError, TypeError):
            docs, count, reason = set(), None, "Membership inventory unavailable"
        duplicates = game_duplicates
        for gid, qual, name, area, grade in (*gyms.GYMS, (None,"musclesands","Muscle Sands","Free gym",None)):
            used = stat("Used","gymused",qual)
            if not used or used["type"]!="boolean" or (featurelib.h("gymused"),featurelib.h(qual),featurelib.h("story000")) in duplicates:
                used = dict(label="Used",type="string",value="Unknown",readOnly=True)
            known = reason not in ("Membership inventory unavailable","Membership documents need verification")
            status = "Free" if not gid else gid in docs if known else None
            desc = area + (" · Likely match" if grade=="likely" else "")
            rec = row(name,desc,status)
            rec["membershipInfo"] = dict(owned=len(docs) if known else None, counter=count, reason=reason)
            give = None
            if gid and not status and not reason:
                give = dict(label="Add membership",mode="gym_membership",type="boolean",
                            value=False,path=gym_fields.PREFIX+gid,section=gym_fields.SECTION,gymGrade=grade)
            result.append(attach(rec,used,give,group="Gyms"))
        import weapon_records
        result.extend(weapon_records.gear_rows(fields,game_duplicates))
    return result


KENTON = collectibles2.kentondata.TREASURES


# Descriptive labels from the internal keys, not localized item names.
DIVE_LABELS = {
    "divespotnorthgoldcup": "Gold cup", "divespotnorthgoldbracelet": "Gold bracelet",
    "divespotnorthavianplate": "Avian plate", "divespotnorthgoldfish": "Gold fish",
    "divespotnorthgoldbar": "Gold bar", "divespotwestbeltbuckle": "Belt buckle",
    "divespotwestsundial": "Sundial", "divespotwestceramiccharacter": "Ceramic character",
    "divespotwesteggtimer": "Egg timer", "divespotwestgoldwhistle": "Gold whistle",
    "divespotweststarchart": "Star chart",
}


def sale_earnings(stats, repeated, qualifier):
    """Keep story totals independent of each character's int64 records."""
    result = {}
    for label,owner in (("Total","story000"),("Jason",0x25350e5c),("Lucia",0xb3634b85)):
        base = "lifetimemoneyearned"
        row = stats.row(base,qualifier,owner)
        key = (featurelib.h(base),featurelib.h(qualifier),featurelib.h(owner))
        if row and row["type"]=="int64" and type(row["value"]) is int and key not in repeated:
            result[label] = "$"+format(row["value"],",").replace(",",".")
    return result


def ocio_pickups(tables):
    """Ocio stores piece counts, independently of the seven treasure sites."""
    for key in collectibles2.DOUBLOONS_OCIO:
        positions = tables["I"]["pos"].get(key, [])
        pieces = None
        if len(positions) == 1:
            pieces = pf.ocio_quantity(collectibles2._entry(tables, "I", positions[0]))
        yield key, pieces


def ocio_rows(editor):
    tables = pf.ocio_tables(editor._save)
    quantities = dict(ocio_pickups(tables)) if tables else {}
    rows = []
    for number, key in enumerate(collectibles2.DOUBLOONS_OCIO, 1):
        record = pf.ocio_record(tables, key)
        quantity = quantities.get(key) if record is not None else None
        timestamp = pf._utc_text(record[0]) + "Z" if quantity and record[0] > 1 else None
        label = f"Pickup {number}"
        control = pf.ocio_control(key, record)
        if control:
            control["recordName"] = f"N.S. del Ocio · {label}"
        rows.append(dict(label=label, quantity=quantity, timestamp=timestamp,
                         status="Unknown" if quantity is None else "Found" if quantity else "Not found",
                         values=[control] if control else []))
    return rows


def kenton_audit(editor):
    tables = collectibles2._tables(editor._save.text(collectibles2.SEC))
    pieces = [n for _,n in ocio_pickups(tables)]
    sites = list(kenton_sites(kenton_rows(editor)))
    known = all(found is not None for _,_,(found,_) in sites)
    return dict(sites=len(sites),
                found=sum(found==size for _,size,(found,_) in sites) if known else None,
                sold=sum(sold==size for _,size,(_,sold) in sites) if known else None,
                ocio=sum(pieces) if None not in pieces and sum(pieces)<=10 else None)


def _with_collection_time(record, tables, key, verified):
    time = pf.collection_time_control(tables, key, verified)
    if time:
        record["collectionTime"] = dict(time, recordName=record["label"])
    return record


def kenton_rows(editor):
    tables = collectibles2._tables(editor._save.text(collectibles2.SEC))
    time_verified = pf.collection_time_layout(editor._save)
    states = {0: "Not found", collectibles2.DONE: "Found", collectibles2.RETURNED: "Sold"}
    records = []
    for site, items in KENTON.items():
        for number, key in enumerate(items, 1):
            positions = tables["U"]["pos"].get(int(key, 16), [])
            flag = collectibles2._entry(tables, "U", positions[0])[1] if len(positions) == 1 else None
            record = attach(row(DIVE_LABELS.get(items[key], f"Treasure {number}"), site, states.get(flag)),
                            pf.record_control(tables, int(key, 16)), group=site)
            records.append(_with_collection_time(record, tables, int(key, 16), time_verified))
    return records


def kenton_totals(rows):
    states = [r["values"][0]["value"] for r in rows]
    if "Unknown" in states:
        return None, None
    sold = states.count("Sold")
    return sold + states.count("Found"), sold


def kenton_sites(rows):
    for site, items in KENTON.items():
        group = [r for r in rows if r["description"] == site]
        yield site, len(items), kenton_totals(group) if len(group) == len(items) else (None, None)


def kenton_cleared(rows):
    cleared = 0
    for _, size, (found, sold) in kenton_sites(rows):
        if found is None or (found == size and sold != size):
            return None  # The exact point between finding and selling is unverified.
        cleared += sold == size
    return cleared


def place_expected(records, key):
    # Bound to this category only, independent of other updates in the same batch.
    rec = records.get(key)
    return [rec["bits"], *rec["words"]] if rec else []


def exploration_label(title, name, number):
    if title in pf.EXTRA_COLLECTIONS:
        return name
    if title=="Magazines, Books & Comics":
        return name.title()
    if title=="Luxury Watches":
        import watch_rewards
        if name in watch_rewards.PAIRS:
            return watch_rewards.label(name)
        brand={"blancgiroux":"B&G","novak":"Novak","crowex":"Crowex"}[name[:-3]]
        return f"{brand} · Record {int(name[-3:])}"
    if title=="Magazine Styles":
        import style_rewards
        return f"{style_rewards.LABELS[name[:-3]]} {int(name[-3:])}"
    return f"{title} · {number}"



def collection_time_record_name(key):
    for pool, label in ((collectibles2.AHOL, "Ahol piece"), (collectibles2.MURALS_1010, "1010 mural")):
        if key in pool:
            return f"{label} {list(pool).index(key) + 1}"
    ident = f"{key:08x}"
    for site, items in KENTON.items():
        if ident in items:
            return f"{site} · {DIVE_LABELS.get(items[ident], f'Treasure {list(items).index(ident) + 1}')}"
    for title, pool in pf.EXPLORATION.items():
        for number, (name, ident) in enumerate(pool.items(), 1):
            if ident == key:
                return exploration_label(title, name, number)
    return "Collection record"

def collection_rows(editor, data, tab):
    if tab == "collectible-cards":
        return editor._card_set_rows()
    if tab == "kenton-treasures":
        return kenton_rows(editor)
    pools = {"1010-murals": ("1010 mural", collectibles2.MURALS_1010),
             "ahol-street-art": ("Ahol street art", collectibles2.AHOL)}
    if tab in pools:
        tables = collectibles2._tables(editor._save.text(collectibles2.SEC))
        time_verified = pf.collection_time_layout(editor._save)
        label, keys = pools[tab]
        result = []
        for n, key in enumerate(keys, 1):
            found, other, missing = collectibles2._found(tables, "U", [key])
            state = "Missing record" if missing else "Unresolved" if other else "Found" if found else "Not found"
            if tab == "ahol-street-art":
                art = scan_records.ART[key]
                options = art["Possible categories"]
                caption = options if art["Options"] == "1" else "Possible categories · " + options
                control = pf.record_control(tables,key)
                rec = row(f"Ahol piece {n}",caption,state if control else "Unknown")
                rec["artCandidates"] = options.split(", ")
                rec["artFound"] = bool(found) if control else None
                result.append(_with_collection_time(attach(rec, control), tables, key, time_verified))
                continue
            record = attach(row(f"{label} {n}", "Collection record", state), pf.record_control(tables, key))
            result.append(_with_collection_time(record, tables, key, time_verified))
        return result
    if tab == "waink-locations":
        return scan_records.rows(editor._save)
    groups = collectibles2.read(data)["categories"]
    labels = {"magazines": "Magazines, Books & Comics", "bookswaps": "Book Swaps",
              "flamingos": "Cocaine Flamingos", "watches": "Luxury Watches",
              "magazinestyles": "Magazine Styles"}
    result = [row(labels[g["key"]], "Identified records", g["found"], Entries=g["entries"])
              for g in groups if g["key"] in labels]
    tables = collectibles2._tables(editor._save.text(collectibles2.SEC))
    time_verified = pf.collection_time_layout(editor._save)
    for title, pool in pf.EXTRA_COLLECTIONS.items():
        found, other, missing = collectibles2._found(tables, "U", pool.values())
        result.append(row(title, "Discovery only", found if not (other or missing) else None, Entries=len(pool)))
    for group in result:
        title = group["label"]
        group["detailRows"] = []
        if title=="Luxury Watches":
            import watch_rewards
            saved_watches=watch_rewards.status(editor._save)
            watch_inventory=watch_rewards.hw._owned(data)[0]
        if title=="Magazine Styles":
            import style_rewards
            style_info=style_rewards.inspect(editor._save,tables)
        for n, (name, key) in enumerate(pf.EXPLORATION[title].items(), 1):
            control = pf.record_control(tables, key)
            label = exploration_label(title,name,n)
            if title=="Luxury Watches":
                paired=name in watch_rewards.PAIRS
                hint="Wardrobe pairing unverified"
                if paired:
                    who,item=watch_rewards.garment(name)
                    hint="Already in wardrobe" if item in watch_inventory[who] else "Wardrobe grant available"
                site=watch_rewards.SITES.get(name)
                if site:
                    hint=collectibles2.gangs.MAP_NAMES[site][1]+" · "+hint
                found,taken=saved_watches[name]
                record=row(label,hint,control["options"][control["value"]] if control else None)
                if taken is False and found is False:
                    record["description"]="Use Gangs · "+hint
                    control=None
                if control:
                    control.update(linkedLoot=True,sectionName=label)
                record["diff_status"]="verified" if paired else "unverified"
                group["detailRows"].append(_with_collection_time(attach(record, control, group=title), tables, key, time_verified))
                continue
            if title=="Magazine Styles":
                kind=name[:-3]
                record=row(label,title,
                           control["options"][control["value"]] if control else None)
                record.update(editGroup=title,styleInfo=style_info,diff_status="unverified" if kind=="tattoo" else "group")
                record["description"]="No verified unlock pairing" if kind=="tattoo" else "Linked by group"
                group["detailRows"].append(_with_collection_time(record, tables, key, time_verified))
                continue
            record = attach(row(label, title, control["options"][control["value"]] if control else None), control, group=title)
            group["detailRows"].append(_with_collection_time(record, tables, key, time_verified))
    # The collection entry is independent of driving or discovering the car.
    by_name = {name: collectibles2.WYMAN[car] for car, name in WYMAN_REWARDS.values()}
    for vehicle in vehicle_rows(editor, "standouts", ""):
        if vehicle["pairingSource"] != "Wyman restoration reward":
            continue
        found, other, missing = collectibles2._found(tables, "U", [by_name[vehicle["label"]]])
        vehicle.update(editGroup="Wyman's Cars", sectionName="Collections")
        vehicle["values"].insert(0, dict(label="Collected", type="string", readOnly=True,
            value="Unknown" if other or missing else "Yes" if found else "No",
            hint="Wyman’s collection record. Driving the car does not change restoration progress."))
        result.append(vehicle)
    stat = StatFields(editor).get
    for spot in activities.read(data)["meditation"]["spots"]:
        result.append(attach(row(spot["label"], "Meditation completed", spot["done"]),
                             stat("Completed", activities.SPOT_BASE, int(spot["id"], 16)), group="Meditation"))
    _, records = discovery._state(editor._save.text(discovery.SEC))
    for g in discovery.read(data)["categories"]:
        if g["name"] and g["kind"] != "unknown" and g["name"] != "streetartahol":
            label = clean(g["label"], "Unresolved location")
            record = row(label, "Map discoveries", g["found"], Entries=g["locations"])
            done = g["state"] == "complete"
            key = int(g["id"],16)
            if (g["kind"] == "place" and g.get("padOk",True)
                    and g["locations"] == discovery.CATEGORIES[key][1]):
                record["values"].append(dict(
                    label="Discover all", mode="place_discovery", type="boolean",
                    section="940e954d", path="/place/"+g["id"], readOnly=done, value=done,
                    expected=place_expected(records,key), place=label,
                    remaining=g["locations"]-g["found"]))
            else:
                record["description"] = {"gang":"See Gangs","stunt":"See Stunts",
                                         "collectible":"See Collections"}.get(g["kind"],"Unverified layout")
            result.append(record)
    return result


_SUPER_JUMP_UNLOCK = 0x5469BC9C
_SUPER_JUMP_TRACKER = 0x0C7D4AE2
_TYPED_CHEAT_SCORES = {
    featurelib.hexid(_SUPER_JUMP_TRACKER): ("drawbridgejump", 0, "int32", ""),
    "9b29a915": ("kills", "runover", "int32", ""),
    "6ea8045f": ("evadedwantedlevel", "level3", "int32", ""),
    "95f34935": ("totalplayingtimems", "partnerhandholding", "int64", "ms"),
}
_CHEAT_TRACKER_ERRORS = (featurelib.money.SaveError, ValueError, TypeError, KeyError, IndexError)


def _cheat_tracker_snapshot(save):
    if sum(entry[0] == challenges.SEC for entry in save.ents) == 1:
        try:
            text = save.text(challenges.SEC)
            return text, challenges._cheat_records(text)
        except _CHEAT_TRACKER_ERRORS:
            pass
    return b"", {}


def saved_tracker_scores(save, stats, snapshot=None):
    """Keep embedded counts separate from the current values they reference."""
    import challenge_scores

    if sum(entry[0] == featurelib.STATS for entry in save.ents) != 1:
        return {}
    expected={
        "4664be1b":(0x3cc7fbb1,0xdbe4bf79,0xa305bf01),
        "e29bc6d2":(0x846c4e99,0,0x5b5eeffe),
        "9a79a2b4":(featurelib.h("raceswon"),featurelib.h("hamletboonespeedwaygroup"),featurelib.h(activities2.ST)),
        "69ea7515":(featurelib.h("shootingrangebronzemedals"),0,featurelib.h(activities2.ST)),
        "ab40ebc9":(featurelib.h("shootingrangesilvermedals"),0,featurelib.h(activities2.ST)),
        "45114a22":(featurelib.h("shootingrangegoldmedals"),0,featurelib.h(activities2.ST)),
    }
    expected.update({key: (featurelib.h(base), featurelib.h(qualifier), featurelib.h(featurelib.STORY))
                     for key, (base, qualifier, _, _) in _TYPED_CHEAT_SCORES.items()})
    text, records = _cheat_tracker_snapshot(save) if snapshot is None else snapshot
    duplicates=duplicate_stat_keys(stats)
    result={}
    for key,source in expected.items():
        record=records.get(int(key,16))
        if not record or source in duplicates:
            continue
        try:
            scores = challenges._scores(text, *record["param"])
            typed = _TYPED_CHEAT_SCORES.get(key)
            if typed:
                params = list(challenge_scores._params(text, record))
                if len(params) != 1 or params[0][1:] != (challenge_scores.INTEGER_SCORE, ""):
                    continue
        except _CHEAT_TRACKER_ERRORS:
            continue
        if len(scores)!=1 or scores[0][2]!=source:
            continue
        start,end,_=scores[0]
        token=text[start:end]
        value=stats.value(*source)
        if token.isdigit() and type(value) is int and value>=0:
            field = dict(score=token.decode("ascii"), counter=str(value))
            if typed:
                _, _, kind, unit = typed
                maximum = featurelib.savedit.TYPE_RANGE[kind][1]
                if stats.row(*source)["type"] != kind or value > maximum or len(token) > 19 or int(token) > maximum:
                    continue
                if unit:
                    field["unit"] = unit
            result[key] = field
    return result


def cheat_extra_fields(save):
    """Decorate Super Jump without changing either extra unlock control."""
    import cheat_extras

    fields = cheat_extras.controls(save)
    jump = next((field for field in fields if field["cheatExtra"] == "super-jump"), None)
    if jump is None:
        return fields
    _, _, _, buttons = challenges.BY_UNLOCK[_SUPER_JUMP_UNLOCK]
    effect, condition = challenges.CHEAT_TEXT[_SUPER_JUMP_TRACKER]
    snapshot = _cheat_tracker_snapshot(save)
    tracker = snapshot[1].get(_SUPER_JUMP_TRACKER, {})
    jump.update(combo=list(buttons), effect=effect, condition=condition, trackerDone=tracker.get("done"))
    if sum(entry[0] == featurelib.STATS for entry in save.ents) == 1:
        try:
            stats = featurelib.Stats(save.text(featurelib.STATS))
            identity = (featurelib.h("drawbridgejump"), 0, featurelib.h(featurelib.STORY))
            count = stats.row(*identity)
            if (count and identity not in duplicate_stat_keys(stats) and count["type"] == "int32"
                    and type(count["value"]) is int and 0 <= count["value"] <= featurelib.savedit.TYPE_RANGE["int32"][1]):
                jump["drawbridgeCounter"] = str(count["value"])
            if (score := saved_tracker_scores(save, stats, snapshot).get(featurelib.hexid(_SUPER_JUMP_TRACKER))):
                jump["savedTracker"] = score
        except _CHEAT_TRACKER_ERRORS:
            pass
    return fields


def cheat_context(save):
    """Report independent observations. Neither marker nor chapter proves play history."""
    import socialposts
    chapter = None
    if sum(e[0] == socialposts.SEC_TAGS for e in save.ents) == 1:
        try:
            tags = socialposts.chapter(save)
            chapter = tags[0] if tags else None
        except (featurelib.FeatureError, ValueError, TypeError, KeyError):
            pass
    ids = [key for key, entry in challenges.BY_UNLOCK.items() if entry[0] != "Super Jump"]
    result = dict(chapter=chapter, access=None, enabled=None, total=len(ids))
    try:
        states, _ = challenges._unlock_lists(save)
    except featurelib.FeatureError:
        return result
    result.update(access=bool(states[challenges.MARKER][2] & challenges.UNLOCKED),
                  enabled=sum(bool(states[key][2] & challenges.UNLOCKED) for key in ids))
    return result


def cheat_differences(save):
    """Only compare the saved flags and trackers. Do not infer the cause."""
    if sum(e[0]==challenges.SEC for e in save.ents)!=1:
        return None
    try:
        states,_=challenges._unlock_lists(save)
        records=challenges._cheat_records(save.text(challenges.SEC))
    except featurelib.FeatureError:
        return None
    differences=[]
    for name,key,tracker,_ in challenges.BY_UNLOCK.values():
        if name=="Super Jump":
            continue
        enabled=bool(states[key][2] & challenges.UNLOCKED)
        if enabled!=records[tracker]["done"]:
            effect=challenges.CHEAT_TEXT.get(tracker,(None,None))[0]
            differences.append(dict(name=name,enabled=enabled,tab=cheat_group(dict(name=name,effect=effect))))
    return differences


def cheat_rows(editor,data,tab):
    report=challenges.read_cheats(data)
    unlocks,_=challenges._unlock_lists(editor._save) if report["cheats"] else ({},{})
    stats=StatFields(editor)
    scores=saved_tracker_scores(editor._save,stats.stats) if report["cheats"] and tab in ("screen-filter","player","combat") else {}
    import menu_counts, range_access
    repeated=duplicate_stat_keys(stats.stats)
    ammo={r["control"]["path"]:r for r in menu_counts.medal_totals(editor._save,"shooting-ranges").get("ammo",[])
          if r.get("control")} if tab=="combat" else {}
    partner={
        ("853f816f","4664be1b"):("Stores robbed with partner","robbed","shop","withpartner"),
        ("b5fe376f","b0f97f25"):("Gang operations with partner","successfulhits","allgangs","withpartner"),
        ("6cd2a519","6683ea3b"):("Activities with partner","numpartneractivities",0,"story000"),
    }
    result=[]
    for c in report["cheats"]:
        if c["name"]=="Super Jump" or cheat_group(c)!=tab:
            continue
        control=pf.toggle("Unlocked","cheat",c,c["unlocked"])
        section,pos,_=unlocks[int(c["id"],16)]
        physical=editor._save.ents[section][0]
        root=f"/{featurelib.CODE}/{featurelib.key(physical)}"
        control.update(unlockSection=featurelib.hexid(physical),
                       sourcePath=f"{root}/{challenges.K_UNLOCK_STATES}/$data/{pos}",
                       sourceIdPath=f"{root}/{challenges.K_UNLOCK_IDS}/$data/{pos}")
        record=attach(row(c["name"],c["condition"],c["unlocked"],**{"Tracker complete":c["trackerDone"]}),control)
        record.update(combo=c["buttons"],effect=c["effect"],cheatTab=tab)
        if c["tracker"] in scores:
            record["savedTracker"]=scores[c["tracker"]]
        if (c["id"],c["tracker"])==("d0a22d4c","9a79a2b4"):
            record["venueWins"]=[]
            for venue in ("gellhornracewaygroup","thrillbillymudclubgroup","hamletboonespeedwaygroup"):
                value=None
                if range_access.unique(stats.stats,repeated,"raceswon",venue,activities2.ST,"u32"):
                    value=str(stats.stats.value("raceswon",venue,activities2.ST))
                record["venueWins"].append(dict(name=menu_counts.RACING[venue][0],value=value))
        reward=ammo.get("/cheat/"+c["id"])
        if reward:
            record["qualifyingMedals"]=dict(medal=reward["medal"],count=reward["count"])
        if (c["id"],c["tracker"])==("a43f93f2","c77c2c46"):
            record["spaceScans"]=[]
            for key,scan in zip(scan_records.KEYS,scan_records.rows(editor._save),strict=True):
                if key in scan_records.SPACE_SCANS:
                    value=scan["values"]
                    record["spaceScans"].append(dict(name=scan["label"],
                        scanned=bool(value[0]["value"]) if value else None))
        args=partner.get((c["id"],c["tracker"]))
        if args:
            counter=stats.get(*args)
            if counter and counter["type"]=="integer":
                record["partnerCounter"]=counter
        result.append(record)
    return result


def cheat_group(entry):
    name = entry["name"]
    if (entry["effect"] or "").startswith("Spawns "):
        return "spawn-vehicle"
    if name in {"Move Time Forward", "Pause Time of Day", "Cycle Weather"}:
        return "environment"
    if name in {"$250,000", "Drunk", "Raise Heat Level", "Raise Wanted Level", "Super Jump",
                "Unlimited Focus", "No Fall Damage", "Parachute", "Body Armor", "Repair Vehicle",
                "Unlimited Nitrous"}:
        return "player"
    if name in {"Max Ammo", "Infinite Ammo", "No Reload", "All Explosive Weapons", "Incendiary Ammo",
                "Exploding Bottles", "Explosive Shotgun", "Hauners H-AT", "Attack Force",
                "Exploding Balls", "Vehicle Force"}:
        return "combat"
    return "screen-filter"


EQUIPMENT = (
    ("binoculars", "Binoculars"), ("flashlight", "Flashlight"), ("dufflebag", "Duffel Bag"),
    ("headphones", "Headphones"), ("prybar", "Pry Bar"), ("masks", "Masks"),
    ("metaldetector", "Metal Detector"), ("slimjim", "Slim Jim"), ("snapgun", "Snap Gun"),
    ("cutofftool", "Cut-Off Tool"), ("keycloner", "Key Cloner"), ("dyepackjammer", "Dye Pack Jammer"),
)


# These two saved usage qualifiers have no matching acquired menu row.
EQUIPMENT_USAGE_SUMMARY = (("armor", "Body armor"), ("uniqueequipment", "Unique equipment"))
EQUIPMENT_TIME = frozenset(("binoculars", "flashlight", "headphones"))
EQUIPMENT_ACQUIRED_COUNT = "Unique equipment acquired"


def equipment_acquired_control(fields, duplicates, qualifier, label):
    field = game_stat(fields, featurelib.STORY, duplicates, "Acquired", "acquired", "bool", qualifier)
    if type(field["value"]) is bool:
        return dict(field, equipmentAcquired=True, recordName=label,
                    hint="Saved acquisition flag. The stored count is separate.")
    return None


def equipment_usage_control(fields, duplicates, qualifier, label):
    field = game_stat(fields, featurelib.STORY, duplicates, "Times used", "numtimesused", "u32", qualifier)
    value = field["value"]
    if type(value) is int and 0 <= value <= featurelib.M32:
        return dict(field, equipmentUsage=True, recordName=label)
    return None



def equipment_time_control(fields, duplicates, qualifier, label):
    if qualifier not in EQUIPMENT_TIME:
        return None
    field = game_stat(fields, featurelib.STORY, duplicates, "Time used", "timeused", "int64", qualifier)
    value = field["value"]
    if type(value) is int and 0 <= value < 2**63:
        return dict(field, value=str(value), unit="raw", equipmentUsage=True, equipmentTime=True, recordName=label,
                    hint="Raw saved time. Units are unverified.")
    return None


def equipment_acquired_count(fields, duplicates):
    field = game_stat(fields, featurelib.STORY, duplicates, "Stored count", "uniqueequipmentacquired", "u8")
    value = field["value"]
    if type(value) is int and 0 <= value <= 255:
        return dict(field, unit="count", equipmentUsage=True, equipmentStoredCount=True, recordName=EQUIPMENT_ACQUIRED_COUNT,
                    hint="Changing this counter leaves individual acquisition flags unchanged.")
    return None

def equipment_rows(editor):
    import equipment_inventory
    import travel_history

    unique = sum(entry[0] == featurelib.STATS for entry in editor._save.ents) == 1
    fields = StatFields(editor) if unique else None
    duplicates = duplicate_stat_keys(fields.stats) if fields else set()
    inventory = equipment_inventory.inventory_counts(editor._save)
    records = []
    for qualifier, label in EQUIPMENT:
        acquired = equipment_acquired_control(fields, duplicates, qualifier, label) if fields else None
        usage = equipment_usage_control(fields, duplicates, qualifier, label) if fields else None
        duration = equipment_time_control(fields, duplicates, qualifier, label) if fields else None
        if acquired:
            record = row(label, "Acquired", acquired["value"])
        else:
            record = row(label, "Acquired", None)
            acquired = dict(label="Acquired", value="Unknown", type="string", readOnly=True,
                            hint="No unique saved acquisition flag could be verified.")
        record["equipmentKey"] = qualifier
        attach(record, acquired, usage, duration)
        if qualifier in inventory:
            record["equipmentInventory"] = inventory[qualifier]
        if qualifier == "metaldetector":
            record["equipmentWorldFound"] = equipment_inventory.metal_detector_discovery(editor._save)
        if qualifier == "slimjim" and fields:
            theft = travel_history._cell(fields, duplicates, "stolenvehiclesbymethod", featurelib.h(qualifier),
                                         featurelib.h(featurelib.STORY))
            if theft:
                record["values"].append(dict(theft, label="Vehicles stolen with Slim Jim",
                                             equipmentRelated=True))
        records.append(record)
    return records


def equipment_usage_rows(editor):
    import equipment_inventory
    import pocket_supplies
    import tackle_fields
    import key_cloner_access
    import tool_access

    rows = []
    if sum(entry[0] == featurelib.STATS for entry in editor._save.ents) == 1:
        fields = StatFields(editor)
        duplicates = duplicate_stat_keys(fields.stats)
        for qualifier, label in EQUIPMENT_USAGE_SUMMARY:
            control = equipment_usage_control(fields, duplicates, qualifier, label)
            if control is not None:
                rows.append(dict(label=label, description="Other equipment usage", sectionName="Equipment", values=[control]))
        count = equipment_acquired_count(fields, duplicates)
        if count:
            rows.append(dict(label=EQUIPMENT_ACQUIRED_COUNT, description="Independent saved counter",
                             sectionName="Equipment", values=[count]))
    if not rows:
        rows.append(dict(label="Saved inventory outside the checklist", sectionName="Equipment", values=[]))
    rows[0]["extraInventory"] = equipment_inventory.extra_inventory(editor._save)
    rows[0]["extraToolGrants"] = tackle_fields.snapshot(editor._save)
    rows[0]["optionalToolInventory"] = equipment_inventory.optional_inventory(editor._save)
    rows[0]["keyClonerAccess"] = key_cloner_access.snapshot(editor._save)
    rows[0]["toolAccess"] = tool_access.snapshot(editor._save)
    rows[0]["physicalToolInventory"] = tackle_fields.physical_counts(editor._save)
    rows[0]["pocketSupplies"] = pocket_supplies.snapshot(editor._save)
    return rows


STORY_RESULT_FIELDS = {
    featurelib.h("highestmedal"): ("Medal code", "medal", "u8"),
    featurelib.h("challengecompletedbits"): ("Challenge bits", "bits", "u8"),
    featurelib.h("bestcompletiontime"): ("Best time", "time", "int64"),
}


def _story_owner(owner, completed, repeated, fields, duplicates):
    if owner in repeated:
        return False
    if owner in completed:
        kind = completed[owner]
        if owner in STORY_CHAPTER:
            return owner not in sidemissions.SMD.TASKS and type(kind) is int and kind in (1, 3)
        return type(kind) is int and kind in tasks.TYPES
    if owner in sidemissions.SMD.TASKS or owner in STORY_STATS_OWNERS:
        return True
    # Before completion, identify a result-only task by its full unqualified
    # record signature. An isolated medal (for example, at a range) cannot qualify.
    for base, (_, _, kind) in STORY_RESULT_FIELDS.items():
        saved = fields.stats.row(base, 0, owner)
        if ((base, 0, owner) in duplicates or saved is None or saved["type"] != kind
                or type(saved["value"]) is not int):
            return False
    return True


def _story_result_field(fields, duplicates, base, owner):
    label, result, kind = STORY_RESULT_FIELDS[base]
    item = game_stat(fields, owner, duplicates, label, base, kind)
    value = item["value"]
    if result == "time" and type(value) is int and 0 <= value <= 9223372036854775807:
        return dict(item, storyResult=result, unit="ms", trialTime=True, value=str(value))
    if result != "time" and type(value) is int and 0 <= value <= 255:
        return dict(item, storyResult=result)
    return None


def story_result_control(save, fields, duplicates, path, result_owners=None):
    parts = path.split("/")
    if len(parts) not in (6, 7) or not parts[-1].isdigit():
        return None
    group = fields.stats.groups.get(parts[3])
    index = int(parts[-1])
    if group is None or index >= len(group["value"]):
        return None
    base = fields.stats.tables["base"][group["base"][index]]
    qualifier = fields.stats.tables["qual"][group["qual"][index]]
    if base not in STORY_RESULT_FIELDS or qualifier != 0 or group["type"] != STORY_RESULT_FIELDS[base][2]:
        return None
    if result_owners is None:
        if sum(entry[0] == tasks.SEC_COMPLETION for entry in save.ents) != 1:
            return None
        try:
            records = tasks.records(save)
        except (featurelib.money.SaveError, ValueError, TypeError, IndexError, KeyError):
            return None
        result_owners = dict(records), {key for key, count in Counter(key for key, _ in records).items() if count > 1}
    completed, repeated = result_owners
    owner = fields.stats.tables["owner"][group["owner"][index]]
    if not _story_owner(owner, completed, repeated, fields, duplicates):
        return None
    item = _story_result_field(fields, duplicates, base, owner)
    return item if item and item["path"] == path else None


def stage_story_results(editor, edits, error):
    """Use the verified replay fields and keep the save rebuild atomic for a whole chapter."""
    if not edits:
        return
    from editor import pointer_tokens

    save = featurelib.Save(editor.working_path.read_bytes())
    if not all(sum(entry[0] == section for entry in save.ents) == 1
               for section in (featurelib.STATS, tasks.SEC_COMPLETION)):
        raise error("not_editable", "The saved story result sections could not be verified.")
    records = tasks.records(save)
    owners = dict(records), {key for key, count in Counter(key for key, _ in records).items() if count > 1}
    fields = StatFields(editor)
    stats = fields.stats
    text = stats.txt
    duplicates = duplicate_stat_keys(stats)
    seen, changes = set(), {}
    before, after = {}, {}
    spans = {}
    for edit in edits:
        if edit["section"] != "0635cbd9" or edit["path"] in seen:
            raise error("bad_value", "Choose one edit for each saved story result.")
        path = edit["path"]
        seen.add(path)
        control = story_result_control(save, fields, duplicates, path, owners)
        if not control or control["expected"] != edit["expected"]:
            raise error("stale_field", "Reload the story result before editing.")
        raw = edit["value"]
        if type(raw) not in (int, str) or not re.fullmatch(r"[0-9]{1,19}", str(raw)):
            raise error("bad_value", "Enter a nonnegative whole number.")
        value = int(raw)
        prior = int(control["value"])
        if value > (9223372036854775807 if control["gameType"] == "int64" else 255):
            raise error("out_of_range", "The story result exceeds its saved field range.")
        if value == prior:
            continue
        base, qualifier, owner = control["expected"][:3]
        start, end = editor._locate(text,pointer_tokens(path))
        if (start, end) in spans or text[start:end] != str(prior).encode("ascii"):
            raise error("stale_field", "The saved story result address changed.")
        spans[start, end] = str(value).encode("ascii")
        changes[base, qualifier, owner] = value
        before[path], after[path] = prior, value
    if not changes:
        return
    # Story bytes are unsigned, including masks with bit 7 set. Preserve each exact numeric token.
    for (start, end), value in sorted(spans.items(), reverse=True):
        text = featurelib.splice(text, start, end, value)
    save.set_text(featurelib.STATS, text)
    built = save.build()
    verified = featurelib.Save(built)
    stored = featurelib.Stats(verified.text(featurelib.STATS))
    if (verified.secs != save.secs or len(spans) != len(changes)
            or any(stored.value(*identity) != value for identity, value in changes.items())):
        raise error("write_failed", "The saved results could not be verified.")
    editor._commit(built, "0635cbd9", "/story-recap/results", "Story replay results", before, after)


def story_rows(editor, data, tab):
    import progression_catalog

    fields = StatFields(editor)
    stats_duplicates = duplicate_stat_keys(fields.stats)
    records = tasks.records(editor._save)
    completed = dict(records)
    repeated = {key for key, count in Counter(key for key, _ in records).items() if count > 1}
    unique_sections = all(sum(entry[0] == section for entry in editor._save.ents) == 1
                          for section in (featurelib.STATS, tasks.SEC_COMPLETION))
    descriptions = progression_catalog.catalog().get("replayDescriptions", {})

    def replay_descriptions(record, members):
        entries = {}
        for key in dict.fromkeys(members):
            text = descriptions.get(f"{key:08x}")
            if not text:
                continue
            status = ("Unverified completion record" if not unique_sections or key in repeated else
                      "Completion record present" if key in completed else "No completion record")
            pair = (text,status)
            if pair in entries:
                entries[pair]["recordCount"] = entries[pair].get("recordCount",1)+1
            else:
                entries[pair] = dict(description=text,status=status)
        if entries:
            record["replayDescriptions"] = list(entries.values())
            record["searchAliases"] = " ".join(dict.fromkeys(text for text,_ in entries))

    def mission(record, owners, members=None):
        # One localized title can cover several owners. A missing stat is not a zero.
        members = list(owners if members is None else members)
        record["sourceKinds"] = sorted({progression_catalog.story_source_kind(key) or "Unmapped" for key in members})
        record["storyRecords"] = []
        for n, owner in enumerate(owners, 1):
            suffix = f" {n}" if len(owners) > 1 else ""
            clock = medal = bits = None
            if unique_sections and _story_owner(owner, completed, repeated, fields, stats_duplicates):
                medal, bits, clock = (_story_result_field(fields, stats_duplicates, base, owner) for base in STORY_RESULT_FIELDS)
                if clock:
                    clock["label"] += suffix
                for item in (medal, bits, clock):
                    if item:
                        item.update(storyTitle=record["label"], recordName=f"{record['label']} · Record {n}")
            record["storyRecords"].append(dict(
                recorded=owner in completed,
                kind=tasks.TYPES.get(completed.get(owner), "Unknown") if owner in completed else None,
                sourceKind=progression_catalog.story_source_kind(owner),
                timeLabel=clock["label"] if clock else None,
                timePath=clock["path"] if clock else None,
                medalPath=medal["path"] if medal else None,
                medalCode=str(medal["value"]) if medal else None,
                bitsPath=bits["path"] if bits else None))
            attach(record, clock, medal, bits)
        replay_descriptions(record, members)
        return record

    titles = tasks._titles()
    side = sidemissions.read(data)["tasks"]
    side_by_id = {int(task["id"], 16): task for task in side}
    side_ids = set(side_by_id)
    story_placement = set(STORY_CHAPTER) | STORY_COMPLETION_IDS | STORY_STATS_OWNERS
    result_only = set()
    if unique_sections:
        medal_base = featurelib.h("highestmedal")
        result_only = {owner for base, qualifier, owner in fields.stats.where
                       if base == medal_base and qualifier == 0 and owner not in completed
                       and owner not in side_ids and owner not in sidemissions.SMD.TASKS
                       and _story_owner(owner, completed, repeated, fields, stats_duplicates)}
    result = []
    if tab == "unassigned":
        for n, (key, kind) in enumerate(completed.items(), 1):
            if key in side_ids or key in story_placement and kind in (1, 3) and key not in repeated:
                continue
            result.append(mission(row(clean(titles.get(key), f"Unnamed completion {n}"),
                              tasks.TYPES.get(kind, "Unknown").title() + " · chapter unknown", True), [key]))
        for n, owner in enumerate(sorted(result_only - story_placement), 1):
            result.append(mission(row(clean(titles.get(owner), f"Unnamed task {n}"),
                                      "Saved results · chapter unknown", "No completion record"), [owner]))
        return result
    story = set()
    chapter_order = {int(key, 16): index for index, key in enumerate(STORY_ORDER.get(tab, []))}

    def placement(item):
        aliases = {key for part, _ in STORY_PARTS[item["id"]] for key in part}
        known_side = aliases & side_ids
        if known_side and not aliases & STORY_CHAPTER.keys():
            return f"chapter-{side_by_id[min(known_side)]['chapter']}"
        return item["tab"]

    def rank(item):
        return min((chapter_order[key] for aliases, _ in STORY_PARTS[item["id"]]
                    for key in aliases if key in chapter_order), default=len(chapter_order))

    for item in sorted((item for item in STORY_CATALOGUE if placement(item) == tab), key=rank):
        parts = STORY_PARTS[item["id"]]
        aliases = {key for branch, _ in parts for key in branch}
        title = item["title"]
        details = []
        owners = []
        for branch, owner in parts:
            found = [key for key in branch if key not in repeated and completed.get(key) in (1, 3)]
            medal = (_story_result_field(fields, stats_duplicates, featurelib.h("highestmedal"), owner)
                     if unique_sections and _story_owner(owner, completed, repeated, fields, stats_duplicates)
                     else None)
            ambiguous = any(key in repeated or key in completed and completed[key] not in (1, 3) for key in branch)
            evidence = ("Completion record" if found else "Unverified records" if ambiguous
                        else "Positive saved result" if medal and medal["value"] > 0
                        else "Saved medal is zero" if medal else "No saved evidence")
            details.append(dict(evidence=evidence, records=[f"{key:08x}" for key in found],
                                sourceKinds=sorted({progression_catalog.story_source_kind(key) or "Unmapped" for key in branch})))
            # Branch records stay in storyParts even when only their shared replay owner has results.
            for key in dict.fromkeys((owner, *branch)):
                if (key not in owners and unique_sections
                        and _story_owner(key, completed, repeated, fields, stats_duplicates)
                        and any(_story_result_field(fields, stats_duplicates, base, key)
                                for base in STORY_RESULT_FIELDS)):
                    owners.append(key)
        record_count = sum(len(part["records"]) for part in details)
        done = sum(part["evidence"] in ("Completion record", "Positive saved result") for part in details)
        optional = next((side_by_id[key] for key in sorted(aliases & side_ids)), None)
        if not (record_count or done or owners or optional):
            continue
        ambiguous = any(part["evidence"] == "Unverified records" for part in details)
        if done == len(details):
            actual = True
        elif done:
            actual = "Partially recorded"
        elif ambiguous or not unique_sections:
            actual = None
        elif optional:
            actual = optional["state"].replace("_", " ")
        else:
            actual = "No completion record"
        label = f"Story and optional · {optional['kind']}" if optional else (
            "Story mission" if record_count or done else "Saved results")
        record = row(title, label, actual, **({"Completion records": record_count} if record_count else {}))
        record["relatedEntries"] = progression_catalog.story_counts().get(title, 0)
        record.update(storyParts=details, storyEvidence=(
            "Record-backed" if done == len(details) and all(part["records"] for part in details) else
            "Stats-backed" if done == len(details) else "Partial evidence" if done else
            "Unverified evidence" if ambiguous else "Results only" if owners else "No completion record"))
        mission(record, owners, (key for branch, _ in parts for key in branch))
        for detail, (branch, owner) in zip(details, parts):
            if not detail["records"]:
                continue
            # A completion record can have replay results under a different owner.
            candidates = (owner, *(key for key in branch if f"{key:08x}" in detail["records"]))
            detail["replay"] = next((owners.index(key) for key in candidates if key in owners), None)
        result.append(record)
        story.add(title)
    if tab == "prologue":
        return result
    chapter = int(tab.split("-")[-1])
    for block in storyblock.read(data)["missions"]:
        if block["chapter"] == chapter and block["title"] not in story:
            if any(task["title"] == block["title"] for task in side):
                continue
            result.append(row(block["title"], "Story mission", block["done"]))
    for n, task in enumerate(side, 1):
        if task["chapter"] != chapter:
            continue
        key = int(task["id"], 16)
        if key in STORY_COMPLETION_IDS:
            continue
        title = clean(task["title"] or titles.get(key), f"Unnamed {task['kind']} {n}")
        role = "Story and optional" if completed.get(key) == 3 else "Optional"
        result.append(mission(row(title, f"{role} · {task['kind']}", task["state"].replace("_", " ")), [key]))
    return result


CONTACT_FENCES = {
    "Brian Heder": "brian", "Donnie Carter": "donnie", "Dunk Porter": "dunk", "Moses Watkins": "moses",
    "Pete Wozniak": "pilotpete", "Randy Kozlov": "randy", "Tyrone Russo": "tyrone", "Yasmani Cabrera": "yasmani",
}
CONTACT_HISTORY = (
    ("Fence missions completed", "numcompleted", "fencemissions"),
    ("Vehicle count (stored)", "fenced", "vehicle"),
    ("Narcotics proceeds", "lifetimemoneyearned", "solddrugs"),
    ("Jewelry proceeds", "lifetimemoneyearned", "soldjewelry"),
    ("Marked bill proceeds", "lifetimemoneyearned", "soldcash"),
    ("Vehicle proceeds", "lifetimemoneyearned", "soldvehicles"),
    ("Total fencing proceeds", "lifetimemoneyearned", "soldfence"),
)
CONTACT_STORAGE = {
    activities2.B_DECKS: "u32", "uniquehuntinganimalssold": "u32", "huntinganimalssold": "u32",
    "huntingcashcollected": "int64", "numcompleted": "int32", "lifetimemoneyearned": "int64", "fenced": "u32",
}


CONTACT_TOTAL_SPECS = (
    ("Vehicles fenced", "vehicle", (("Total", "story000"), ("Raul", "raul"))),
    ("Unidentified fenced items", "kentonchartercoins", (("Total", "story000"),)),
)


def _contact_total_rows(fields, duplicates):
    rows = []
    for label, qualifier, owners in CONTACT_TOTAL_SPECS:
        values = []
        for name, owner in owners:
            field = game_stat(fields, owner, duplicates, name, "fenced", "u32", qualifier)
            if type(field["value"]) is int and 0 <= field["value"] <= featurelib.M32:
                values.append(dict(field, recordName=label, contactTotal=True, sourcePath=field["path"],
                                   minimum=0, maximum=featurelib.M32))
                if owner == "raul":
                    values[-1]["contactBulkKind"] = "vehicles"
        if values:
            rows.append(dict(label=label, description="", sectionName="Contact totals", values=values))
    history = [_contact_counter(fields,duplicates,label,base,qualifier,"raul",history=True)
               for label,base,qualifier in CONTACT_HISTORY if base!="fenced"]
    history = [dict(field,recordName="Raul · Fencing history") for field in history if field.get("path")]
    if history:
        rows.append(dict(label="Raul · Fencing history",description="Saved history",sectionName="Contact totals",
                         values=history,contactHistoryPanel=True))
    return rows


def contact_totals(editor):
    """Stored fencing counters outside the ten contact cards."""
    if sum(entry[0] == featurelib.STATS for entry in editor._save.ents) != 1:
        return []
    fields = StatFields(editor)
    return _contact_total_rows(fields, duplicate_stat_keys(fields.stats))


def _contact_fact(label, value="Unverified"):
    return dict(label=label, type="string", readOnly=True, value=value)


def _contact_counter(fields, duplicates, label, base, qualifier, owner="story000", *, unit=None, history=False):
    if not fields:
        return _contact_fact(label, "Unavailable")
    storage = CONTACT_STORAGE[base]
    field = game_stat(fields, owner, duplicates, label, base, storage, qualifier)
    value = field["value"]
    if base in ("lifetimemoneyearned","huntingcashcollected"):
        unit = "money"
    low, high = featurelib.savedit.TYPE_RANGE[storage]
    if type(value) is not int or not low <= value <= high:
        return _contact_fact(label, "Unavailable")
    field.update(value=str(value) if storage == "int64" else value, unit=unit, contactStat=True,
                 sourcePath=field["path"])
    if history:
        field.update(contactHistory=True, hint="Saved history. Changing it does not record a sale or change available offers.")
    if (base,qualifier)==("numcompleted","fencemissions"):
        field["contactBulkKind"] = "missions"
        if owner in ("moses", "randy", "tyrone"):
            import mission_totals
            field.update(mode=mission_totals.MODE, missionTotal=True, missionGroup="Fence missions")
    elif (base,qualifier)==("fenced","vehicle"):
        field["contactBulkKind"] = "vehicles"
    return field


def _bret_species_sold(fields, duplicates):
    field = _contact_counter(fields, duplicates, "Species sold", "uniquehuntinganimalssold", "animal")
    if field.get("path"):
        field["recordName"] = "Bret Vogel"
    return field


def _contact_counters(fields, duplicates):
    def counter(*args, **kwargs):
        return _contact_counter(fields,duplicates,*args,**kwargs)

    def jobs(owner, label):
        return counter(label, "numcompleted", "fencemissions", owner)

    def sales(owner, label="Cash earned", qualifier="soldfence", *, history=False):
        return counter(label, "lifetimemoneyearned", qualifier, owner, history=history)

    def breakdown(owner):
        return [sales(owner, "Narcotics fenced", "solddrugs"), sales(owner, "Jewelry fenced", "soldjewelry"),
                sales(owner, "Marked bills fenced", "soldcash"), sales(owner)]

    def vehicles(owner):
        return [counter("Vehicles fenced", "fenced", "vehicle", owner), sales(owner)]

    cards = {
        "Bret Vogel": [counter("Target decks completed", activities2.B_DECKS, activities2.BRET, unit="/ 15"),
                       counter("Overall target decks completed", activities2.B_DECKS, 0, unit="/ 15"),
                       _bret_species_sold(fields, duplicates),
                       counter("Animals sold", "huntinganimalssold", activities2.BRET),
                       counter("Cash earned", "huntingcashcollected", activities2.BRET)],
        "Brian Heder": [jobs("brian", "Jobs completed"), sales("brian", "Cash from drop-offs")],
        "Donnie Carter": [jobs("donnie", "Lost drug signals tracked"), sales("donnie", "Cash from drop-offs")],
        "Dunk Porter": [jobs("dunk", "Tips completed"), *breakdown("dunk")],
        "Kenton Rees": [counter("Meteorites sold", "fenced", "meteorites"),
                       counter("Doubloons sold", "fenced", "doubloons", unit="/ 99"),
                       sales("story000", qualifier="soldkentontreasures"),
                       sales("charjason", "Jason · Treasure proceeds", "soldkentontreasures", history=True),
                       sales("charlucia", "Lucia · Treasure proceeds", "soldkentontreasures", history=True)],
        "Moses Watkins": vehicles("moses"),
        "Pete Wozniak": [jobs("pilotpete", "Drug drops completed")],
        "Randy Kozlov": vehicles("randy"),
        "Tyrone Russo": breakdown("tyrone"),
        "Yasmani Cabrera": [jobs("yasmani", "Robbery tips completed"), *breakdown("yasmani")],
    }
    for name, owner in CONTACT_FENCES.items():
        fields_on_card = cards[name]
        existing = {(item["expected"][0], item["expected"][1]) for item in fields_on_card if item.get("path")}
        for label, base, qualifier in CONTACT_HISTORY:
            if (featurelib.h(base), featurelib.h(qualifier)) in existing:
                continue
            extra = counter(label, base, qualifier, owner, history=True)
            if extra.get("path"):
                fields_on_card.append(extra)
    for name, values in cards.items():
        for item in values:
            if item.get("path"):
                item["recordName"] = name
    return cards


CONTACT_TASKS = (
    ("Randy Kozlov", "Export list completed", 0xFC713CE7),
    ("Tyrone Russo", "Kitty Litter operation shut down", 0x0AD0EAAB),
)


def _unique_contact_task_members(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate task field")
    return result


def _contact_task_states(save):
    sections = (tasks.SEC_COMPLETION, tasks.SEC_AMBIENT)
    if any(sum(entry[0] == section for entry in save.ents) != 1 for section in sections):
        return {}
    try:
        completion, ambient = [save.text(section) for section in sections]
        for text in (completion, ambient):
            json.loads(text, object_pairs_hook=_unique_contact_task_members)
        completed = tasks.script_payload(completion, tasks.SEC_COMPLETION)[tasks.K_RECORDS]
        objectives = tasks.script_payload(ambient, tasks.SEC_AMBIENT)[tasks.K_AO]
        if not isinstance(completed, list) or not isinstance(objectives, list):
            return {}
        records = tasks.records(save)
        states = [(tasks._hash(entry[tasks.K_AO_ID]), entry.get(tasks.K_AO_STATE)) for entry in objectives]
    except (featurelib.money.SaveError, ValueError, TypeError, KeyError, IndexError, AttributeError):
        return {}
    result = {}
    for _, _, ident in CONTACT_TASKS:
        saved = [state for key, state in states if key == ident]
        done = [kind for key, kind in records if key == ident]
        if len(saved) != 1 or type(saved[0]) is not int:
            continue
        if saved[0] == 3 and len(done) == 1 and type(done[0]) is int and done[0] == 2:
            result[ident] = "Complete"
        elif saved[0] == 2 and not done:
            result[ident] = "In progress"
    return result


def contact_rows(editor):
    """Progress cards in screen order. Each contact has its own set of stats."""
    unique = sum(entry[0] == featurelib.STATS for entry in editor._save.ents) == 1
    fields = StatFields(editor) if unique else None
    duplicates = duplicate_stat_keys(fields.stats) if fields else set()
    cards = _contact_counters(fields, duplicates)
    cleared = kenton_cleared(kenton_rows(editor))
    wrecks = _contact_fact("Shipwrecks cleared", f"{cleared if cleared is not None else 'Unverified'} / {len(KENTON)}")
    if cleared is not None:
        wrecks["tone"] = "good"
    species = fields.stats.row("huntingmostsoldanimalspecies", "animal") if fields else None
    species_key = (featurelib.h("huntingmostsoldanimalspecies"), featurelib.h("animal"), featurelib.h(featurelib.STORY))
    species_name = (gamelabels.QUALIFIER_LABELS.get(species["value"]) if species and species_key not in duplicates
                    and species["type"] == "u32" and type(species["value"]) is int else None)
    cards["Bret Vogel"].insert(4, dict(_contact_fact("Most sold species", species_name or "Unknown"),
                                      tone="good" if species_name else None))
    cards["Kenton Rees"].insert(0, wrecks)
    task_states = _contact_task_states(editor._save)
    for name, label, ident in CONTACT_TASKS:
        status = task_states.get(ident, "Unverified")
        cards[name].insert(0, dict(_contact_fact(label, status), tone="good" if status == "Complete" else None))
    from contact_progress import bret_control
    bret = bret_control(editor._save,fields,duplicates) if fields else None
    return [dict(label=name,sectionName="Contacts",values=values,
                 **({"bretAuto":bret} if name=="Bret Vogel" and bret else {}),
                 description=" / ".join(item["label"] for item in values)) for name, values in cards.items()]


def records(editor, domain, tab, choice):
    data = editor.working_path.read_bytes()
    if domain == "vehicles":
        return vehicle_rows(editor, tab, choice)
    if domain == "activities":
        rows = activity_rows(data, tab, editor)
        if tab == "shooting-ranges" and choice:
            return [r for r in rows if r["venue"] == choice]
        return rows
    if domain == "collections":
        return collection_rows(editor, data, tab)
    if domain == "equipment":
        return equipment_rows(editor)
    if domain == "contacts":
        return contact_rows(editor)
    if domain == "challenges":
        result = []
        report = challenges.read(data)
        import challenge_rewards
        import challenge_scores
        scores = challenge_scores.controls(editor._save, tab)
        try:
            rewards=[]
            for entry in challenge_rewards.milestones(data,report):
                if entry["group"] not in (tab,"overall"):
                    continue
                reward={k:v for k,v in entry.items() if k not in ("uid","state")}
                if entry["state"] in (0,2) and type(entry["unlocked"]) is bool:
                    reward["control"]=pf.toggle("Unlocked","cheat",{"id":entry["uid"]},entry["unlocked"])
                rewards.append(reward)
        except featurelib.FeatureError:
            rewards=[]
        credit = dict(rewards=rewards,records=report["done"], counter=report["checklist"]["value"],
                      target=report["checklist"]["of"], percent=report["percent"],
                      counters=challenge_counters.controls(editor._save, tab))
        for group in report["categories"]:
            if group["key"] != tab:
                continue
            for c in group["challenges"]:
                record = row(c["title"], c.get("description") or group["label"], c["done"])
                record["challengeCredit"] = credit
                record["challengeKey"] = c["id"]
                record["challengeNumber"] = c["n"]
                if not c["done"]:
                    attach(record, dict(pf.toggle("Complete", "challenge", c, False),challengeTab=tab))
                    if c["id"] in scores:
                        record["challengeScores"] = scores[c["id"]]
                else:
                    record["challengeLockReason"] = challenge_counters.LOCK_REASON
                result.append(record)
            import challenge_guide
            challenge_guide.enrich(result, group)
        return result
    if domain == "cheats":
        return cheat_rows(editor,data,tab)
    if domain == "story-recap":
        return story_rows(editor, data, tab)
    return []
