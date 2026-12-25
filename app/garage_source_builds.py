"""Local explicit vehicle configurations, separate from compendium standouts."""
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
import re

import standout


@lru_cache(maxsize=1)
def rows():
    root=Path(__file__).parent
    records=json.loads((root/"garage-source-presets.json").read_text(encoding="utf8"))
    records+=json.loads((root/"garage-extra-source-presets.json").read_text(encoding="utf8"))
    result={}
    for row in records:
        key=(row["model"],row["preset"])
        if key in result or standout.recipe(*key):raise ValueError("Duplicate source configuration")
        result[key]=row
    return result


def label(row,model_name,number):
    name=row["name"]
    if not name:return f"Unnamed source configuration {number}"
    suffix=name.removeprefix(model_name+"_")
    suffix=re.sub(r"(?<=[a-z])(?=[0-9])"," ",suffix).replace("_"," ").title()
    for before,after in (("Gellhornracers","Gellhorn racers"),("Streetracers","Street racers"),("Mudclubracers","Mud Club racers"),("Lummoxraces","Lummox races"),("Base Spec","Base specification"),("Preset","Preset"),("Mis ","Mission "),("Excon ","Encounter ")):
        suffix=suffix.replace(before,after)
    return suffix


@lru_cache(maxsize=1)
def recipes():
    import garage_studio_engine as g
    result={};unnamed=defaultdict(int)
    for (model,preset),row in rows().items():
        meta=g.MODELS.get(model)
        if not meta or row["name"] and g.J(row["name"])!=preset:
            raise ValueError("Invalid source configuration identity")
        if row.get("children") is not None and tuple(map(tuple,row["children"]))!=tuple(g._vehicle_child_rows(model)):
            raise ValueError("Source child layout mismatch")
        if not row["name"]:unnamed[model]+=1
        recipe=dict(name=label(row,meta["name"],unnamed[model]),source="Explicit source configuration with stock child layout",
                    item=row["item"],spec=row["spec"],saved_preset=preset,parts=tuple(row["parts"]),children=tuple(g._vehicle_child_rows(model)))
        recipe["checksum"]=standout.checksum(model,preset,recipe)
        try:
            build=g._standout_build(model,preset,recipe)
            raw,crc=g._record_raw_bytes(build)
            if g.record_words(raw)!=recipe["parts"] or g._record_model(raw)!=model:
                raise g.fl.FeatureError("verify_failed")
        except g.fl.FeatureError:continue
        result[(model,preset)]=recipe
    return result


def recipe(model,preset):
    return recipes().get((model,preset))


def index(models,catalogue,reserved):
    """Only exact model labels, with engine-supported parking availability."""
    result=[]
    for (model,preset),recipe in recipes().items():
        row=rows()[(model,preset)];key=f"{model:08x}";value=key+f":{preset:08x}"
        meta=catalogue.get(key,{})
        reason=("Use existing restoration workflow" if value in reserved else "Model absent from garage catalogue" if not meta else
                "Model has no verified garage record" if meta.get("noRecord") else "Model has a crash warning" if meta.get("crashWarn") else
                "Edition unavailable" if meta.get("editionMissing") else "Model has no verified trunk layout" if meta.get("trunk") is None else
                "Model not verified for ordinary garage placement" if key not in models else "")
        result.append(dict(value=value,model=key,modelName=models.get(key) or row["vehicleLabel"] or "Unnamed model",
                           name=recipe["name"],available=not reason,reason=reason,parts=len(recipe["parts"]),
                           modelSet=bool(row.get("modelSetReference")),observed=bool(row.get("savedReference")),stockLayout=bool(row.get("stockLayout"))))
    return sorted(result,key=lambda r:(r["modelName"].casefold(),r["name"].casefold(),r["value"]))


@lru_cache(maxsize=1)
def direct_parts():
    return json.loads(Path(__file__).with_name("garage-source-parts.json").read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def base_set_options():
    return json.loads(Path(__file__).with_name("garage-base-set-options.json").read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def part_index():
    """Index compact modset members once by exact model and slot."""
    import featurelib as fl
    result=defaultdict(dict)
    for row in direct_parts():
        result[(f"{row['model']:08x}",row["slotName"])][f"{row['mod']:08x}"]=row
    data=base_set_options()
    for model,details in data["models"].items():
        for word in details["options"]:
            name,slot,item=data["options"][word]
            row=dict(model=int(model,16),spec=int(details["spec"],16),slot=fl.h(slot),slotName=slot,mod=int(word,16),
                     modName=name,item=int(item,16),itemName="vehiclemod_"+name,specConditions=details["conditions"],setOption=True)
            if word in result[(model,slot)]:raise ValueError("Duplicate base-set option")
            result[(model,slot)][word]=row
    return result


def part_options(model,slot):
    return part_index().get((model,slot),{})


def part_note(row):
    cond=row["specConditions"];required=len(cond["required"]);blocked=len(cond["blocked"])
    evidence="Exact shared base-spec modset choice" if row.get("setOption") else "Direct base-spec choice"
    if not required and not blocked:return evidence+"; no listed spec conditions."
    return f"{evidence}; {required} required ({'all' if cond['requireAll'] else 'any'}), {blocked} blocked condition IDs. In-game conditions unverified."
