"""Stored model statistics. No garage, vehicle discovery or ownership operations."""
import featurelib as fl
import gamelabels
import meanings
import savedit


SCHEMA = (
    ("Driving","Jason · Driving time","driveduration","int64",0x25350e5c),
    ("Driving","Lucia · Driving time","driveduration","int64",0xb3634b85),
    ("Driving","Travel time","timetraveling","int64",fl.STORY),
    ("Driving","Owned · Driving time","owneddriveduration","int64",fl.STORY),
    ("Driving","Stolen · Driving time","stolendriveduration","int64",fl.STORY),
    ("Driving","Last driven · raw date","lastdrivendate","int64",fl.STORY),
    ("Performance","Distance","dist","float",fl.STORY),
    ("Performance","Owned distance","owneddrivedistance","float",fl.STORY),
    ("Performance","Stolen distance","stolendrivedistance","float",fl.STORY),
    ("Performance","Fastest speed","fastestspeed","float",fl.STORY),
    ("Acquisition","Owned now","ownednow","bool",fl.STORY),
    ("Acquisition","Acquired counter",0x2395b4b5,"u32",fl.STORY),
    ("Acquisition","Owned · Purchased","ownedpurchased","u8",fl.STORY),
    ("Acquisition","Owned · Stolen","ownedstolen","u32",fl.STORY),
    ("Acquisition","Times purchased","numpurchased","u32",fl.STORY),
    ("Acquisition","Times stolen","stolen","int32",fl.STORY),
    ("Acquisition","Times sold","numsold","u32",fl.STORY),
    ("Spending and mods","Vehicle spending","spendvehicles","int64",fl.STORY),
    ("Spending and mods","Modification spending","spendvehiclemods","int64",fl.STORY),
    ("Spending and mods","Modifications","nummods","u32",fl.STORY),
    ("Spending and mods","Kits collected","kitscollected","u8",fl.STORY),
    ("Damage and combat","Owned vehicles destroyed","owneddestroyed","int32",fl.STORY),
    ("Damage and combat","Stolen vehicles destroyed","stolendestroyed","int32",fl.STORY),
    ("Damage and combat","Ambient vehicles destroyed","ambientdestroyed","int32",fl.STORY),
    ("Damage and combat","Kills","kills","int32",fl.STORY),
    ("Damage and combat","Drive-by kills","drivebykills","int32",fl.STORY),
)
RESPRAYS = "paynsprayed"
RESPRAY_OWNERS = (("Total", fl.STORY), ("Jason", 0x25350e5c), ("Lucia", 0xb3634b85))
STUNTS = {fl.h(qualifier): label for qualifier, label in (
    ("wheelie", "Wheelie"), ("stoppie", "Stoppie"), ("twowheel", "Two-wheel driving"),
    ("vehiclejump", "Vehicle jump"),
)}
STUNT_METRICS = (
    ("Longest distance", "longestdist", "float"),
    ("Total distance", "totaldist", "float"),
    ("Longest time", "longesttime", "int64"),
    ("Total time", "totaltime", "int64"),
)
STUNT_BASES = {fl.h(base) for _, base, _ in STUNT_METRICS}


def _respray_values(fields, duplicates, qualifier):
    from category_views import game_stat
    for label, owner in RESPRAY_OWNERS:
        value = game_stat(fields, owner, duplicates, label, RESPRAYS, "u32", qualifier)
        saved = value["value"]
        if type(saved) is int and 0 <= saved <= fl.M32:
            yield dict(value, mode="driving_stat", respray=True)


def respray_rows(editor):
    import category_views as cv
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = cv.StatFields(editor)
    duplicates = cv.duplicate_stat_keys(fields.stats)
    base_key = fl.h(RESPRAYS)
    owner_keys = {fl.h(owner_id) for _, owner_id in RESPRAY_OWNERS}
    qualifiers = {q for base, q, owner in fields.stats.where if base == base_key and owner in owner_keys}
    keys = fields.stats.tables["qual"]
    names = {key: name for key, name in zip(keys, savedit.table_names(fields.stats.tables)["qual"], strict=True)
             if name and fl.h(name) == key}

    def label(qualifier):
        if qualifier == 0:
            return "All resprays"
        if qualifier == fl.h("carjackedvehicle"):
            return "Carjacked vehicle"
        name = names.get(qualifier)
        return (gamelabels.QUALIFIER_LABELS.get(qualifier) or meanings.QUALIFIER.get(qualifier)
                or (name[0].upper() + name[1:] if name else "Unidentified category"))

    rows = []
    for key in sorted(qualifiers, key=lambda qualifier: (qualifier != 0, label(qualifier).casefold(), qualifier)):
        name = label(key)
        values = list(_respray_values(fields, duplicates, key))
        if values:
            rows.append(dict(label=name, description="", sectionName="Resprays", values=values))
    cv.distinguish_records(rows)
    for row in rows:
        record_name = " · ".join(filter(None, (row["label"], row["description"])))
        for value in row["values"]:
            value["recordName"] = record_name
    return rows


