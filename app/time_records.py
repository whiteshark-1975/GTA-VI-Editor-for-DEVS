"""Time fields for the developer inspector. Never write the JSAV directory."""
import json
import calendar
import world
import re
from collections import Counter
import editor
import featurelib as fl
import collectibles2 as coll
import time_catalog

STAT_NAMES = set("""driveduration maxairtime timetraveling stolendriveduration lastdrivendate
owneddriveduration heldduration bestcompletiontime besttime loadoutduration totaltime time
timeinwantedlevel longesttimeinwantedlevel favoritetime totalplayingtimems timepass timedriving
timeinhealthstate favoriteheldduration longesttime timeinstolenorcarjacked totalplayinggametimesec
timeused timeincombat timeaimingdownsights timeincarjacked timeinstolen timeinwater
specialabilityactivetime longestplayingtimems firstpersoncamtimems lifetimeheatareaduration
lifetimeheatduration timespentinslow thirdpersoncamtimems""".split())
MS = {"ElapsedTimeMs","totalplayingtimems","longestplayingtimems","firstpersoncamtimems",
      "thirdpersoncamtimems","besttime","bestcompletiontime","timeinwantedlevel","longesttimeinwantedlevel"}
SECONDS = {"totalplayinggametimesec","PlayTimeInSecondsWhenEnteredCurrentState",
           "DurationSeconds","ElapsedSeconds","ProgressElapsedSeconds"}


def members(data, path=(), member=None):
    if isinstance(data, dict):
        for k,v in data.items():
            yield from members(v,path+(k,),k if k.startswith("$0x") else member)
    elif isinstance(data,list):
        for i,v in enumerate(data):
            yield from members(v,path+(str(i),),member)
    elif member in time_catalog.MEMBERS and type(data) in (int,float):
        yield path,data,*time_catalog.MEMBERS[member]


def rows(e, section=None):
    save=e._save
    counts=Counter(ent[0] for ent in save.ents)
    for ent,sec in zip(save.ents,save.secs,strict=True):
        ident=f"{ent[0]:08x}"
        if section and section!=ident:
            continue
        def record(path,value,name,kind,group,hint="",bounds=None,reason=""):
            if counts[ent[0]]!=1:
                reason="Duplicate section"
            if type(value) is not int:
                reason="Fractional timer · inspect in Advanced / Raw"
            if bounds and not bounds[0]<=value<=bounds[1]:
                reason="Unknown value outside supported range"
            if not bounds and not reason:
                reason="Encoding unverified"
            units="ms" if name in MS else "s" if name in SECONDS else "raw"
            if group in ("Save time","Collectibles"):
                units="utc"
            if name=="LastTimeOfDay":
                units="game"
            return dict(section=ident,path=editor.pointer_for(path),label=name,group=group,
                        value=str(value),kind=kind,units=units,hint=hint,reason=reason,
                        bounds=[str(n) for n in bounds] if bounds else None)
        if ent[0]==fl.STATS:
            groups,tables=editor.savedit.stat_rows(sec)
            names=editor.savedit.table_names(tables)
            root=json.loads(sec)["$0x7a47cb05"]["$0x0635cbd9"]
            for key,group in groups.items():
                for i,x in enumerate(group["value"]):
                    name=names["base"][group["base"][i]]
                    if name not in STAT_NAMES:
                        continue
                    hint=" · ".join(str(names[k][group[k][i]] or f"{k} {group[k][i]}") for k in ("qual","owner"))
                    kind=group["type"]
                    path=editor.pointer_tokens(e._stat_value_path(root,key,i))
                    yield record(path,x,name,kind,"Stats",hint,editor.STAT_TYPE_RANGES.get(kind))
            continue
        parsed=json.loads(sec)
        for path,x,name,kind in members(parsed):
            hint=" · ".join(f"Row {int(i)+1}" for i in path if i.isdigit())
            bounds=None
            reason=""
            group="Timers"
            if ent[0]==coll.SPAWN and path==tuple(coll.SPAWN_PATH):
                group,kind,bounds="Save time","Unix seconds",(1,4294967295)
            elif name.startswith("GameClock") or name=="LastTimeOfDay":
                group,reason="World clock","Linked clock · edit time in World"
                hint={world.SIMPLE:"Game",world.PERSIST:"Persistence",world.SPAWN:"Spawn"}.get(ent[0],"Clock")
            elif ent[0]==coll.SEC and name=="timestampsSec":
                group,kind,bounds="Collectibles","int64",(1,253402300799)
                if x==0:
                    reason="Unset · use the collection controls to change discovery"
                hint=("Unique" if "$0xbc515b02" in path else "Infinite")+" · "+hint
            elif name=="ExpireTimes" and path[-2]=="$data" and editor.walk_value(parsed,path[:-2]).get("$content")=="int_array":
                kind,bounds="int_array",(0,2147483647)
            elif "timestamp" in name.lower():
                group="Timestamps"
                bounds=(0,4294967295 if kind=="uint" else 2147483647)
            elif kind in ("int","uint") or name in SECONDS or name in MS:
                bounds=(0,4294967295 if kind=="uint" else 2147483647)
            if x<0 or (x==0 and group=="Timestamps"):
                reason="Unset or reserved value · meaning unverified"
            yield record(path,x,name,kind,group,hint,bounds,reason)


def validate(e, section, path, value):
    r=next((x for x in rows(e,section) if x["path"]==path),None)
    if not r or r["reason"]:
        raise editor.EditorError("not_editable","This timer needs a verified format or a linked editor.")
    lo,hi=map(int,r["bounds"])
    if not isinstance(value,str) or not re.fullmatch(r"[0-9]{1,19}",value) or not lo<=int(value)<=hi:
        raise editor.EditorError("bad_value",f"Enter a whole value from {lo} to {hi}.")
    return r



def check_clock(raw):
    save=fl.Save(raw)
    def read(ident):
        root=editor.walk_value(json.loads(save.text(ident)),world._code(ident))
        return tuple(root[world.K[k]] for k in ("year","month","day","hour","minute","second"))
    now=read(world.SIMPLE)
    y,m,d,h,minute,second=now
    spawn=editor.walk_value(json.loads(save.text(world.SPAWN)),world._spawn()+[world.LAST_TIME])
    if (now!=read(world.PERSIST) or not all(type(v) is int for v in now)
            or not 0<=m<12 or not 1<=d<=calendar.monthrange(y,m+1)[1]
            or not 0<=h<24 or not 0<=minute<60 or not 0<=second<60 or not 1<=y<=9999
            or spawn!=calendar.timegm((y,m+1,d,h,minute,second))):
        raise editor.EditorError("protected","The saved clocks disagree. Time has been left unchanged.")
    return f"{h:02}:{minute:02}:{second:02}"


def clock_report(raw):
    save=fl.Save(raw)
    entries=[]
    for label,ident in (("Game",world.SIMPLE),("Persistence",world.PERSIST)):
        path=world._code(ident)
        root=editor.walk_value(json.loads(save.text(ident)),path)
        entries.append(dict(label=label,path=editor.pointer_for(path),
                            value={k:root[v] for k,v in world.K.items()}))
    path=world._spawn()+[world.LAST_TIME]
    entries.append(dict(label="LastTimeOfDay",path=editor.pointer_for(path),
                        value=editor.walk_value(json.loads(save.text(world.SPAWN)),path)))
    try:
        check_clock(raw)
        match=True
    except editor.EditorError:
        match=False
    return dict(match=match,entries=entries)
