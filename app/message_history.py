"""Observed status choices for saved text-message IDs."""
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

import featurelib as fl

MODE="message_history"
SEC=0xd78473bf
SECTION=f"{SEC:08x}"
PATH=("$0x24d043f2","$0xd78473bf","$0x45a134ec","$0x2c453141")
ID="$0x9525e813"
STATUS="$0x943db143"
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


@lru_cache(maxsize=1)
def catalog():
    return json.loads(Path(__file__).with_name("message-history.json").read_text(encoding="utf8"))


def records(save):
    if sum(e[0]==SEC for e in save.ents)!=1:
        raise fl.FeatureError("layout_changed")
    text=save.text(SEC)
    start,_=fl.walk(text,*PATH)
    items=[]
    for index,(left,_) in enumerate(fl.elements(text,start)):
        spans={k:(a,b) for k,a,b in fl.members(text,left)}
        if len(spans)!=len(fl.members(text,left)) or not {ID,STATUS}<=spans.keys():
            raise fl.FeatureError("layout_changed")
        a,b=spans[ID];ident=json.loads(text[a:b])
        a,b=spans[STATUS];value=json.loads(text[a:b])
        if type(ident) is not int or not -(1<<31)<=ident<(1<<31) or type(value) is not int or not 0<=value<=fl.M32:
            raise fl.FeatureError("layout_changed")
        if ident:
            items.append(dict(id=f"{ident&fl.M32:08x}",index=index,value=value,span=(a,b)))
    return items


def snapshot(save):
    try:
        items=records(save)
        counts=Counter(r["id"] for r in items)
        result=[]
        for r in items:
            key=r["id"];value=r["value"];entry=catalog().get(key,{})
            label=entry.get("label") or "Unlabelled message"
            states=sorted(set(entry.get("states",[]))|{value})
            options={str(n):f"State {i+1}" if n in entry.get("states",[]) else "Saved state"
                     for i,n in enumerate(states)}
            row=dict(id=key,index=r["index"],label=label,value=value,state=options[str(value)],states=len(states))
            if counts[key]==1 and len(entry.get("states",[]))>1:
                row["control"]=dict(mode=MODE,section=SECTION,path=f"/{MODE}/{key}",
                                    type="integer",label="Message status",recordName=label,
                                    value=value,expected=[r["index"],value],options=options)
            result.append(row)
        return dict(rows=result)
    except READ_ERRORS:
        return dict(rows=[],problem="Saved message history could not be verified.")


def check_conflicts(changes,error):
    if any(c.get("mode")!=MODE and str(c.get("section","")).lower().removeprefix("0x")==SECTION for c in changes):
        raise error("bad_request","Review message statuses separately from other text-message section changes.")


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes())
        def controls(data):
            return {r["control"]["path"]:r["control"] for r in data["rows"] if "control" in r}
        before=controls(snapshot(fl.Save(original)));current=controls(snapshot(save))
        items={r["index"]:r for r in records(save)}
        patches=[];effects=[];seen=set()
        for c in changes:
            path=c["path"];control=before.get(path)
            if not control or control!=current.get(path) or c["section"]!=SECTION or c["expected"]!=control["expected"]:
                raise error("stale_field","Review the saved message status again.")
            index,old=control["expected"];value=c["value"];r=items[index]
            if path in seen or type(value) is not int or value==old or value not in catalog()[r["id"]]["states"]:
                raise error("bad_value","Choose a different observed status for each message.")
            seen.add(path);left,right=r["span"]
            patches.append((left,right,str(value).encode("ascii")))
            effects.append(control["recordName"]+" · "+control["options"][str(value)])
        text=save.text(SEC)
        for left,right,value in sorted(patches,reverse=True):
            text=fl.splice(text,left,right,value)
        save.set_text(SEC,text)
        built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs:raise fl.FeatureError("verify_failed")
        stage._commit(built,SECTION,"/message_history","Message statuses",None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","Saved message statuses could not be verified. No changes applied.") from exc
