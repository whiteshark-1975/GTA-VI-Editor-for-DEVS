"""Garage inventory, separate from compendium discovery. Writes go through garage.apply."""
import hashlib
import re
from collections import Counter, defaultdict

import category_views
import garage_studio_engine as garage
import vehicle_parts
import garage_records
import garage_dubsta
import garage_audit
import garage_direct
import garage_trunks
import vehicle_ratings
import vehicle_performance
import garage_source_builds
from garage_part_names import PART_NAMES, catalog_label, PART_IDENTIFIERS
import vehicleshare
import wyman_cars
from item_photos import PHOTOS, slug

# Locality only, from property_* inventory names in generated/all-hashes.tsv.
AREAS = {"72254fb4": "Ocean Beach · Interior", "4b6dc92f": "Ambrosia",
         "ba1ca319": "Balsero", "242f09fb": "Salton", "3bb3ec12": "Big Pine",
         "54b80379": "Hamlet", "5f5294a6": "Key Lento", "5c9c70e7": "Hotel Y"}
SECTION = "d3f59a5e"
# Confirmed in-game by the Survivor Riata and KD's SFB 1000 in slots 1 and 2.
GARAGE_NAMES = {"bb1c2bf6": "NE 15th Street Garage"}
# Classification is independent of access. Ocean Beach still needs an individual warning.
NON_VANILLA_GARAGES = {"242f09fb", "3bb3ec12", "1d285cdb"}
KEY_LENTO_PROPERTY = "85e736e9"
ESTATE_SECTION = 0xe576e2f2


PROPERTY_AREAS = {
    "ocean_beach": "Ocean Beach", "oceanbeach": "Ocean Beach", "stockyard": "Stockyard",
    "starlet": "Starlet", "salton": "Salton", "capri": "Capri", "belville": "Belville",
    "ambrosia": "Ambrosia", "washington_beach": "Washington Beach", "balsero": "Balsero",
    "laperle": "Laperle", "bigpine": "Big Pine", "crosstown": "Crosstown",
    "watson_bay": "Watson Bay", "port_gellhorn": "Port Gellhorn", "hamlet": "Hamlet", "key_lento": "Key Lento",
}
PROPERTY_PLACES = {
    "property_jason_safehouse": "Jason's safehouse", "property_motel_portgellhorn": "Port Gellhorn",
    "property_apartment_bayside": "Bayside", "property_hotel_y": "Hotel Y",
    "property_bil_penthouse": "Billionaire penthouse",
}


def property_area(pid, names):
    """Return a readable locality only when the property name hashes to this ID."""
    name = names.get(pid, "")
    if not name or garage.J(name) != int(pid,16):
        return None
    match = re.fullmatch(r"property_(.+?)_garage(?:_.*)?",name)
    return PROPERTY_AREAS.get(match.group(1)) if match else PROPERTY_PLACES.get(name)


def key_lento_estate(save):
    if sum(entry[0] == ESTATE_SECTION for entry in save.ents) != 1:
        return "Unknown"
    try:
        places = garage.fl.payload(save.text(ESTATE_SECTION), ESTATE_SECTION)["$0xb75e2e50"]
        rows = [row for row in places if row["$key"] == "0x4fdf20e8"]
        flag = rows[0].get("$0x67d26872") if len(rows) == 1 else None
    except (garage.fl.FeatureError, garage.money.SaveError, ValueError, KeyError, TypeError):
        return "Unknown"
    return {0: "Off", 1: "On"}.get(flag, "Unknown") if type(flag) is int else "Unknown"


def property_warning(prop, reference):
    if not prop["inGame"]:
        return "Adds the saved garage record. The game may show no garage or parking access here."
    if prop["kind"] == "safehouse":
        return "Adds saved parking records. The story still controls safehouse access and appearance."
    if prop["kind"] == "edition":
        return "Adds the saved garage record. In-game access may require the matching edition."
    if reference or prop["kind"] == "unavailable":
        return "Adds the saved garage record. In-game access and parking are unverified."
    if not prop["sold"]:
        return "Adds the saved garage record outside its normal story or quest unlock."
    return None


def restorations():
    result = {}
    for model, (_, name) in category_views.WYMAN_REWARDS.items():
        mh = f"{garage.J(model):08x}"
        preset = f"{garage.J(model+'_excon_projectcars_preset1'):08x}"
        template = vehicleshare.decode(wyman_cars.CODES[mh])
        if (template["model"], template["preset"]) != (mh, preset):
            raise garage.fl.FeatureError("invalid_standout")
        result[(mh, preset)] = name
    return result


