"""Evidence for the garage studio. Only exact same-model builds supply tire swaps."""
from functools import lru_cache
import re
import garage_studio_engine as g
from garage_components import NAMES

DEVILS_ROPE = "734c5e50:d6b5257b"
# Seen on the two personal-storage records with this preset, Dec 14 and Dec 15.
FINAL_CHAPTER_PLATE = "9e1aa382"


def pretty(text):
    text = re.sub(r"lyr(\d+)", r"layer \1", text)
    text = re.sub(r"sidegraphic(\d+)", r"side graphic \1", text)
    return text.replace("_", " ").strip().title().replace("Lowpro", "Low Profile").replace("Tatoo", "Tattoo")


def tires(words):
    groups = {}
    for w in words:
        name = NAMES.get(w, "")
        if name.startswith("tyre_preset_"):
            continue
        for key, prefix in (("Tire", "tyre_"), ("Tread", "cmn_tyres_tread_"),
                            ("Sidewall", "cmn_tyres_wall_"), ("Grip", "cmn_statmod_tyres_")):
            if name.startswith(prefix):
                groups.setdefault(key, []).append(w)
                break
    return groups


def complete(groups):
    return len(groups)==4 and all(len(values)==1 for values in groups.values())


def code(groups):
    return ".".join(f"{groups[k][0]:08x}" for k in ("Tire","Tread","Sidewall","Grip"))


def describe(groups):
    return {k:" / ".join(pretty(re.sub(r"^(cmn_tyres_(wall|tread)_(car_)?|cmn_statmod_tyres_|tyre_)", "", NAMES[w])) for w in values)
            for k,values in groups.items()}


@lru_cache(maxsize=1)
def common():
    return {f"{w:08x}":pretty(name.removeprefix("cmm_livery_").removeprefix("x_lyr1_fill_"))
            for w,name in NAMES.items() if name.startswith("cmm_livery_") and
            g.gmods.LOOSE_SLOT.get(w)=="livery" and g.gmods.ITEM.get(w)==g.J("vehiclemod_"+name)}


@lru_cache(maxsize=1)
def recipes():
    result = {}
    for (model,preset),r in g.standout.offered():
        try:
            g._standout_build(model,preset,r)
        except g.fl.FeatureError:
            continue
        vinyls,sets = result.setdefault(f"{model:08x}", ({},{}))
        words = r["parts"]
        vinyl = [w for w in words if g.gmods.LOOSE_SLOT.get(w)=="livery"]
        if len(vinyl)==1 and f"{vinyl[0]:08x}" in common():
            vinyls[f"{vinyl[0]:08x}"] = r["name"]
        group=tires(words)
        if complete(group):
            sets.setdefault(code(group),r["name"]+" · "+describe(group)["Sidewall"])
    return result


def detail(car, record, vehicle, edit):
    words = (g.record_words(record["raw"]) or []) if record["linked"] else []
    groups=tires(words)
    car["tires"]=describe(groups)
    car["layers"]=[pretty(NAMES[w].split("_livery_",1)[1]) for w in words
                   if "_livery_lyr" in NAMES.get(w,"") or NAMES.get(w,"").startswith("cmn_livery_")]
    car["protection"]=vehicle["protection"]
    car["armor"] = armor(words)
    if vehicle["protectionEdit"]:
        options={"off":"Off","on":"Standard","stack":"Stacked"}
        current="stack" if vehicle["protectionStacked"] else "on" if len(vehicle["protection"])==3 else "off"
        if current=="off" and (vehicle["protection"] or vehicle["protectionWeak"]):
            current="keep"
            options["keep"]="Keep current grades"
        edit("protection","Glass, run-flat tires and body armor",current,options)
    _,donors=recipes().get(car["model"], ({},{}))
    if (complete(groups) and vehicle["modEdit"] and record["parked"]
            and "tyre_presets" not in car["installed"] and code(groups) in donors):
        car["tireMatch"]=donors[code(groups)]
        if len(donors)>1:
            edit("tireSet","Tire set · same-model builds (experimental)",code(groups),donors)


def armor(words):
    return {label: ("Present" if key in g._protection(words) else "No separate part") if words else "Unknown"
            for key,label in (("glass","Resistant glass"),("body","Body armor"),("tyres","Run-flat tires"))}


def preset_info(option):
    model,preset = (int(k,16) for k in option.split(":"))
    recipe=g.standout.recipe(model,preset) or g.garage_source_builds.recipe(model,preset)
    words=recipe["parts"]
    groups=describe(tires(words))
    result={"Build":recipe["name"],**armor(words),**groups}
    if g.garage_source_builds.recipe(model,preset):
        result.update({"Source":"Explicit configuration · stock child layout", "Parts":len(words),"Registration item":"Present" if any(child[0]==g.REGISTRATION_ITEM for child in recipe["children"]) else "Absent","Tracker":"None"})
    if option==DEVILS_ROPE:
        result.update({"Plate":"FCMC","Vinyl":"Muscle Tattoo","Registration item":"Present"})
    return result
