"""Observed paired character schedule IDs, independent of story progress."""
import hashlib
import json

import featurelib as fl
import heistprep
from ambient_interactions import _unique

SEC=0xf74954e3
SECTION=f"{SEC:08x}"
MODE="character_schedule"
PATH="/character_schedule/pair"
ARRAY=("$0x24d043f2","$0xf74954e3","$0x45a134ec","$0xbffc3ef4")
CHARACTER="$0x66434d1d"
SCHEDULE="$0x65b74cd1"
OWNERS={"072b3ff4":"Jason","d058819f":"Lucia"}
PAIRS={
    "chapter2":("e24c25ba","cbaf94d6","Chapter 2 · Motel"),
    "chapter4":("414de992","95ae6302","Chapter 4"),
    "chapter5":("8086679a","87a5c6f1","Chapter 5"),
}
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


def inspect(save):
    if sum(e[0]==SEC for e in save.ents)!=1:raise fl.FeatureError("layout_changed")
    text=save.text(SEC);json.loads(text,object_pairs_hook=_unique)
    start,_=fl.walk(text,*ARRAY);records={}
    for left,_ in fl.elements(text,start):
        ident,_=fl.member(text,left,CHARACTER)
        owner=f"{heistprep._id(text,ident):08x}"
        if owner in records:raise fl.FeatureError("layout_changed")
        val,_=fl.member(text,left,SCHEDULE);a,b=fl.member(text,val,"$data")
        schedule=f"{heistprep._id(text,val):08x}"
        if text[a:b]!=f'"0x{schedule}"'.encode("ascii"):raise fl.FeatureError("layout_changed")
        records[owner]=(schedule,(a,b))
    return text,records


def snapshot(save):
    try:
        text,records=inspect(save)
        known={j:"Jason · "+label for j,_,label in PAIRS.values()}|{l:"Lucia · "+label for _,l,label in PAIRS.values()}
        known["744d93d6"]="Lucia · Chapter 1 prison"
        result=dict(rows=[dict(name=name,record=known.get(records[key][0],"Unrecognised schedule") if key in records else "No saved row")
                          for key,name in OWNERS.items()],unknown=len(records.keys()-OWNERS.keys()))
        pair=tuple(records[key][0] if key in records else None for key in OWNERS)
        selected=next((k for k,v in PAIRS.items() if pair==v[:2]),None)
        if selected:
            result["control"]=dict(mode=MODE,section=SECTION,path=PATH,type="string",
                                   label="Saved schedule pair",recordName="Character schedules",value=selected,
                                   expected=[hashlib.sha256(text).hexdigest(),selected],
                                   options={k:v[2] for k,v in PAIRS.items()})
        return result
    except READ_ERRORS:return dict(rows=[],problem="Saved character schedules could not be verified.")


def check_conflicts(changes,error):
    if any(c.get("mode")!=MODE and str(c.get("section","")).lower().removeprefix("0x")==SECTION for c in changes):
        raise error("bad_request","Review schedule edits separately from raw schedule changes.")


def apply(stage,original,changes,error):
    try:
        if len(changes)!=1:raise error("bad_value","Choose one schedule pair.")
        c=changes[0];save=fl.Save(stage.working_path.read_bytes())
        before=snapshot(fl.Save(original)).get("control");now=snapshot(save).get("control")
        if not before or before!=now or c["section"]!=SECTION or c["path"]!=PATH or c["expected"]!=before["expected"]:
            raise error("stale_field","Review saved schedules again.")
        value=c["value"]
        if type(value) is not str or value not in PAIRS or value==before["value"]:
            raise error("bad_value","Choose a different observed schedule pair.")
        text,records=inspect(save);patches=[]
        for key,new in zip(OWNERS,PAIRS[value][:2]):
            _,(a,b)=records[key];patches.append((a,b,f'"0x{new}"'.encode("ascii")))
        for a,b,v in sorted(patches,reverse=True):text=fl.splice(text,a,b,v)
        save.set_text(SEC,text);built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs or snapshot(parsed).get("control",{}).get("value")!=value:
            raise fl.FeatureError("verify_failed")
        effects=["Character schedules · "+PAIRS[value][2]]
        stage._commit(built,SECTION,PATH,"Character schedules",None,effects)
        return effects
    except READ_ERRORS:raise error("not_editable","Saved character schedules could not be verified.")
