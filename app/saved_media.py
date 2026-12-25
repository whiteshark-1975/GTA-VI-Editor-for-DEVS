"""Editable saved podcast playback and media display settings."""
import hashlib
import json
import math
from collections import Counter

import featurelib as fl
from ambient_interactions import _unique

MODE="saved_media"
PODCAST=0x658093ff
DISPLAY=0xf7b54200
ARRAYS={PODCAST:"$0x9a9d09df",DISPLAY:"$0xf717d168"}
SERIES={
    "4229204a":("Drunk Kings",["6478a208","8b857015","41c6dc99","2f13b733","634e9fb4"]),
    "8ed8dc4e":("Final Act",["89b9a10b","5c7cc68e","f647fa26","c90e1fb3"]),
    "01d91b6e":("The Sniper of La Perle",["f86c6b86"]),
    "52f89b7a":("Fuck, Marry, Murder",["4ab68b88","5824a664","666e42f7","b1e9d9ed","a2203a5a","4cf79006"]),
    "e7c61ca5":("The Safe Trap",["10162c39","e1d74fbc","f34f72ac"]),
    "167d345f":("Vice City True Stories",["edbd5cf7"]),
}
P_FIELDS={"series":"$0x39bbe5fc","episode":"$0x5e7c8566","finished":"$0x9c73280e",
          "elapsed":"$0xe93eb781","progress":"$0x573fa704","duration":"$0xc4376d2a",
          "lastEpisode":"$0xb317dde4","lastSeries":"$0xbaec6a90"}
D_FIELDS={"entity":"$0x2f0fb0ec","channel":"$0xb551b4f5","power":"$0xdab2b616","volume":"$0xa8b499c2"}
CHANNELS={"0x63b37718":"Weazel","0xa915df65":"Visit Leonida","0x82667188":"Megamundo","0xe1938287":"Y Hotel"}
DISPLAYS=("694f4062-12e1-288b-0000-0000bad249e6","e6fc884c-b151-d201-0000-0000bad249e6",
          "70d2cc56-6d9a-eae9-0000-000005e21d32","0929a1d5-fa94-b9d0-0000-000056e4beae",
          "45fa4e6d-015f-9d3f-0000-0000fcbb65d0","0b5c4a63-96df-0df2-0000-0000c20ba6fc")
VOLUMES=(-24,-18,-12,-6)
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


def inspect(save,sec):
    if sum(e[0]==sec for e in save.ents)!=1:raise fl.FeatureError("layout_changed")
    text=save.text(sec);json.loads(text,object_pairs_hook=_unique)
    start,_=fl.walk(text,"$0x24d043f2",fl.key(sec),"$0x45a134ec",ARRAYS[sec])
    fields=P_FIELDS if sec==PODCAST else D_FIELDS;rows=[]
    for left,_ in fl.elements(text,start):
        members={k:(a,b) for k,a,b in fl.members(text,left)}
        values={};spans={}
        for field,key in fields.items():
            a,b=members[key];value=json.loads(text[a:b])
            if field in ("entity","channel"):
                if list(value)!=["$data"] or type(value["$data"]) is not str:raise fl.FeatureError("layout_changed")
                a,b=fl.member(text,a,"$data");value=value["$data"]
            elif field in ("series","episode"):
                if type(value) is not int or not -(1<<31)<=value<(1<<31):raise fl.FeatureError("layout_changed")
                value=f"{value&fl.M32:08x}"
            elif field in ("finished","lastEpisode","lastSeries","power"):
                if type(value) is not bool:raise fl.FeatureError("layout_changed")
            elif type(value) is not float or not math.isfinite(value):
                raise fl.FeatureError("layout_changed")
            values[field]=value;spans[field]=(a,b)
        ident=(values["series"],values["episode"]) if sec==PODCAST else values["entity"]
        rows.append(dict(id=ident,values=values,spans=spans))
    return text,rows


