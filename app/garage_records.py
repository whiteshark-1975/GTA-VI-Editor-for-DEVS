"""Extra postconditions for vehicle operations. Read the rebuilt save from scratch."""
from collections import Counter
import garage_studio_engine as g


def inspect(data):
    save = g.fl.Save(data)
    view = g._view(save.text(g.SEC_INV))
    records = g.fl.payload(save.text(g.SEC_VEH), g.SEC_VEH)[g.K_RECORDS]
    by_key = {}
    counts = Counter()
    for rec in records:
        raw = g._record_raw(rec)
        key = rec[g.K_REC_ID] & g.M32
        counts[key] += 1
        by_key[key] = raw
    numbers = Counter(g._record_num(g._record_raw(rec)) for rec in records)
    rows = view["vehicles"]
    serials = Counter(r["cols"][g.V_SERIAL] & g.M32 for r in rows)
    refs = Counter(r["cols"][g.V_KEY] & g.M32 for r in rows)
    garages = {(loc["pid"], loc["ambient"]) for loc in g._garages(view)}
    cars = {}
    for row in rows:
        c = row["cols"]
        guid = f"{row['guid'] & g.M64:016x}"
        key = c[g.V_KEY] & g.M32
        raw = by_key.get(key)
        number = g._record_num(raw)
        serial = c[g.V_SERIAL] & g.M32
        where, location = g._locate_vehicle(view, row, garages)
        spot = g._spot_id(*location) if where == "garage" and location is not None else None
        model = g._record_model(raw)
        catalogue = g.MODELS.get(model,{})
        if where == "exclusive":
            for base,variant in g.EDITION_VARIANT.items():
                if variant == model:
                    catalogue = g.MODELS[base]
                    break
        linked = bool(key and counts[key] == refs[key] == 1 and raw and g.record_tlvs(raw)
                      and catalogue.get("item") == row["item"])
        parked = bool(spot and c[g.V_PROP] & g.M32 == location[0]
                      and c[g.V_PARK] & g.M32 == row["slot"] == g.SPOT[location[2]])
        cars[guid] = dict(key=key, model=model, serial=serial, number=number, raw=raw, spot=spot,
                          linked=linked, parked=parked, unique=bool(serial and number and
                          numbers[number] == serials[serial] == 1), flags=c[g.V_BITS], owner=c[g.V_OWNER],
                          preset=c[g.V_PRESET] & g.M32)
    return cars, set(by_key)


def verify(data, built, changes, error):
    old, _ = inspect(data)
    new, keys = inspect(built)
    def require(ok, message):
        if not ok:
            raise error("write_failed", message + " Garage unchanged.")

    def at(cars, spot):
        found = [(guid, car) for guid, car in cars.items() if car["spot"] == spot]
        require(len(found) == 1, "Expected exactly one vehicle in the selected space.")
        return found[0]

    expected_count = len(old)
    for path, target in changes.items():
        guid, action = path.split("/", 1)
        if guid == "give":
            continue
        if guid == "add" or action in ("replace","preset"):
            if guid == "add":
                spot = action
                expected_count += 1
            else:
                spot = old[guid]["spot"]
            _, car = at(new, spot)
            model, _, preset = target.partition(":")
            require(car["linked"] and car["unique"] and car["parked"]
                    and car["model"] == int(model, 16) and car["flags"] == g.PARKED_BITS,
                    "The new car's model, parking or record identity could not be verified.")
            if preset:
                require(car["preset"] == int(preset, 16), "The saved restoration preset differs.")
                source=g.garage_source_builds.recipe(int(model,16),int(preset,16))
                if source:
                    import garage_fields
                    if (model,preset) in garage_fields.restorations():source=None
                if source:
                    require(g.record_words(car["raw"])==source["parts"] and int.from_bytes(car["raw"][16:20],"little")==source["spec"],
                            "The selected source configuration parts or spec did not verify.")
            if guid != "add":
                require(car["owner"] == old[guid]["owner"], "Owner changed on replacement.")
        elif action == "remove":
            expected_count -= 1
            require(guid not in new and old[guid]["key"] not in keys
                    and not any(x["spot"] == old[guid]["spot"] for x in new.values()),
                    "Removal left a vehicle or record behind.")
        elif action == "move":
            source = old[guid]["spot"]
            for start, end in [(source, target), (target, source)]:
                if not any(x["spot"] == start for x in old.values()):
                    require(not any(x["spot"] == end for x in new.values()), "Source space still occupied.")
                    continue
                prev_id, prev = at(old, start)
                next_id, after = at(new, end)
                require(prev_id == next_id and after["parked"] and after["linked"]
                        and all(prev[k] == after[k] for k in ("key","serial","raw","owner","preset","flags")),
                        "The swap changed vehicle identity, parts or registration data.")
        elif action == "renumber":
            prev, after = old[guid], new.get(guid)
            require(after and after["unique"] and after["linked"] and prev["number"] != after["number"]
                    and prev["raw"][:24] == after["raw"][:24] and prev["raw"][26:] == after["raw"][26:]
                    and all(prev[k] == after[k] for k in ("key","serial","spot","owner","preset","flags")),
                    "Record number repair did not verify.")
        elif action.startswith(("mod/","color/")) or action in ("tireSet", "protection", "police"):
            prev, after = old[guid], new.get(guid)
            require(after and all(prev[k] == after[k] for k in ("key","serial","model","number","spot","preset")),
                    "Vehicle identity or parking changed during a parts edit.")
            if action == "tireSet":
                from vehicle_parts import code, tires
                old_words = g.record_words(prev["raw"])
                new_words = g.record_words(after["raw"])
                old_tires = {int(w,16) for w in code(tires(old_words)).split(".")}
                new_tires = {int(w,16) for w in target.split(".")}
                require([w for w in old_words if w not in old_tires] == [w for w in new_words if w not in new_tires],
                        "A tire swap affected other vehicle parts.")
            if action.startswith("color/"):
                from garage_audit import NAMES
                changes_for_car=[(path.split("/")[-1],val) for path,val in changes.items()
                                 if path.startswith(guid+"/color/")]
                prefixes=tuple(f"cmn_paint{i}_{kind}_" for i,_ in changes_for_car for kind in ("colour","specular"))
                old_words=g.record_words(prev["raw"])
                new_words=g.record_words(after["raw"])
                def paint(word):
                    return NAMES.get(word,"").startswith(prefixes)
                require([w for w in old_words if not paint(w)]==[w for w in new_words if not paint(w)]
                        and sorted(w for w in new_words if paint(w))==
                        sorted(int(w,16) for _,val in changes_for_car for w in val.split(".")),
                        "Paint colors did not verify or another part changed.")
    require(len(new) == expected_count, "Vehicle count differs from the requested edits.")
