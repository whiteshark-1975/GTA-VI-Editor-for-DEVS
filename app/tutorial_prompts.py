"""Observed tutorial membership and paired escalation records."""
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

import featurelib as fl
import heistprep
from ambient_interactions import _unique

SEC=0xf0e30b1d
SECTION=f"{SEC:08x}"
MODE="tutorial_prompt"
PREFIX="/tutorial_prompt/"
PATH=("$0x24d043f2","$0xf0e30b1d","$0x45a134ec")
ITEM="$0xe30a73b2"
ESC_ID="$0xea9ac82e"
LEVEL="$0xff72c0fd"
GROUPS={"unlocked":"$0xf97544d0","exhausted":"$0x1ebcf9c3","level":"$0xf5f9b274"}
# Encode an observed exhausted flag and escalation level together.
PAIRS={"49dfa864":(1,2,103),"90ee7a69":(1,103),"58d2e942":(1,103),
       "3a8ae65c":(102,),"b8674e58":(103,),"787e12da":(2,)}
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


@lru_cache(maxsize=1)
def catalog():
    return json.loads(Path(__file__).with_name("tutorial-catalog.json").read_text(encoding="utf8"))


def inspect(save):
    if sum(e[0]==SEC for e in save.ents)!=1:raise fl.FeatureError("layout_changed")
    text=save.text(SEC);json.loads(text,object_pairs_hook=_unique)
    outer,_=fl.walk(text,*PATH);arrays={}
    for group,column in GROUPS.items():
        start,end=fl.member(text,outer,column);records=[]
        for left,right in fl.elements(text,start):
            members={name:(a,b) for name,a,b in fl.members(text,left)}
            idkey=ESC_ID if group=="level" else ITEM
            if set(members)!=({idkey,LEVEL} if group=="level" else {idkey}):
                raise fl.FeatureError("layout_changed")
            ident=heistprep._id(text,members[idkey][0]);value=None
            if group=="level":
                a,b=members[LEVEL];value=json.loads(text[a:b])
                if type(value) is not int or not 0<=value<=fl.M32:raise fl.FeatureError("layout_changed")
            records.append((f"{ident:08x}",text[left:right],value))
        if len({r[0] for r in records})!=len(records):raise fl.FeatureError("layout_changed")
        arrays[group]=(start,end,records)
    return text,arrays


def pair_label(code):
    return ("Exhausted" if code>=100 else "Available for prompt")+" · Level "+str(code%100)


def snapshot(save):
    try:
        text,arrays=inspect(save);revision=hashlib.sha256(text).hexdigest()
        memberships={g:{r[0]:r[2] for r in records} for g,(_,_,records) in arrays.items()}
        rows=[]
        for key,entry in catalog().items():
            name=re.sub(r"(?<=[a-z0-9])(?=[A-Z])"," ",entry["name"]) or "Unnamed tutorial"
            unlocked=key in memberships["unlocked"];exhausted=key in memberships["exhausted"]
            level=memberships["level"].get(key)
            row=dict(name=name,text=entry["text"],unlocked=unlocked,exhausted=exhausted,level=level,controls={})
            def control(group,value,kind,options=None):
                item=dict(mode=MODE,section=SECTION,path=PREFIX+group+"/"+key,type=kind,
                          value=value,expected=[revision,value],recordName=name,
                          label={"unlocked":"Tutorial unlocked","exhausted":"Tutorial exhausted","level":"Tutorial escalation"}[group])
                if options:item["options"]=options
                row["controls"][group]=item
            if key in PAIRS:
                # Only expose observed paired states for an existing escalation row.
                if level is not None and not unlocked and level<100:
                    value=level+(100 if exhausted else 0)
                    options={str(c):pair_label(c) for c in sorted(set(PAIRS[key])|{value})}
                    if len(PAIRS[key])>1:control("level",value,"integer",options)
                row["paired"]=True
            else:
                for group,value in (("unlocked",unlocked),("exhausted",exhausted)):
                    if entry[group] or value:control(group,value,"boolean")
            rows.append(row)
        unknown=sum(r[0] not in catalog() and r[0]!="00000000" for _,_,records in arrays.values() for r in records)
        return dict(rows=rows,unknown=unknown)
    except READ_ERRORS:
        return dict(rows=[],problem="Saved tutorial prompts could not be verified.")


def check_conflicts(changes,error):
    if any(c.get("mode")!=MODE and str(c.get("section","")).lower().removeprefix("0x")==SECTION for c in changes):
        raise error("bad_request","Review tutorial prompts separately from raw tutorial edits.")


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes());text,arrays=inspect(save)
        old,_=inspect(fl.Save(original))
        if text!=old:raise error("stale_field","Review saved tutorial prompts again.")
        offered={c["path"]:c for row in snapshot(save)["rows"] for c in row["controls"].values()}
        chosen={g:{} for g in GROUPS};effects=[];seen=set()
        for c in changes:
            path=c["path"];item=offered.get(path)
            if not item or c["section"]!=SECTION or c["expected"]!=item["expected"]:raise error("stale_field","Review saved tutorial prompts again.")
            group,key=path.removeprefix(PREFIX).split("/");value=c["value"]
            if path in seen or type(value) is not type(item["value"]) or value==item["value"]:
                raise error("bad_value","Choose each changed prompt once.")
            seen.add(path)
            if group=="level":
                if value not in PAIRS[key]:raise error("bad_value","Choose an observed escalation pair.")
                chosen["level"][key]=value%100;chosen["exhausted"][key]=value>=100
            else:chosen[group][key]=value
            effects.append(item["recordName"]+" · "+item["label"])
        patches=[];expected={}
        for group,(start,end,records) in arrays.items():
            updates=chosen[group];ids={r[0] for r in records}
            output=[]
            for key,token,level in records:
                if group=="level" and key in updates and level!=updates[key]:
                    a,b=fl.member(token,0,LEVEL)
                    token=fl.splice(token,a,b,str(updates[key]).encode("ascii"));level=updates[key]
                if group=="level" or updates.get(key,True):output.append((key,token,level))
            if group!="level":
                for key,value in updates.items():
                    if value and key not in ids:
                        token=b'{"%s":{"$data":"0x%s"}}'%(ITEM.encode(),key.encode())
                        output.append((key,token,None))
            expected[group]=output
            if output!=records:
                if not output:raise error("not_editable","Keep one recorded tutorial in this list. Empty-list encoding is unverified.")
                patches.append((start,end,b"["+b",".join(r[1] for r in output)+b"]"))
        for a,b,v in sorted(patches,reverse=True):text=fl.splice(text,a,b,v)
        save.set_text(SEC,text);built=save.build();parsed=fl.Save(built);checked,after=inspect(parsed)
        if parsed.secs!=save.secs or checked!=text or any(after[g][2]!=expected[g] for g in GROUPS):
            raise fl.FeatureError("verify_failed")
        stage._commit(built,SECTION,PREFIX,"Tutorial prompts",None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","Saved tutorial records could not be verified.") from exc
