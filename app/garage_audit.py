"""Read vehicle inventory columns, child rows and ordered component words without flattening duplicates."""
from functools import lru_cache
import garage_studio_engine as g
from garage_components import NAMES, CANDIDATES
from vehicle_parts import pretty


def scalar(value):
    # The JSON tree contains signed 64-bit identifiers that JS cannot round trip as numbers.
    return str(value) if type(value) is int and abs(value)>9007199254740991 else value


def group(name):
    if not name:
        return "Unresolved"
    for label, tokens in (("Tires and wheels",("tyre","wheel","rim_","brake")),
                          ("Paint and graphics",("paint","livery","respray","decal")),
                          ("Glass and lighting",("window","glass","tint","light_")),
                          ("Protection and security",("armour","alarm","steal","tracker","lock_")),
                          ("Condition",("wearstate",)),
                          ("Engine and handling",("engine","exhaust","statmod","boost","transmission","induction")),
                          ("Interior",("seat","interior","dashboard")),
                          ("Plates",("lplate","plate"))):
        if any(t in name for t in tokens):
            return label
    return "Other parts"


@lru_cache(maxsize=3)
def palette(layer):
    prefix=f"cmn_paint{layer}_colour_"
    choices={}
    for word,name in NAMES.items():
        if word in CANDIDATES or not name.startswith(prefix):
            continue
        colour=name[len(prefix):]
        spec=f"cmn_paint{layer}_specular_{colour}"
        second=g.J(spec)
        if NAMES.get(second)==spec and second not in CANDIDATES:
            choices[f"{word:08x}.{second:08x}"]=pretty(colour)
    return dict(sorted(choices.items(),key=lambda entry:entry[1]))


def inspect(car, row, children, record, vehicle, edit):
    columns=row["cols"]
    words=(g.record_words(record["raw"]) or []) if record["linked"] else []
    names=[NAMES.get(k,"") for k in words]
    radio=columns[g.V_RADIO]&g.M32
    car["radio"]=pretty(NAMES.get(radio,"unknown").removeprefix("radio_")) if radio else "Unset"
    car["lastUsed"]=bool(columns[g.V_X95])
    car["repairCost"]=columns[g.V_REPAIR]
    car["equipped"]=bool(columns[g.F])
    car["tagReason"]=vehicle["untagWhy"]
    if vehicle["untagEdit"]:
        edit("untag","Remove red tag")
    if car["presetName"]=="Unidentified preset":
        source=NAMES.get(record["preset"],"")
        if source:
            car["presetName"]=pretty(source)+" (internal name)"
    def describe(cols):
        return {NAMES.get(int(k[1:],16),k):scalar(val) for k,val in cols.items()}
    parts=[dict(index=i+1,word=f"{w:08x}",name=name or None,group=group(name),
                candidate=w in CANDIDATES) for i,(name,w) in enumerate(zip(names,words))]
    car["audit"]=dict(inventory=describe(columns),children=[
        dict(slot=NAMES.get(r["slot"]),item=NAMES.get(r["item"]),
             columns=describe(r["cols"] if "cols" in r else dict(zip(g.MAIN_COLUMNS,
                (r["guid"],r["parent"],r["item"],r["slot"],r["qty"],r["eq"])))))
        for r in children],components=parts,linked=record["linked"],
        recordNumber=record["number"],recordSize=len(record["raw"] or b""),
        inventoryModel=car["model"],recordModel=record["model"],
        slots=(vehicle["mods"] or {}).get("slots",{}))
    car["colors"]={}
    for layer in (1,2,3):
        prefix=f"cmn_paint{layer}_"
        pair=[]
        for kind in ("colour","specular","type"):
            tag=prefix+kind+"_"
            found=[(w,n[len(tag):]) for w,n in zip(words,names) if n.startswith(tag)]
            if found:
                car["colors"][f"Paint {layer} · {kind}"]=" / ".join(pretty(n) for w,n in found)
            if kind!="type" and len(found)==1:
                pair.append(found[0][0])
        value=".".join(f"{w:08x}" for w in pair)
        if (len(pair)==2 and record["parked"] and vehicle["modEdit"] and
                not vehicle["paintFinish"]["shift"] and "paynspray_paint" not in car["installed"]
                and value in palette(layer)):
            edit("color/"+str(layer),f"Paint {layer} color",value,palette(layer))
    car["windows"]=[pretty(name.removeprefix("cmn_window_")) for name in names
                    if name.startswith("cmn_window_tint") and "_assign_" not in name]
    car["lockedParts"]=[pretty(slot) for slot,meta in car["audit"]["slots"].items() if meta["locked"]]


def color_change(guid,edits,before):
    remove,add=[],[]
    for key,value in edits.items():
        remove.extend(before[guid+"/"+key].split("."))
        add.extend(value.split("."))
    return remove,add