def snapshot(save):
    result=dict(series=[],displays=[])
    for sec in (PODCAST,DISPLAY):
        try:
            text,rows=inspect(save,sec);revision=hashlib.sha256(text).hexdigest()
            counts=Counter(r["id"] for r in rows)
            def control(path,label,record,value,kind,options=None,**bounds):
                c=dict(mode=MODE,section=fl.hexid(sec),path="/saved_media/"+path,label=label,
                       recordName=record,type=kind,value=value,expected=[revision,value],**bounds)
                if options is not None:c["options"]=options
                return c
            if sec==PODCAST:
                complete=all(counts[(key,e)]==1 for key,(_,episodes) in SERIES.items() for e in episodes)
                complete=complete and len(rows)==len(counts)==sum(len(e) for _,e in SERIES.values())
                last={r["values"]["series"] for r in rows if r["values"]["lastSeries"]}
                last_ok=not last or len(last)==1 and all(r["values"]["lastSeries"]==(r["values"]["series"] in last) for r in rows)
                if complete and last_ok:
                    value=next(iter(last),"none")
                    result["lastSeries"]=control("lastSeries","Last podcast series","Podcasts",value,"string",{"none":"None",**{k:v[0] for k,v in SERIES.items()}})
                for key,(title,episodes) in SERIES.items():
                    group=dict(title=title,episodes=[])
                    source={r["values"]["episode"]:r for r in rows if r["values"]["series"]==key and counts[r["id"]]==1}
                    flags=[e for e,r in source.items() if r["values"]["lastEpisode"]]
                    if set(source)==set(episodes) and len(flags)<=1:
                        group["lastEpisode"]=control("lastEpisode/"+key,"Last episode",title,flags[0] if flags else "none","string",
                                                     {"none":"None",**{e:f"Episode {i+1}" for i,e in enumerate(episodes)}})
                    for i,e in enumerate(episodes):
                        if e not in source:continue
                        v=source[e]["values"];label=f"Episode {i+1}";name=title+" · "+label
                        row=dict(label=label,finished=v["finished"],elapsed=v["elapsed"],progress=v["progress"],duration=v["duration"],controls={})
                        path=f"episode/{key}/{e}/"
                        row["controls"]["finished"]=control(path+"finished","Finished listening",name,v["finished"],"boolean")
                        if v["elapsed"] or v["progress"]:
                            row["controls"]["reset"]=control(path+"reset","Reset playback progress",name,False,"boolean")
                        if v["duration"]>0:
                            for field in ("elapsed","progress"):
                                row["controls"][field]=control(path+field,field.title()+" seconds",name,v[field],"number",minimum=0,maximum=v["duration"])
                        group["episodes"].append(row)
                    if group["episodes"]:result["series"].append(group)
                result["unknownEpisodes"]=len(rows)-sum(len(g["episodes"]) for g in result["series"])
            else:
                for r in rows:
                    v=r["values"];key=r["id"]
                    if key not in DISPLAYS or counts[key]!=1:continue
                    title=f"Display {DISPLAYS.index(key)+1}"
                    row=dict(name=title,channel=CHANNELS.get(v["channel"],"Unknown channel"),controls={})
                    path=f"display/{key}/"
                    row["controls"]["power"]=control(path+"power","Power",title,v["power"],"boolean")
                    volumes={str(n):str(n) for n in VOLUMES}
                    if v["volume"] not in VOLUMES:volumes[str(v["volume"])]=f"{v['volume']:g} · Saved"
                    row["controls"]["volume"]=control(path+"volume","Volume",title,v["volume"],"number",volumes)
                    options=CHANNELS.copy();options.setdefault(v["channel"],"Saved unknown channel")
                    row["controls"]["channel"]=control(path+"channel","Channel",title,v["channel"],"string",options)
                    result["displays"].append(row)
                result["unknownDisplays"]=len(rows)-len(result["displays"])
        except READ_ERRORS:result["podcastProblem" if sec==PODCAST else "displayProblem"]="Saved media records could not be verified."
    return result


