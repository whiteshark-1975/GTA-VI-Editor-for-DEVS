"""Named, saved compendium counters independent of recorded discoveries."""

import re
from collections import Counter

import category_views as cv
import compendium
import featurelib as fl
import vehicles_compendium as vehicles


MODE = "studied_stat"
BASE = "studied"
# Names from hashes-and-pairings.tsv, checked against the saved qualifiers.
CAR_PAGES = (
    ("coupe", "Coupes"), ("muscle", "Muscle"), ("offroad", "Off-road"),
    ("sports", "Sports"), ("super", "Supercars"), ("sedan", "Sedans"),
    ("suv", "SUVs"), ("pickups", "Pickups"), ("vans", "Vans"),
)
SERVICE_PAGES = (
    ("utility", "Utility"), ("emergency", "Emergency"), ("military", "Military"),
    ("truck", "Trucks"), ("industrial", "Industrial"), ("transport", "Transport"),
)
STANDOUT_PAGES = (
    ("ultraluxe", "Ultra-Luxe"), ("streetracer", "Street Racer"), ("stockcars", "Stock Car"),
    ("racebikes", "Race Bikes"), ("demolitionderby", "Demolition Derby"), ("mudder", "Mudder"),
    ("donks", "Donks"), ("lowriders", "Lowriders"), ("hotrods", "Hot Rods"),
    ("rippedandshredded", "Ripped & Shredded"), ("retro", "Retro"), ("allterrain", "All-Terrain"),
    ("driveshaftfamous", "DriveShaft Famous"), ("chopper", "Chopper"), ("topper", "Topper"),
    ("blingedup", "Blinged Up"), ("girlypop", "Girlypop"), ("patriot", "Patriot"),
    ("swampstyle", "Swamp Style"), ("leonidaman", "Leonida Man"), ("fineart", "Fine Art"),
    ("lawandorder", "Law & Order"), ("cloutchaser", "Clout Chaser"), ("pedalpower", "Pedal Power"),
    ("throwback", "Throwback"),
)

SPECS = {
    fl.h("vehicles"): ("vehicles", "cars", "Overall", "Vehicles studied"),
    fl.h("weapons"): ("weapons", "guns", "Overall", "Weapons studied"),
    fl.h("animalsbaseonly"): ("animals", "hunting", "Overall", "Base animals studied"),
    **{fl.h(f"progressmenuvehiclecar{key}page"): ("vehicles", "cars", "Car categories", label)
       for key, label in CAR_PAGES},
    **{fl.h(f"progressmenuvehicleservice{key}page"): ("vehicles", "service", "Service categories", label)
       for key, label in SERVICE_PAGES},
    **{fl.h(f"progressmenuvehicleunique{key}page"): ("vehicles", "standouts", "Standout categories", label)
       for key, label in STANDOUT_PAGES},
    **{fl.h(f"progressmenuvehicle{tab}page"): ("vehicles", tab, "Category", tab.title())
       for tab in ("bikes", "watercraft", "aircraft")},
}


def _control(fields, duplicates, qualifier):
    domain, tab, group, label = SPECS[qualifier]
    item = cv.game_stat(fields, fl.STORY, duplicates, label, BASE, "int32", qualifier)
    if type(item["value"]) is not int or not 0 <= item["value"] <= fl.savedit.TYPE_RANGE["int32"][1]:
        return None
    choice = ""
    if tab in ("cars", "service", "standouts") and group != "Overall":
        choice = label.lower().replace(" & ", "-and-").replace(" ", "-")
    return dict(item, mode=MODE, recordName=label, sourcePath=item["path"],
                studiedDomain=domain, studiedTab=tab, studiedGroup=group, studiedChoice=choice)


def _fields(editor, qualifiers):
    if not qualifiers or sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = cv.StatFields(editor)
    duplicates = cv.duplicate_stat_keys(fields.stats)
    return [item for key in qualifiers if (item := _control(fields, duplicates, key)) is not None]


def rows(editor, domain, tab, choice=""):
    if tab == "standouts" and choice in cv.EXTRA_KIT_CHOICES:
        return []
    return _fields(editor, [key for key, (area, page, _, _) in SPECS.items() if (area, page) == (domain, tab)])


def all_fields(editor):
    return _fields(editor, SPECS)


def control(editor, path):
    return next((item for item in all_fields(editor) if item["path"] == path), None)


def check_batch(editor, changes, error):
    if len(changes) < 2:
        return
    discoveries = [edit for edit in changes if edit["mode"] in ("vehicle_discovery", "animal_discovery")]
    if not discoveries and not any(edit["mode"] == MODE for edit in changes):
        return
    direct = Counter()
    for edit in changes:
        if edit["mode"] not in (MODE, None):
            continue
        prefix, _, index = edit["path"].rpartition("/")
        if not index.isdecimal():
            continue
        try:
            if int(edit["section"], 16) & fl.M32 == fl.STATS:
                direct[f"{prefix}/{int(index)}"] += 1
        except ValueError:
            continue
    if not direct:
        return

    fields = cv.StatFields(editor)
    linked = set()
    vehicle_changes = [edit for edit in discoveries if edit["mode"] == "vehicle_discovery"]
    if vehicle_changes:
        models = cv.base_catalog()[0]
        linked.update((fl.h(vehicles.C_VEHICLES), fl.h(vehicles.C_BASE)))
        for edit in vehicle_changes:
            match = re.fullmatch(r"/discover(?:-driven)?/([0-9a-f]{8})", edit["path"])
            model = models.get(int(match[1], 16), {}).get("model") if match else None
            if model in vehicles.PAGE_OF:
                linked.add(vehicles.PAGE_OF[model][1])
    animal_changes = [edit for edit in discoveries if edit["mode"] == "animal_discovery"]
    if animal_changes:
        import animal_discovery
        for edit in animal_changes:
            target = animal_discovery.target(edit["path"])
            if target:
                linked.add(fl.h(compendium.C_ANIMALS))
                if int(target[0], 16) not in compendium.ANIMAL_OTHER:
                    linked.add(fl.h(compendium.C_ANIMALS2))

    for qualifier in SPECS.keys() | linked:
        field = fields.get("", BASE, qualifier)
        if not field or field["path"] not in direct:
            continue
        if qualifier in linked:
            raise error("bad_request", "Apply the studied counter separately from the discovery that updates it.")
        if direct[field["path"]] > 1:
            raise error("bad_request", "This studied counter has multiple edits. Choose one value.")
