"""Saved encounter expiry resets, preserving family identities and engagement."""

import json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import encounters
import featurelib as fl
import heistprep


MODE="encounter_expiry"
SECTION=f"{encounters.SEC:08x}"
PREFIX="/encounter_expiry/"
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


@lru_cache(maxsize=1)
def labels():
    result=json.loads(Path(__file__).with_name("encounter-family-labels.json").read_text(encoding="utf8"))
    if any(f"{fl.h(script):08x}"!=key for key,(script,_) in result.items()):
        raise fl.FeatureError("layout_changed")
    return result


def snapshot(save):
    try:
        if sum(e[0]==encounters.SEC for e in save.ents)!=1:
            raise fl.FeatureError("layout_changed")
        text=save.text(encounters.SEC)
        _,names,expires,var,cat,eng=encounters._table(text)
        family={};rows=[];unknown=0
        for i,(ident,expiry,variation,category) in enumerate(zip(names,expires,var,cat,strict=True)):
            key=f"{ident:08x}"
            if key not in family:
                known=labels().get(key)
                if known:
                    script,name=known;kind="Switch scene" if script.startswith("switchscene") else "Named encounter"
                else:
                    unknown+=1;name=f"Unlabelled encounter {unknown}";kind="Family name unresolved"
                family[key]=dict(name=name,kind=kind,records=0,engagement=eng.get(ident))
            group=family[key];group["records"]+=1
            row=dict(key=key,index=i,variation=variation,category=category,expiry=expiry,state=encounters._state(expiry))
            if expiry:
                row["control"]=dict(section=SECTION,path=PREFIX+str(i),mode=MODE,label="Reset expiry",recordName=group["name"],
                    value=False,type="boolean",expected=[ident,variation,category,expiry])
            rows.append(row)
        return dict(families=family,rows=rows)
    except READ_ERRORS:
        return dict(rows=[],families={},problem="Saved street encounter cooldowns could not be verified.")


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();save=fl.Save(raw)
        before,current=(snapshot(s) for s in (fl.Save(original),save))
        old_fields={r["control"]["path"]:r["control"] for r in before["rows"] if "control" in r}
        current_fields={r["control"]["path"]:r["control"] for r in current["rows"] if "control" in r}
        selected=set()
        for c in changes:
            path=c["path"];old=old_fields.get(path)
            if c["section"]!=SECTION or c["value"] is not True or not old or type(c["expected"]) is not list or any(type(v) is not int for v in c["expected"]) or old["expected"]!=c["expected"]:
                raise error("stale_field","Review the saved encounter cooldown again.")
            index=int(path.removeprefix(PREFIX))
            if index in selected or old!=current_fields.get(path):
                raise error("bad_request","Choose each cooldown once. Another edit may have changed the record.")
            selected.add(index)
        text=save.text(encounters.SEC)
        es,names,expires,var,cat,eng=encounters._table(text)
        updated=text
        for index in sorted(selected,reverse=True):
            updated=fl.typed_set(updated,es,index,str(expires[index]).encode("ascii"),b"0")
        _,new_names,new_exp,new_var,new_cat,new_eng=encounters._table(updated)
        expected=[0 if i in selected else value for i,value in enumerate(expires)]
        doc=json.loads(text);doc[fl.CODE][fl.key(encounters.SEC)][encounters.K_FC][encounters.K_EXPIRE]["$data"]=expected
        if (new_names,new_exp,new_var,new_cat,new_eng)!=(names,expected,var,cat,eng) or json.loads(updated)!=doc:
            raise fl.FeatureError("verify_failed")
        save.set_text(encounters.SEC,updated);built=save.build()
        heistprep._others_unchanged(raw,built,encounters.SEC,updated)
        stage._commit(built,SECTION,PREFIX,"Street encounter cooldowns",len(selected),0)
        return [f"Street encounter cooldowns · {len(selected)} records reset to zero · Engagement and group cooldowns preserved."]
    except READ_ERRORS as exc:
        raise error("not_editable","Saved encounter cooldowns could not be verified. Nothing applied.") from exc