def readable(name, fallback):
    return fallback if not name or re.search(r"\b(?:0x)?[0-9a-f]{8}\b", name, re.I) else name


def standout_links():
    """Exact preset/model joins to verified compendium keys."""
    models,_,names=category_views.base_catalog()
    offers=garage.standout.offered()
    links=defaultdict(set)
    for preset in category_views.catalog('ref-unique-vehicles')['items']:
        ident=int(preset['hash'],16)
        name=names.get(ident) or category_views.STANDOUTS.get(preset['hash'],{}).get('name')
        if not name or ident in models or not category_views.verified_standout_key(preset,name):continue
        internal=(preset['internal'] or ('vehiclepreset_emerus_cmp_cartheftring_preset1' if ident==0x6ee4bce0 else '')).removeprefix('vehiclepreset_')
        key=garage.J(internal)
        for (model,saved),offer in offers:
            if key==saved==offer['saved_preset'] and internal.startswith(garage.MODELS[model]['name']+'_') and garage.J('vehiclepreset_'+internal)==ident:
                links[(model,saved)].add((ident,name))
    return {key:next(iter(values)) for key,values in links.items() if len(values)==1}


def standout_discoveries(save,identities):
    links=standout_links();matches=defaultdict(list)
    for car in identities.values():
        signature=(car['model'],car['preset'])
        if car['linked'] and car['unique'] and signature in links:
            matches[links[signature]].append(car)
    try:
        records=category_views.vehicle_memory_lists(save)[category_views.compendium.T_VEHICLES]
        listed=category_views.vehicles._listed(save.text(category_views.vehicles.SEC))
        states=defaultdict(list)
        for key,flag in records:states[key].append(flag)
    except (garage.fl.FeatureError,garage.money.SaveError,ValueError,TypeError,KeyError,IndexError):
        states=listed=None
    rows=[]
    for (ident,name),cars in sorted(matches.items(),key=lambda item:item[0][1].casefold()):
        flags=states.get(ident,[]) if states is not None else None
        row=dict(label=name,count=len(cars),parked=sum(c['parked'] for c in cars),state='Unknown')
        if flags is not None:
            if flags in ([1],[3]):row['state']='Discovered'
            elif not flags and ident not in listed:
                row['state']='Missing'
                row['control']=dict(section='dbf71c51',mode='standout_discovery',type='boolean',value=False,expected=False,
                    path=f'/discover-standout/{ident:08x}',label='Discovered',recordName=name)
        rows.append(row)
    return rows


