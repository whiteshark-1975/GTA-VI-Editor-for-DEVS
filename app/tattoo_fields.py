"""Owner-scoped tattoo offers, saved states and exact engine edits."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import featurelib as fl
import money
import tattoos
import item_swatches


MODE="tattoo_edit"
SECTION=f"{money.SEC_INV:08x}"
PREFIX="/tattoo_edit/"
READ_ERRORS=(fl.FeatureError,money.SaveError,ValueError,TypeError,KeyError,IndexError)


@lru_cache(maxsize=1)
def labels():
    raw=json.loads(Path(__file__).with_name("tattoo-labels.json").read_text(encoding="utf8"))
    if set(raw)!={row['id'] for row in tattoos.OFFER.values()}:
        raise fl.FeatureError("tattoo_layout")
    return raw


def snapshot(data):
    try:
        save=fl.Save(data)
        if any(sum(e[0]==section for e in save.ents)!=1 for section in (money.SEC_INV,tattoos.LOOKS)):
            raise fl.FeatureError("tattoo_layout")
        observed=tattoos.read(data)
        if observed["problem"]:raise fl.FeatureError("tattoo_layout")
        expected=[hashlib.sha256(save.text(section)).hexdigest() for section in (money.SEC_INV,tattoos.LOOKS)]
        result={}
        for who,c in observed["characters"].items():
            details=dict(rows=[],expected=expected,lookKits=c.get("lookKits"),seenMost=observed["seenMost"],kitsMost=observed["kitsMost"])
            result[who]=details
            if c["problem"]:
                details["problem"]="This character’s tattoo inventory or appearance could not be verified."
                continue
            for o in observed["offer"]:
                if o["who"]!=who:continue
                ident=o["id"];name,zone=labels()[ident];saved=c["have"].get(ident)
                owned,worn=(saved or {}).get("owned",False),(saved or {}).get("worn",False)
                actions=[]
                if not (owned and worn):actions.append("add")
                if saved is not None:actions.append("remove")
                details["rows"].append(dict(id=ident,name=name,zone=zone,shopSwatch=item_swatches.get(ident),style=o["style"],retired=o["retired"],seen=o["seen"],
                    design=o["group"]+"/"+name if o["style"] else None,owned=owned,worn=worn,present=saved is not None,actions=actions))
            for i,(ident,saved) in enumerate(c["otherHave"].items(),1):
                name,zone=labels().get(ident,(saved.get("name") or f"Unlabelled saved tattoo {i}",""))
                details["rows"].append(dict(id=ident,name=name,zone=zone,shopSwatch=item_swatches.get(ident),style=None,retired=False,seen=False,design=None,
                    owned=saved["owned"],worn=saved["worn"],present=True,actions=["remove"],other=True))
            details["rows"].sort(key=lambda row:(row["name"].casefold(),row["style"] or "",row["id"]))
            details["owned"]=sum(r["owned"] for r in details["rows"])
            details["worn"]=sum(r["worn"] for r in details["rows"])
        return result
    except READ_ERRORS:
        return {who:dict(rows=[],problem="Saved tattoo records could not be verified.") for who in tattoos.WHO}


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();before,current=map(snapshot,(original,raw))
        chosen={"add":[],"remove":[]};desired={}
        for change in changes:
            key=change["path"].removeprefix(PREFIX)
            who,ident=key.split("/")
            if change["section"]!=SECTION or change["path"]!=PREFIX+key or who not in tattoos.WHO or key in desired:
                raise error("bad_value","Choose each character’s tattoo once.")
            value=change["value"]
            old=before[who];now=current[who]
            row=next((x for x in old["rows"] if x["id"]==ident),None)
            fresh=next((x for x in now["rows"] if x["id"]==ident),None)
            if not row or value not in row["actions"]:
                raise error("bad_value","Choose a verified tattoo action for this character.")
            if change["expected"]!=old["expected"] or old["expected"]!=now.get("expected") or fresh!=row:
                raise error("stale_field","Another edit changed the saved wardrobe or appearance. Review tattoos separately.")
            desired[key]=value;chosen[value].append(dict(owner=who,item=ident))
        effects=[]
        for who,c in before.items():
            rows=c["rows"]
            active={r["id"] for r in rows if r["present"] and desired.get(who+"/"+r["id"])!="remove"}
            additions={r["item"] for r in chosen["add"] if r["owner"]==who}
            for row in rows:
                if row["id"] not in additions or not row["design"]:continue
                if any(other["design"]==row["design"] and other["id"]!=row["id"] and other["id"] in active|additions for other in rows):
                    raise error("bad_request","Select one style per tattoo design. Remove the other style first.")
            if any(r["owner"]==who for r in chosen["add"]+chosen["remove"]):
                projected=c["worn"]+sum(not r["worn"] for r in rows if r["id"] in additions)-sum(r["worn"] and desired.get(who+"/"+r["id"])=="remove" for r in rows)
                kits=c["lookKits"]+projected-c["worn"]
                effects.append(f"{who.title()} · {c['worn']} → {projected} base-look tattoo kits · {c['lookKits']} → {kits} total base-look kits.")
                if projected>c["seenMost"] or kits>c["kitsMost"]:
                    effects.append(f"{who.title()} · Above the observed tattoo or look-kit counts; rendering is unverified.")
        built,log=tattoos.apply(raw,chosen)
        original_save,new_save=map(fl.Save,(raw,built))
        if any(a!=b for entry,a,b in zip(original_save.ents,original_save.secs,new_save.secs,strict=True) if entry[0] not in (money.SEC_INV,tattoos.LOOKS)):
            raise fl.FeatureError("verify_failed")
        stage._commit(built,SECTION,PREFIX,"Tattoo inventory and appearance",None,log)
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","Tattoo inventory and appearance could not be verified. Nothing applied.") from exc
