"""Lucia’s story hairstyles and explicit saved-look repair."""

import hashlib

import featurelib as fl
import lookrepair
import money
import storyhair as hair


SECTION=f"{hair.LOOKS:08x}"
MODE="story_hair"
STYLE_PATH="/story_hair/lucia/style"
REPAIR_PATH="/story_hair/lucia/repair"
READ_ERRORS=(fl.FeatureError,money.SaveError,ValueError,TypeError,KeyError,IndexError)


def label(ident):
    return hair.name(ident) or "Unlabelled hair kit"


def snapshot(data):
    try:
        save=fl.Save(data)
        if sum(e[0]==hair.LOOKS for e in save.ents)!=1:
            raise fl.FeatureError("hair_layout")
        text=save.text(hair.LOOKS)
        result=hair.read(data)
        current=result["characters"][0]
        expected=hashlib.sha256(text).hexdigest()
        out=dict(current=current,styles=result["styles"],expected=expected,storyColour=result["storyColour"],rows=[],repair=[])
        if not current["problem"]:
            notes={}
            records=hair._hair(text,"lucia",notes)
            two=dict(notes.get("twoColours",[]))
            for slot,style,colour in records:
                if style:
                    number=1+sum(row["name"]!="Base look" for row in out["rows"])
                    out["rows"].append(dict(record=f"{slot:08x}",name="Base look" if slot==hair.BASE_RECORD else f"Story look {number}",
                        style=f"{style[0]:08x}",styleName=label(style[0]),colour=f"{colour[0]:08x}" if colour else None,
                        colourName=label(colour[0]) if colour else " / ".join(label(ident) for ident in two.get(slot,[])) or "Colour preserved"))
        if not result["repair"]["problem"] and sum(e[0]==money.SEC_INV for e in save.ents)==1:
            changes=result["repair"]["lucia"]
            if any(row["action"]=="removed" for row in changes):
                out["repair"]=[dict(row,name=label(int(row["kit"],16))) for row in changes]
                out["repairExpected"]=[expected,hashlib.sha256(save.text(money.SEC_INV)).hexdigest()]
        return out
    except READ_ERRORS:
        return dict(problem="Lucia’s saved appearance could not be verified.")


def apply(stage,original,changes,error):
    if not changes:
        return []
    try:
        raw=stage.working_path.read_bytes()
        old,current=map(snapshot,(original,raw))
        if old.get("problem") or current.get("problem"):
            raise error("not_editable","Review Lucia’s saved looks again.")
        chosen={}
        seen=set()
        for change in changes:
            path=change["path"]
            if change["section"]!=SECTION or path in seen:
                raise error("bad_value","Choose each appearance action once.")
            seen.add(path)
            if path==STYLE_PATH:
                value=change["value"]
                if (not isinstance(value,dict) or set(value)!={"style","colour"} or value["style"] not in {row["id"] for row in old["styles"]}
                        or value["colour"] not in hair.COLOURS or old["current"]["problem"]):
                    raise error("bad_value","Choose a verified story style and colour option.")
                if change["expected"]!=old["expected"] or old["expected"]!=current["expected"]:
                    raise error("stale_field","Another change affected Lucia’s saved appearance. Review separately.")
                chosen.update(value)
            elif path==REPAIR_PATH:
                if change["value"] is not True or not old["repair"]:
                    raise error("bad_value","No verified stray piercing repair is available.")
                if change["expected"]!=old.get("repairExpected") or old.get("repairExpected")!=current.get("repairExpected"):
                    raise error("stale_field","The saved appearance or wardrobe changed. Review the repair again.")
                chosen["repair"]=True
            else:
                raise error("bad_value","Unknown appearance action.")
        if chosen.get("repair") and "style" in chosen and any(row["action"]=="base" for row in old["repair"]):
            raise error("bad_request","Apply the appearance repair before changing the hairstyle because it changes the hair state.")
        effects=[]
        if "style" in chosen:
            plan=hair.preview(raw,{"lucia":{k:chosen[k] for k in ("style","colour")}})["lucia"]
            styles=sum(hair.is_style(int(a,16)) for a,_ in plan["changes"])
            colours=sum(hair.is_colour(int(a,16)) for a,_ in plan["changes"])
            effects.append(f"Lucia · {plan['records']} eligible looks · {styles} style changes · {colours} colour changes.")
        if chosen.get("repair"):
            removed=sum(row["action"]=="removed" for row in old["repair"])
            reset=sum(row["action"]=="base" for row in old["repair"])
            effects.append(f"Lucia look repair · {removed} piercing kits removed · {reset} hairstyle states restored.")
        built,log=hair.apply(raw,{"lucia":chosen})
        if built!=raw:
            before,after=map(fl.Save,(raw,built))
            if any(a!=b for entry,a,b in zip(before.ents,before.secs,after.secs,strict=True) if entry[0]!=hair.LOOKS):
                raise fl.FeatureError("verify_failed")
            stage._commit(built,SECTION,"/story_hair/lucia","Lucia’s saved appearance",None,log)
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","The saved hairstyle change could not be verified. Nothing applied.") from exc