def snapshot(data):
    info = garage.read(data)
    result = dict(label="Garage", sectionName="Garage", values=[], expected=hashlib.sha256(data).hexdigest(),
                  locations=[], cars=[], models={}, controls={})
    if info.get("problem"):
        result["problem"] = "The engine could not verify this garage inventory."
        return result
    save = garage.fl.Save(data)
    view = garage._view(save.text(garage.SEC_INV))
    children = {f"{guid & garage.M64:016x}": rows for guid, rows in view["kids"].items()}
    inventory = {f"{r['guid'] & garage.M64:016x}": r for r in view["vehicles"]}
    shared = {f"{r['guid'] & garage.M64:016x}" for r in view["vehicles"] if r["cols"][garage.V_OWNER] == 0}
    presets = {f"{r['guid'] & garage.M64:016x}": f"{r['cols'][garage.V_PRESET] & garage.M32:08x}"
               for r in view["vehicles"]}
    variants = {(s["model"], s["preset"]): s["name"] for s in info["standouts"] if not s["look"]}
    wyman = restorations()
    variants.update(wyman)
    identities, _ = garage_records.inspect(data)
    result["standoutDiscoveries"] = standout_discoveries(save,identities)
    dubsta_spots = garage_dubsta.available(save, view, identities)
    clashes = {m["guid"]: m["renumber"] for group in info["numberClashes"]["groups"]
               for m in group["members"] if m["guid"]}
    eligible = {x["model"] for x in info["catalogue"] if not x["editionMissing"]}
    result["wyman"] = [dict(name=name, value=model+":"+preset, available=model in eligible,
                            owned=any(v["model"] == model and presets.get(v["guid"]) == preset
                                      for v in info["vehicles"]))
                       for (model, preset), name in wyman.items()]
    result["planned"] = []
    catalog = category_views.base_catalog()[0]
    aliases = dict(category_views.VEHICLE_KEYS.values())

    def base(model, label):
        key = int(model or "0", 16)
        return catalog.get(aliases.get(key, key), {}).get("name") or readable(label, "Unknown vehicle")

    models = {m["model"]: base(m["model"], m["label"]) for m in info["catalogue"]
              if m["tag"] == "garage_seen" and not m["crashWarn"] and not m["editionMissing"]
              and not m["noRecord"] and m["name"] and m["trunk"] is not None}
    result["models"] = dict(sorted(models.items(), key=lambda pair: pair[1].casefold()))
    result["sourceBuilds"] = garage_source_builds.index(models,{r["model"]:r for r in info["catalogue"]},{m+":"+p for m,p in wyman})
    source_by_model=defaultdict(list)
    for row in result["sourceBuilds"]:
        if row["available"]:source_by_model[row["model"]].append(row)
    import shop_intro_fields
    import garage_shop_services
    import garage_listings
    result["shopIntros"]=shop_intro_fields.snapshot(data)
    result["shopServices"]=garage_shop_services.snapshot(garage.fl.Save(data))
    result["catalogueListings"]=garage_listings.snapshot(save,info["properties"])
    import property_rewards
    result["propertyRewards"]=property_rewards.snapshot(save,info["properties"])
    relevant = set(models) | {v["model"] for v in info["vehicles"]}
    result["modelRatings"] = {key: value for key, value in vehicle_ratings.catalog().items() if key in relevant}
    try:
        result["modelPerformance"] = vehicle_performance.catalog()
    except (OSError,ValueError,TypeError,KeyError):
        result["modelPerformance"] = {}

    try:
        result["modelHandling"] = vehicle_performance.handling_catalog()
    except (OSError,ValueError,TypeError,KeyError):
        result["modelHandling"] = {}

    def control(key, label, value="", options=None, **metadata):
        result["controls"][key] = dict(label=label, value=value, options=options, **metadata)
        return key

    spots = {s["id"]: s for s in info["spots"]}
    counts = Counter(v["spotId"] for v in info["vehicles"] if v["spotId"])
    conflicts = {sid for sid,n in counts.items() if n>1 or spots.get(sid,{}).get("free")}
    for v in info["vehicles"]:
        spot=spots.get(v["spotId"])
        if spot and v["where"]=="garage" and (v["property"],v["spot"])!=(spot["property"],spot["index"]):
            conflicts.add(v["spotId"])
    result["dubsta"] = dict(value=garage_dubsta.VALUE, name=garage_dubsta.NAME, available=False)
    standard = {p["id"] for p in info["properties"] if p["kind"] == "garage"}
    import progression_catalog
    property_names = progression_catalog.catalog()["unlockNames"]
    for index, p in enumerate(info["properties"], 1):
        if not p["garages"]:
            continue
        pid = p["id"]
        label = GARAGE_NAMES.get(pid) or AREAS.get(pid) or readable(p["label"], f"Unnamed location {index}")
        non_vanilla = pid in NON_VANILLA_GARAGES
        reference = p["layout"] == "mega" and not non_vanilla
        warning = property_warning(p, reference)
        place = dict(propertyId=pid, label=label, area=pid in AREAS, kind=p["kind"], owned=p["owned"],
                     nonVanilla=non_vanilla, reference=reference, unlockWarning=warning, spaces=[])
        place["areaAlias"] = property_area(pid, property_names)
        if pid == KEY_LENTO_PROPERTY:
            place["estate"] = key_lento_estate(save)
        if not p["owned"] and p["kind"] in ("garage", "safehouse", "edition", "unavailable"):
            place["unlock"] = control("give/"+pid, "Add parking record" if warning and not non_vanilla else "Unlock", False,
                                      warning=warning, propertyLabel=label)
        if place.get("unlock") and not warning:
            for loc in garage._garages(view, [int(pid, 16)]):
                if loc["row"] is None and not loc["ambient"]:
                    for i in range(loc["capacity"]):
                        sid = garage._spot_id(loc["pid"], False, i)
                        result["planned"].append(dict(label=label, number=i+1, unlock=place["unlock"], reference=place["reference"], nonVanilla=non_vanilla,
                            add=control("add/"+sid, "Unlock and add", "", "models")))
        for s in spots.values():
            if s["property"] != pid:
                continue
            space = dict(id=s["id"], number=s["index"]+1, outdoor=s["ambient"], free=s["free"])
            if s["free"] and s["id"] not in conflicts and not s["experimental"] and p["owned"]:
                space["add"] = control("add/"+s["id"], "Add vehicle", "", "models",sourceBuild=p["kind"]=="garage" and not s["ambient"])
                if s["id"] in dubsta_spots:
                    space["dubsta"] = True
                    result["dubsta"]["available"] = True
            place["spaces"].append(space)
        result["locations"].append(place)

    for v in info["vehicles"]:
        guid = v["guid"]
        identity = identities[guid]
        name = base(v["model"], v["label"])
        special = variants.get((v["model"], presets.get(guid)))
        if special == "Cheetah 1010":
            special = "1010 Cheetah"
        photo_name = {"'67 Dominator Buggy": "'67 Vapid Dominator Buggy", "'70 Riata": "Vapid Riata"}.get(name, name)
        photo = PHOTOS.get("standouts/"+slug(special or "")) or PHOTOS.get("vehicles/"+slug(photo_name))
        trunk = v["trunk"]
        cargo = []
        if trunk:
            for slot in trunk["slots"]:
                for item in [slot, *slot.get("contents", [])]:
                    cargo.append(f"{item['qty']} × {garage_trunks.label_for(item)}")
        car = dict(guid=guid, key=v['key'], name=name, variant=special or v["policeVariantLabel"] or v["appName"], photo=photo,
                   wyman=(v["model"], presets.get(guid)) in wyman,
                   clash=guid in clashes, linked=identity["linked"], unique=identity["unique"],
                   tagged=v["tagged"], parked=identity["parked"],
                   spot=v["spotId"], where=v["where"], storage=v["storage"],
                   owner=v["owner"] or ("shared" if guid in shared else None),
                   tracker=v["trackerKind"], trackerWhy=v["trackerWhy"], trackerExp=v["trackerExp"],
                   active=v["tracked"], plate=v["plate"], perf=v["perf"],
                   condition=v["condition"], cargo=cargo, capacity=trunk["size"] if trunk else None,
                   parts=v["installedParts"] or [], finish=v["paintFinish"]["name"], edits=[])
        result["cars"].append(car)
        if v["spotId"] in conflicts:
            location=next((p["label"] for p in result["locations"] if p["propertyId"]==v["property"]),None)
            car["slotConflict"]=True
            car["propertyLabel"]=location or "Unidentified property"
            if type(v["spot"]) is int:
                car["propertyLabel"]+=f" · Slot {v['spot']+1}"
        car["model"] = v["model"]
        car["presetName"] = special or vehicle_performance.OBSERVED_PRESET_NAMES.get((v["model"], presets.get(guid))) or ("No saved preset" if presets.get(guid)=="00000000" else "Unidentified preset")
        car["registrationItem"] = any(row["slot"]==garage.J("slotid_registration") and
                                      row["item"]==garage.J("vehiclemod_registration_001")
                                      for row in children.get(guid, []))
        car["upgrades"] = (v["upgrades"] or {}).get("installed", [])
        car["modWhy"] = v["modWhy"]
        model_name = garage.MODELS.get(int(v["model"], 16), {}).get("name")
        if v["trackerWhy"] == "layout" and model_name and any(
                row["item"] in garage.TRACKER_ITEMS and
                row["slot"] != garage.J(f"slotid_vmod_{model_name}_base_tracker")
                for row in children.get(guid, [])):
            car["trackerAttachmentMismatch"] = True
        installed = {}
        car["installed"] = installed
        if model_name:
            ids = {garage.J(f"slotid_vmod_{model_name}_base_{k}"): k for k, _ in garage.INSTALLED_PART_SLOTS}
            for child in children.get(guid, []):
                slot_id = ids.get(child["slot"])
                if slot_id:
                    name = PART_NAMES.get(f'{child["item"] & garage.M32:08x}', "Installed · name unknown")
                    installed[slot_id] = name if slot_id not in installed else "Multiple entries"

        def edit(action, label, value=False, options=None, **metadata):
            path = control(guid+"/"+action, label, value, options, **metadata)
            car["edits"].append(path)
            return path

        vehicle_parts.detail(car,identity,v,edit)
        garage_audit.inspect(car,inventory[guid],children.get(guid,[]),identity,v,edit)
        if clashes.get(guid) and identity["linked"] and identity["parked"]:
            edit("renumber", "Assign unique record number")

        if v["ownerEdit"] and v["key"] and car["owner"]:
            edit("owner", "Owner", v["owner"] or "", {"": "Shared", "jason": "Jason", "lucia": "Lucia"})
        if v["plateEdit"]:
            edit("plate", "Plate", v["plate"] or "")
        if v["trackerEdit"] or v["trackerExp"]:
            edit("untrack", "Remove tracker")
        if v["conditionEdit"] and v["condition"]:
            condition = v["condition"]
            if identity["linked"]:
                for name in garage_direct.condition_offsets(identity["raw"]):
                    edit("condition/"+name, name.title()+" (%)", garage_direct.condition_percentage(condition[name]))
            if condition["damaged"] or v["repairCost"]:
                edit("repair", "Repair")
            if condition["dirt"]:
                edit("clean", "Clean")
            if condition["fuel"] is not None and condition["fuel"] < 1:
                edit("refuel", "Refuel")
        if v["upgradeEdit"]:
            for key in v["upgrades"]["canAdd"]:
                edit("upgrade/"+key, "Install "+key)
        if v["paintFinish"]["edit"]:
            edit("finish", "Paint finish", v["paintFinish"]["item"] or "",
                 {x["item"]: x["name"] for x in info["paintFinishes"]["items"] if x["name"]})
        if v["specEdit"]:
            edit("police", "Police specification (experimental)", v["policeSpec"])
        spec_word=int.from_bytes(identity["raw"][16:20],"little") if identity["linked"] else None
        def allowed_source_part(slot,part):
            reference=garage_source_builds.part_options(v["model"],slot).get(part)
            return not reference or reference["spec"]==spec_word
        if v["modEdit"]:
            for spec in info["mods"]["models"].get(v["model"], []):
                key = spec["slot"]
                slot = v["mods"]["slots"].get(key)
                if not slot or slot["locked"]:
                    continue
                choices = {"": "Stock"} if spec["nullable"] else {}
                if key == "livery":
                    special_vinyls = vehicle_parts.recipes().get(v["model"], ({},{}))[0]
                    choices.update(special_vinyls)
                for i, part in enumerate(spec["options"], 1):
                    if not allowed_source_part(key,part):continue
                    label = (info["mods"]["names"].get(part) or PART_NAMES.get(part)
                             or catalog_label(v["model"],key,part)
                             or vehicle_parts.pretty(vehicle_parts.NAMES.get(int(part,16),"")))
                    choices[part] = label or ("Stock" if part in spec["stock"] else f"Unnamed option {i}")
                if key == "livery":
                    car["modelVinyls"] = list(choices)
                    for part, label in sorted(vehicle_parts.common().items(), key=lambda pair: pair[1]):
                        choices.setdefault(part, label)
                current = slot["part"] or ""
                if current and current not in choices:
                    component = vehicle_parts.NAMES.get(int(current,16), "")
                    installed[key] = (info["mods"]["names"].get(current) or PART_NAMES.get(slot["item"])
                                      or PART_NAMES.get(current) or vehicle_parts.pretty(component) or "Installed · name unknown")
                if current in choices and current:
                    installed[key] = choices[current]
                if choices.keys() - {current}:
                    edit("mod/"+key, {"livery":"Vinyl / livery","tyres_sidewall_sticker":"Tire lettering"}.get(key,spec["label"]), current, choices)
        direct_mods=info["mods"]
        if v["model"] in direct_mods["models"]:
            direct_mods={**direct_mods,"models":{v["model"]:[{**spec,"options":[part for part in spec["options"] if allowed_source_part(spec["slot"],part)]} for spec in direct_mods["models"][v["model"]]]}}
        garage_direct.describe(car,identity,inventory[guid],children.get(guid,[]),view,edit,direct_mods)
        garage_trunks.describe(car,v,view,edit)
        # Annotate existing choices only. Never infer which variants accept a new part.
        for path in car["edits"]:
            if "/mod/" not in path and "/component/" not in path:
                continue
            spec = result["controls"][path]
            slot = path.split("/")[2]
            named = {word: bool(garage.gmods.ITEM.get(int(word,16)))
                     for word in spec["options"]
                     if word in PART_IDENTIFIERS
                     and catalog_label(car["model"], slot, word)}
            if named:
                spec["catalogItems"] = named
            new_parts={word:garage_source_builds.part_note(row) for word,row in garage_source_builds.part_options(car["model"],slot).items() if word in spec["options"] and row["spec"]==spec_word}
            if new_parts:
                spec["sourcePartNotes"]=new_parts
                spec.setdefault("catalogItems",{}).update({word:True for word in new_parts})
        if (v["spotId"] not in conflicts and v["moveEdit"] and identity["linked"] and identity["parked"] and not v["tracked"]
                and (not v["moveStandard"] or v["property"] in standard)):
            targets = {}
            for s in spots.values():
                if s["id"] in conflicts or s["property"] != v["property"] or s["ambient"]:
                    continue
                other = next((x for x in info["vehicles"] if x["spotId"] == s["id"]), None)
                if not s["free"] and (not other or not other["moveEdit"] or other["tracked"]
                                      or not identities[other["guid"]]["linked"]
                                      or (other["moveStandard"] and s["property"] not in standard)):
                    continue
                occupant = (variants.get((other["model"], presets.get(other["guid"])))
                            or base(other["model"], other["label"])) if other else "Empty"
                targets[s["id"]] = f"Space {s['index']+1} · {occupant}"
            if len(targets) > 1:
                edit("move", "Move or swap", v["spotId"], targets)
        if (v["spotId"] not in conflicts and identity["parked"] and not v["tracked"] and v["spotId"] in spots
                and not spots[v["spotId"]]["ambient"] and identity["linked"]):
            if v["property"] in standard:
                options = {s["model"]+":"+s["preset"]:s["name"] for s in info["standouts"]
                           if s["model"]==v["model"] and not any(s[k] for k in ("called","look","crashWarn","oversized"))
                           and garage.standout.recipe(int(s["model"],16),int(s["preset"],16))["saved_preset"]==int(s["preset"],16)}
                source_options={r["value"]:r["name"] for r in source_by_model.get(v["model"],[]) if garage_source_builds.recipe(*(int(k,16) for k in r["value"].split(":")))["spec"]==spec_word}
                if options or source_options:
                    car["builds"] = {key:vehicle_parts.preset_info(key) for key in options|source_options}
                    edit("preset","Rebuild as full preset","",dict(sorted((options|source_options).items(),key=lambda p:p[1])),sourceOptions=list(source_options))
                    if vehicle_parts.DEVILS_ROPE in options:
                        edit("extraArmor","Add body armor and run-flat tires to Devil’s Rope")
            edit("replace", "Replace vehicle", "", "models",sourceBuild=v["property"] in standard)
            edit("remove", "Remove vehicle")
    result["values"] = [
        dict(label="Owned vehicles", value=len(result["cars"]), readOnly=True),
        dict(label="Unlocked locations", value=sum(p["owned"] for p in result["locations"]), readOnly=True),
    ]
    return result

