"""Exact saved look shape options, including individually observed donor targets."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path

import charlooks
import featurelib as fl

MODE="body_shape"
SEC=charlooks.LOOKS
SECTION=f"{SEC:08x}"
LOOKS={"3db5f65a":"Base character look","2750d0b2":"Intimacy look",
       "13cbed55":"Endgame look","a714bf1a":"Shower look","9d26590d":"Preferred worn look"}
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


@lru_cache(maxsize=1)
def catalog():
    groups=json.loads(Path(__file__).with_name("body-shape-groups.json").read_text(encoding="utf8"))
    return groups


def inspect(save,who):
    if sum(e[0]==SEC for e in save.ents)!=1:raise fl.FeatureError("looks_layout")
    text=save.text(SEC);out={}
    entry=charlooks._entry(text,who)
    identities=[]
    for left,_ in fl.elements(text,entry[charlooks.K_SAVED][0]):
        members={name:(a,b) for name,a,b in fl.members(text,left)}
        a,b=members.get("$key",(0,0))
        identities.append(text[a:b])
    for slot,span,kits in charlooks.records(text,who):
        key=f"{slot:08x}"
        if key in out:raise fl.FeatureError("looks_layout")
        if key in LOOKS and identities.count(f'"0x{key}"'.encode("ascii"))==1:out[key]=(span,kits)
    if who=="lucia":
        worn=charlooks.worn_state(text,who)
        shape_ids={o["id"] for g in catalog() for o in g["options"]}
        if (identities.count(b'"0x9d26590d"')==1 and worn["kits"] and worn["kits"][1] is not None and worn["cache"]
                and len(worn["ptr"])==2 and not any(b"0x"+key.encode() in entry for key in shape_ids for entry in worn["cache"][1])):
            out["9d26590d"]=worn["kits"]
    return text,out


def snapshot(save,who):
    try:
        text,looks=inspect(save,who);revision=hashlib.sha256(text).hexdigest();result=[]
        for look,label in LOOKS.items():
            if look not in looks:continue
            _,kits=looks[look];rows=[]
            if kits is None:
                result.append(dict(name=label,rows=[],problem="Saved look layout unavailable."));continue
            for group in catalog():
                if group["owner"] and group["owner"]!=who:continue
                if look=="9d26590d" and not group["owner"]:continue
                options={o["id"]:o["label"] for o in group["options"]}
                existing=[(k,s) for k,s in kits if k in options]
                evidenced=any(r["owner"]==who and r["slot"]==look for r in group["observedTargets"])
                donor=bool(group["genericDonorOnly"] and evidenced and who=="lucia")
                if group["owner"] and (not existing or not evidenced):continue
                if not group["owner"] and not existing and not donor:continue
                row=dict(label=group["label"],donor=donor)
                if len(existing)>1 or existing and existing[0][1]!=charlooks.BASE:
                    row["problem"]="Multiple or unsupported shape rows preserved."
                else:
                    active=existing[0][0] if existing else "none"
                    # Generic rows can be removed or created only on the exact
                    # owner/look pair seen in the modified donor.
                    choices={"none":"No explicit shape override",**options} if donor else options
                    row["control"]=dict(mode=MODE,section=SECTION,path=f"/body_shape/{who}/{look}/{group['category']}",
                                        type="string",label=group["label"],recordName=f"{who.title()} · {label} · {group['label']}",
                                        value=active,expected=[revision,active],options=choices)
                rows.append(row)
            if rows:result.append(dict(name=label,rows=rows))
        return dict(looks=result)
    except READ_ERRORS:return dict(looks=[],problem="Saved shape records could not be verified.")


def check_conflicts(changes,error):
    if any(c.get("mode")!=MODE and (c.get("mode")=="wardrobe" or str(c.get("section","")).lower().removeprefix("0x")==SECTION) for c in changes):
        raise error("bad_request","Apply shape changes separately from wardrobe or overlapping appearance edits.")


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes());old=fl.Save(original)
        def controls(s):
            return {r["control"]["path"]:r["control"] for who in charlooks.WHO for g in snapshot(s,who)["looks"] for r in g["rows"] if "control" in r}
        before,now=controls(old),controls(save);chosen={};seen=set();effects=[]
        groups={(who,g["category"]):g for who in charlooks.WHO for g in catalog() if not g["owner"] or g["owner"]==who}
        for c in changes:
            path=c["path"];item=before.get(path);value=c["value"]
            if not item or item!=now.get(path) or c["section"]!=SECTION or c["expected"]!=item["expected"]:
                raise error("stale_field","Review saved shape choices again.")
            if path in seen or type(value) is not str or value not in item["options"] or value==item["value"]:
                raise error("bad_value","Choose a different verified shape value once.")
            seen.add(path);_,who,look,key=path.removeprefix("/").split("/")
            chosen.setdefault((who,look),{})[key]=value
            effects.append(item["recordName"]+" · "+item["options"][value])
        text=save.text(SEC);patches=[]
        for (who,look),values in chosen.items():
            _,records=inspect(save,who);(start,end),kits=records[look]
            remaining=list(kits)
            for key,value in values.items():
                ids={o["id"] for o in groups[who,key]["options"]}
                hits=[i for i,(ident,_) in enumerate(remaining) if ident in ids]
                if len(hits)>1:raise fl.FeatureError("looks_layout")
                row=(value,charlooks.BASE)
                if hits:
                    if value=="none":remaining.pop(hits[0])
                    else:remaining[hits[0]]=row
                elif value!="none":remaining.append(row)
            if text[start:end]!=charlooks._text(kits):raise fl.FeatureError("looks_layout")
            patches.append((start,end,charlooks._text(remaining)))
        for a,b,v in sorted(patches,reverse=True):text=fl.splice(text,a,b,v)
        save.set_text(SEC,text);built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs:raise fl.FeatureError("verify_failed")
        after=controls(parsed)
        if any(after.get(c["path"],{}).get("value")!=c["value"] for c in changes):
            raise fl.FeatureError("verify_failed")
        stage._commit(built,SECTION,"/body_shape","Body shape",None,effects)
        return effects
    except READ_ERRORS:raise error("not_editable","Saved body shape could not be verified.")