def _stunt_values(fields, duplicates, qualifier):
    from category_views import game_stat

    for label, base, kind in STUNT_METRICS:
        field = game_stat(fields, fl.STORY, duplicates, label, base, kind, qualifier)
        saved = field["value"]
        if kind == "int64":
            if type(saved) is not int or not 0 <= saved <= savedit.TYPE_RANGE["int64"][1]:
                continue
            field["value"] = str(saved)
        elif type(saved) is not float or not 0 <= saved <= 3.4028234663852886e38:
            continue
        yield dict(field, mode="driving_stat", drivingStunt=True, sourcePath=field["path"],
                   recordName=STUNTS[qualifier])


def stunt_rows(editor):
    """Report the exact saved values. The physical units are unverified."""
    import category_views as cv
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = cv.StatFields(editor)
    duplicates = cv.duplicate_stat_keys(fields.stats)
    rows = []
    for qualifier, label in STUNTS.items():
        values = list(_stunt_values(fields, duplicates, qualifier))
        if values:
            rows.append(dict(label=label, description="", sectionName="Driving stunts", values=values))
    return rows


def specs(stats):
    import category_views as cv
    names = {r["model"]:r["name"] for key,r in cv.base_catalog()[0].items()
             if r["model"] and cv.base_vehicle_page(key,r["model"])}
    qualifiers = stats.tables["qual"]
    labels = savedit.table_names(stats.tables)["qual"]
    for q,code in zip(qualifiers,labels,strict=True):
        if not code or not code.endswith("_spec") or fl.h(code)!=q:
            continue
        if not stats.row("owneddriveduration",q):
            continue
        model,_,variant = code[:-5].partition("_")
        name = names.get(model,model.upper())
        suffix = {"base":"Standard","bank_hiest":"Bank heist","mrtastyrobbery":"Mr Tasty robbery"}.get(
            variant,variant.replace("_"," ").title())
        yield q, name, suffix, model


def values(fields,duplicates,q):
    from category_views import game_stat
    for group,label,base,kind,owner in SCHEMA:
        if base=="kitscollected" and not fields.stats.row(base,q,owner):
            continue
        v=game_stat(fields,owner,duplicates,label,base,kind,q)
        if v.get("mode")=="game_stat":
            v["mode"]="driving_stat"
        if base in ("driveduration","owneddriveduration","stolendriveduration","timetraveling"):
            v["unit"]="ms"
            v["trialTime"]=True
        v["drivingGroup"]=group
        yield v


def rows(editor):
    import category_views as cv
    fields=cv.StatFields(editor)
    duplicates=cv.duplicate_stat_keys(fields.stats)
    return [dict(label=name,description=variant,sectionName="Driving history",
                 values=list(values(fields,duplicates,q)))
            for q,name,variant,model in sorted(specs(fields.stats),key=lambda r:(r[1].casefold(),r[2]!="Standard",r[2]))]


def control(editor,path):
    import category_views as cv
    fields=cv.StatFields(editor)
    parts=path.split("/")
    if len(parts) not in (6,7) or not parts[-1].isdigit():
        return None
    group=fields.stats.groups.get(parts[3])
    index=int(parts[-1])
    if not group or index>=len(group["qual"]):
        return None
    q=fields.stats.tables["qual"][group["qual"][index]]
    base=fields.stats.tables["base"][group["base"][index]]
    if q in STUNTS and base in STUNT_BASES:
        if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
            return None
        return next((v for v in _stunt_values(fields,cv.duplicate_stat_keys(fields.stats),q)
                     if v["path"] == path), None)
    if base==fl.h(RESPRAYS):
        if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
            return None
        return next((v for v in _respray_values(fields,cv.duplicate_stat_keys(fields.stats),q)
                     if v["path"]==path),None)
    if q not in {key for key,*_ in specs(fields.stats)}:
        return None
    return next((v for v in values(fields,cv.duplicate_stat_keys(fields.stats),q)
                 if v.get("path")==path and v.get("mode")=="driving_stat"),None)