def update(editor, section, path, value, expected, error):
    if section != SECTION or path != "/garage/batch" or not isinstance(value, dict) or not value:
        raise error("bad_value", "Invalid garage request")
    data = editor.working_path.read_bytes()
    if expected != hashlib.sha256(data).hexdigest():
        raise error("stale_field", "The save changed. Reload Garage before applying edits.")
    page = snapshot(data)
    cars = {c["guid"]: c for c in page["cars"]}
    request = defaultdict(list)
    request["experimental"] = True
    grouped = defaultdict(dict)
    before = {}
    replacements = {}
    rope = {}
    dubsta = None
    dubsta_controls = {space["add"] for loc in page["locations"] for space in loc["spaces"] if space.get("dubsta")}

    def install(spot, target, ref=None):
        model, _, preset = target.partition(":")
        if preset and any(r["value"]==target and r["available"] for r in page["sourceBuilds"]):
            if ref:request["replace"].append(dict(key=ref,model=model,standout=preset))
            else:request["add"].append(dict(model=model,spot=spot,standout=preset))
        elif preset:
            dest = next((p for p in page["locations"] if any(s["id"] == spot for s in p["spaces"])), None)
            if not any(s["add"] == "add/"+spot for s in page["planned"]) and (not dest or dest["kind"] != "garage"):
                raise error("bad_value", "Wyman cars require a standard indoor garage.")
            request["shared"].append(dict(code=wyman_cars.CODES[model],
                                          **({"replace":ref} if ref else {"spot":spot})))
        elif ref:
            request["replace"].append(dict(key=ref, model=model, record="donor"))
        else:
            request["add"].append(dict(model=model, spot=spot, record="donor"))
    for field, target in value.items():
        cell = page["controls"].get(field)
        if not cell or type(target) is not type(cell["value"]) or target == cell["value"]:
            raise error("bad_value", "Invalid garage change")
        opts = cell["options"]
        if opts == "models":
            opts = set(page["models"]) | {r["value"] for r in page["wyman"] if r["available"]}
            if field in dubsta_controls:
                opts.add(garage_dubsta.VALUE)
            if cell.get("sourceBuild"):opts.update(r["value"] for r in page["sourceBuilds"] if r["available"])
        if opts is not None and target not in opts:
            raise error("bad_value", "Unavailable garage option")
        before[field] = cell["value"]
        guid, action = field.split("/", 1)
        if guid == "give":
            request.setdefault("properties", {"give": [], "ledger": False})["give"].append(action)
        elif guid == "add":
            planned = next((s for s in page["planned"] if s["add"] == field), None)
            if planned and not value.get(planned["unlock"]):
                raise error("bad_value", "Unlock this garage before adding a car.")
            if target == garage_dubsta.VALUE:
                if dubsta is not None:
                    raise error("bad_value", "Choose one space for Dre’Quan’s Widebody Dubsta.")
                dubsta = action
            else:
                install(action, target)
        else:
            grouped[guid][action] = target
    touched = set()
    direct = {}
    trunks = {}
    for guid, edits in grouped.items():
        c = cars[guid]
        typed = {k:v for k,v in edits.items() if k.startswith(garage_direct.CONDITION)}
        if typed:
            if (("condition/fuel" in typed and "refuel" in edits)
                    or ("condition/dirt" in typed and "clean" in edits)):
                raise error("bad_value","Choose a typed condition value or the matching service action.")
            if edits.keys() & {"replace", "remove", "preset", "move", "renumber"} or any(
                    k.startswith("trunk/") for k in edits):
                raise error("bad_value","Apply typed condition values separately from this vehicle operation.")
            direct[guid]=typed
            edits={k:v for k,v in edits.items() if k not in typed}
            if not edits:
                continue
        if any(k.startswith("trunk/") for k in edits):
            if not all(k.startswith("trunk/") for k in edits):
                raise error("bad_value","Apply trunk changes separately from other changes to this vehicle.")
            trunks[guid]=edits
            continue
        if any(k.startswith(garage_direct.DIRECT) for k in edits):
            if not all(k.startswith(garage_direct.DIRECT) for k in edits):
                raise error("bad_value","Apply direct components and developer fields separately from workshop changes on this vehicle.")
            direct.setdefault(guid,{}).update(edits)
            continue
        ref, key = "guid:"+guid, c["key"]
        if any(action.startswith("color/") for action in edits):
            if not all(action.startswith("color/") for action in edits):
                raise error("bad_value","Apply paint colors separately from other changes to this vehicle.")
            drop,put=garage_audit.color_change(guid,edits,before)
            request["mmSwaps"].append(dict(key=key,drop=drop,put=put))
            continue
        if "extraArmor" in edits and edits.get("preset")!=vehicle_parts.DEVILS_ROPE:
            raise error("bad_value","Extra armor requires the Devil’s Rope build.")
        if "move" in edits:
            pair = {c["spot"], edits["move"]}
            if len(edits)>1 or touched & pair or any(other != guid and cars[other]["spot"] in pair for other in grouped):
                raise error("bad_value", "Select a swap on one car only. Apply other edits to those cars separately.")
            touched.update(pair)
        if "renumber" in edits:
            if len(edits)>1:
                raise error("bad_value", "Repair the duplicate number separately from other edits on this car.")
            request["renumber"].append(key)
        if "replace" in edits or "remove" in edits or "preset" in edits:
            if len(edits.keys()-{"extraArmor"}) > 1:
                raise error("bad_value", "Clear other changes on a car before removing or replacing it.")
            if "remove" in edits:
                request["remove"].append(ref)
            else:
                if "preset" in edits:
                    model,preset=edits["preset"].split(":")
                    swap=dict(key=ref,model=model,standout=preset)
                    if edits["preset"]==vehicle_parts.DEVILS_ROPE:
                        # The custom plate writer needs 8 positions ending in a letter.
                        swap["plate"]="    FCMC"
                        rope[c["spot"]]=edits.get("extraArmor",False)
                    request["replace"].append(swap)
                else:
                    install(c["spot"], edits["replace"], ref)
                if c["owner"] in ("lucia", "jason"):
                    replacements[c["spot"]] = c["owner"]
            continue
        if "owner" in edits:
            request["owners"].append(dict(key=key, owner=edits["owner"] or None))
        if "move" in edits:
            request["moves"].append(dict(key=key, to=edits["move"]))
        if "plate" in edits:
            if len(edits["plate"])>8 or (not edits["plate"].strip(" ") and edits["plate"]!="        "):
                raise error("bad_value","Use up to eight plate positions. A blank plate requires exactly eight spaces.")
            request["plates"].append({"key": key, "from": c["plate"] or "", "to": edits["plate"]})
        if "untrack" in edits:
            request["untrack"].append(key)
        if "untag" in edits:
            request["untag"].append(key)
        if "finish" in edits:
            request["finishes"].append(dict(key=key, finish=edits["finish"]))
        service = {k: True for k in ("refuel", "clean", "repair") if k in edits}
        if service:
            request["condition"].append(dict(key=key, **service))
        if "police" in edits:
            request["specs"].append(dict(key=key, police=edits["police"]))
        if "protection" in edits:
            request["bulletproof"].append(dict(key=key,on={"off":False,"on":True,"stack":"stack"}[edits["protection"]]))
        if "tireSet" in edits:
            if len(edits)>1:
                raise error("bad_value","Apply the tire set separately from other changes to this vehicle.")
            old=set(before[guid+"/tireSet"].split("."))
            new=edits["tireSet"].split(".")
            request["mmSwaps"].append(dict(key=key,drop=sorted(old-set(new)),put=[w for w in new if w not in old]))
        mods = {k[4:]: v or None for k, v in edits.items() if k.startswith("mod/")}
        if mods:
            request["mods"].append(dict(key=key, set=mods,force=mods.get("livery") in vehicle_parts.common()))
        upgrades = [k[8:] for k in edits if k.startswith("upgrade/")]
        if upgrades:
            request["upgrades"].append(dict(key=key, add=upgrades))
    built = data
    if dubsta is not None:
        try:
            built = garage_dubsta.add(built, dubsta)
        except garage_dubsta.ERRORS:
            raise error("write_failed", "The SNOOP Dubsta add did not verify. Garage unchanged.") from None
    if "properties" in request and "shared" in request:
        # A restoration can only be installed in a garage already present on read.
        # Rebuild in memory and commit both changes in one verified undo step.
        built, _ = garage.apply(built, dict(experimental=True, properties=request.pop("properties")))
    if len(request)>1:
        built, _ = garage.apply(built, dict(request))
    if rope:
        rows = [v for v in garage.read(built)["vehicles"] if v["spotId"] in rope]
        built,_=garage.apply(built,dict(experimental=True,mmSwaps=[
            dict(key=v["key"],put=[vehicle_parts.FINAL_CHAPTER_PLATE],drop=[]) for v in rows]))
        protection=[dict(key=v["key"],on=True) for v in rows if rope[v["spotId"]]]
        if protection:
            built,_=garage.apply(built,dict(experimental=True,bulletproof=protection))
    if replacements:
        vehicles = garage.read(built)["vehicles"]
        owners = [dict(key=v["key"], owner=replacements[v["spotId"]]) for v in vehicles
                  if v["spotId"] in replacements]
        built, _ = garage.apply(built, dict(experimental=True, owners=owners))
    if direct:
        built = garage_direct.write(built,direct,error)
    if trunks:
        built = garage_trunks.write(built,trunks,error)
    if built == data:
        raise error("bad_value", "No garage change was written. Check the selection.")
    checked = garage.read(built)
    if checked.get("problem"):
        raise error("write_failed", "Garage verification failed")
    requested = {key.split("/")[1] for key, enabled in value.items() if key.startswith("give/") and enabled}
    if requested - {prop["id"] for prop in checked["properties"] if prop["owned"]}:
        raise error("write_failed", "The requested parking record did not verify. Garage unchanged.")
    garage_records.verify(data, built, value, error)
    if dubsta is not None:
        try:
            save = garage.fl.Save(built)
            view = garage._view(save.text(garage.SEC_INV))
            garage_dubsta.verify_target(save, view, garage_records.inspect(built)[0], dubsta, garage_dubsta.recipe())
        except garage_dubsta.ERRORS:
            raise error("write_failed", "The SNOOP Dubsta add did not verify. Garage unchanged.") from None
    if rope:
        cars_by_spot={c["spot"]:c for c in snapshot(built)["cars"] if c["spot"] in rope}
        for spot,extra in rope.items():
            car=cars_by_spot[spot]
            row=next(v for v in checked["vehicles"] if v["spotId"]==spot)
            if (not car["registrationItem"] or car["tracker"] or (car["plate"] or "").strip()!="FCMC"
                    or row["plateWord"]!=vehicle_parts.FINAL_CHAPTER_PLATE
                    or set(car["protection"] or [])!=({"glass","body","tyres"} if extra else {"glass"})
                    or not car.get("tireMatch","").startswith("Devil's Rope")
                    or row["mods"]["slots"]["livery"]["part"]!="e860fd0a"):
                raise error("write_failed","Devil’s Rope build verification failed. Garage unchanged.")
    if any(k.endswith(("/tireSet","/mod/livery","/protection")) for k in value):
        controls=snapshot(built)["controls"]
        for field,target in value.items():
            if field.endswith(("/tireSet","/mod/livery","/protection")) and controls.get(field,{}).get("value")!=target:
                raise error("write_failed","The selected part did not survive the save rebuild.")
    editor._commit(built, section, path, "Garage", before, value)
    return {"changed": True, "value": value, "history": editor._history[-1]}