def check_conflicts(changes,error):
    sections={str(c["section"]).lower().removeprefix("0x") for c in changes if c.get("mode")==MODE}
    if any(c.get("mode")!=MODE and str(c.get("section","")).lower().removeprefix("0x") in sections for c in changes):
        raise error("bad_request","Review saved media separately from raw changes.")


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes());old=fl.Save(original)
        def controls(data):
            output=[data.get("lastSeries")]
            for group in data["series"]:
                output.append(group.get("lastEpisode"))
                for row in group["episodes"]:output.extend(row["controls"].values())
            for row in data["displays"]:output.extend(row["controls"].values())
            return {c["path"]:c for c in output if c}
        before=controls(snapshot(old));now=controls(snapshot(save))
        chosen={};seen=set();effects=[]
        for c in changes:
            path=c["path"];item=before.get(path);value=c["value"]
            if not item or item!=now.get(path) or c["section"]!=item["section"] or c["expected"]!=item["expected"]:raise error("stale_field","Review saved media again.")
            if path in seen or value==item["value"]:raise error("bad_value","Choose each changed setting once.")
            seen.add(path);sec=int(item["section"],16);kind,*parts=path.removeprefix("/saved_media/").split("/")
            def set_field(ident,field,new):
                target=(sec,ident,field)
                if target in chosen and chosen[target]!=new:raise error("bad_request","Review overlapping playback changes separately.")
                chosen[target]=new
            if kind in ("lastSeries","lastEpisode"):
                if type(value) is not str or value not in item["options"]:raise error("bad_value","Choose a listed episode or series.")
                _,rows=inspect(save,sec)
                for r in rows:
                    series,episode=r["id"]
                    if kind=="lastSeries":set_field(r["id"],kind,series==value)
                    elif series==parts[0]:set_field(r["id"],kind,episode==value)
            elif kind=="episode":
                key,e,field=parts;ident=(key,e)
                if field in ("reset","finished"):
                    if type(value) is not bool:raise error("bad_value","Choose a boolean playback state.")
                    if field=="reset":
                        if value is not True:raise error("bad_value","Select reset progress.")
                        set_field(ident,"elapsed",0.0);set_field(ident,"progress",0.0)
                    else:set_field(ident,field,value)
                else:
                    if type(value) not in (int,float) or not item["minimum"]<=value<=item["maximum"]:raise error("bad_value","Enter seconds within the recorded duration.")
                    set_field(ident,field,float(value))
            else:
                ident,field=parts
                if field=="power" and type(value) is bool:set_field(ident,field,value)
                elif field=="volume" and type(value) in (int,float) and value in VOLUMES:set_field(ident,field,float(value))
                elif field=="channel" and type(value) is str and value in CHANNELS:set_field(ident,field,value)
                else:raise error("bad_value","Choose an observed media setting.")
            effects.append(item["recordName"]+" · "+item["label"])
        for sec in {k[0] for k in chosen}:
            text,rows=inspect(save,sec);patches=[]
            for r in rows:
                for field,(left,right) in r["spans"].items():
                    key=(sec,r["id"],field)
                    if key in chosen and chosen[key]!=r["values"][field]:
                        patches.append((left,right,json.dumps(chosen[key],allow_nan=False).encode("ascii")))
            for left,right,value in sorted(patches,reverse=True):text=fl.splice(text,left,right,value)
            save.set_text(sec,text)
        built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs:raise fl.FeatureError("verify_failed")
        for sec in {k[0] for k in chosen}:
            _,rows=inspect(parsed,sec)
            actual={(sec,r["id"],field):value for r in rows for field,value in r["values"].items()}
            if any(actual[k]!=v for k,v in chosen.items() if k[0]==sec):raise fl.FeatureError("verify_failed")
        stage._commit(built,fl.hexid(PODCAST),"/saved_media","Saved media",None,effects)
        return effects
    except READ_ERRORS:
        raise error("not_editable","Saved media records could not be verified.")
