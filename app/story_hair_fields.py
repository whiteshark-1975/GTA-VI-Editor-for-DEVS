"""Lucia’s story hairstyles and explicit saved-look repair."""

import hashlib
import json

import featurelib as fl
import lookrepair
import money
import storyhair as hair


SECTION=f"{hair.LOOKS:08x}"
MODE="story_hair"
STYLE_PATH="/story_hair/lucia/style"
REPAIR_PATH="/story_hair/lucia/repair"
COLOUR_PATH="/story_hair/lucia/colour"
SHADE_SUFFIXES=("blue_000","brown_copper_000","black_jet_000","lilac_000","brown_ash_000","orange_000",
    "blonde_balayage_004","blonde_light_000","blonde_light_001","blonde_balayage_003","blonde_bleach_003",
    "blonde_balayage_000","blonde_balayage_002","blonde_light_002","blonde_bleach_004","blonde_balayage_001",
    "blonde_light_003","black_ombre_001","magenta_000","brown_highlights_001","brown_highlights_003","yellow_000",
    "brown_highlights_000","blonde_dark_000","pink_000","brown_dark_001","blonde_dark_002","brown_highlights_002",
    "brown_dark_000","blonde_bleach_005","blonde_light_004","blonde_dark_001","blonde_bleach_000","blonde_light_005",
    "blonde_bleach_001","blonde_bleach_002","lilac_001")
READ_ERRORS=(fl.FeatureError,money.SaveError,ValueError,TypeError,KeyError,IndexError)


def label(ident):
    return hair.name(ident) or "Unlabelled hair kit"


def shades():
    result={f"{hair.STORY_COLOUR:08x}":"Story dark"}
    for suffix in SHADE_SUFFIXES:
        ident=fl.h("groomcolor_s01_hair_"+suffix)
        if ident not in hair.hairdata.COLOURS or not hair.is_colour(ident):
            raise fl.FeatureError("hair_layout")
        result[f"{ident:08x}"]=hair.name(ident) or suffix.replace("_"," ").capitalize()
    return result


def snapshot(data):
    try:
        save=fl.Save(data)
        if sum(e[0]==hair.LOOKS for e in save.ents)!=1:
            raise fl.FeatureError("hair_layout")
        text=save.text(hair.LOOKS)
        result=hair.read(data)
        current=result["characters"][0]
        expected=hashlib.sha256(text).hexdigest()
        out=dict(current=current,styles=result["styles"],expected=expected,storyColour=result["storyColour"],rows=[],repair=[],shades=shades())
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
        out["shadeSources"]={key:"Exact game catalogue" if key!=out["storyColour"] else "Story colour" for key in out["shades"]}
        for row in out["rows"]:
            if row["colour"] and row["colour"] not in out["shades"]:
                out["shades"][row["colour"]]=row["colourName"]
                out["shadeSources"][row["colour"]]="Saved look"
        if not result["repair"]["problem"] and sum(e[0]==money.SEC_INV for e in save.ents)==1:
            changes=result["repair"]["lucia"]
            if any(row["action"]=="removed" for row in changes):
                out["repair"]=[dict(row,name=label(int(row["kit"],16))) for row in changes]
                out["repairExpected"]=[expected,hashlib.sha256(save.text(money.SEC_INV)).hexdigest()]
        return out
    except READ_ERRORS:
        return dict(problem="Lucia’s saved appearance could not be verified.")


def recolour(raw,targets):
    save=fl.Save(raw)
    before=save.text(hair.LOOKS)
    records=hair._hair(before,"lucia")
    eligible={f"{slot:08x}":(style,colour) for slot,style,colour in records if style and colour}
    if len(eligible)!=sum(bool(style and colour) for _,style,colour in records) or not targets.keys()<=eligible.keys():
        raise fl.FeatureError("hair_layout")
    updated=bytearray(before)
    positions=[]
    offered=set(shades())|{f"{colour[0]:08x}" for _,colour in eligible.values()}
    for record,target in targets.items():
        _,(old,pos)=eligible[record]
        new=int(target,16)
        if target not in offered or not hair.is_colour(old) or not hair.is_colour(new) or updated[pos:pos+8]!=b"%08x"%old:
            raise fl.FeatureError("hair_layout")
        if old!=new:
            updated[pos:pos+8]=b"%08x"%new
            positions.append(pos)
    after=bytes(updated)
    if len(after)!=len(before):raise fl.FeatureError("verify_failed")
    start=0
    for pos in sorted(positions)+[len(before)]:
        if before[start:pos]!=after[start:pos]:raise fl.FeatureError("verify_failed")
        start=pos+8
    json.loads(after)
    expected=[(slot,style,(int(targets[f"{slot:08x}"],16),colour[1]) if f"{slot:08x}" in targets else colour) for slot,style,colour in records]
    if hair._hair(after,"lucia")!=expected:raise fl.FeatureError("verify_failed")
    save.set_text(hair.LOOKS,after)
    built=save.build()
    if fl.Save(built).secs!=save.secs:raise fl.FeatureError("verify_failed")
    return built,len(positions)


def apply(stage,original,changes,error):
    if not changes:
        return []
    try:
        raw=stage.working_path.read_bytes()
        old,current=map(snapshot,(original,raw))
        if old.get("problem") or current.get("problem"):
            raise error("not_editable","Review Lucia’s saved looks again.")
        chosen={}
        colours={}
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
            elif path==COLOUR_PATH:
                value=change["value"]
                eligible={row["record"] for row in old["rows"] if row["colour"]}
                if not isinstance(value,dict) or not value or not value.keys()<=eligible or any(type(shade) is not str or shade not in old["shades"] for shade in value.values()):
                    raise error("bad_value","Choose verified saved looks and catalogue shades.")
                if change["expected"]!=old["expected"] or old["expected"]!=current["expected"]:
                    raise error("stale_field","Review the saved hair colours again.")
                colours=value
            else:
                raise error("bad_value","Unknown appearance action.")
        if chosen.get("repair") and "style" in chosen and any(row["action"]=="base" for row in old["repair"]):
            raise error("bad_request","Apply the appearance repair before changing the hairstyle because it changes the hair state.")
        effects=[]
        if colours:
            if chosen:
                raise error("bad_request","Apply the independent recolour separately from hairstyle or repair changes.")
            built,count=recolour(raw,colours)
            if count:
                stage._commit(built,SECTION,COLOUR_PATH,"Lucia’s saved hair colours",None,count)
            return [f"Lucia · {count} saved hair colours changed · All saved hairstyle kits preserved."]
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
