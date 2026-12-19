"""Verified links only. Never assign watch garments by brand or list position."""
import challenges
import collectibles2 as coll
import featurelib as fl
import garmentnames
import hideoutwatches as hw
import items

SITES={name:owner for owner,name in coll.HIDEOUT_WATCHES}
PAIRS={**hw.COLLECTIBLE_GARMENT,**{name:hw.LOCATION_GARMENT[owner]
       for name,owner in SITES.items() if owner in hw.LOCATION_GARMENT}}
LIMITS=((10,"Move Time Forward","e117791c","d7c77713"),(20,"Pause Time of Day","d5998d92","6ae016a0"))


def garment(name):
    who,model=PAIRS[name]
    return who,hw.J(model)


def label(name):
    who,key=garment(name)
    return who.title()+" · "+garmentnames.label(fl.hexid(key)).split(", style")[0]


def status(save):
    table=coll._tables(save.text(coll.SEC))
    stats=fl.Stats(save.text(fl.STATS))
    result={}
    for name,key in coll.WATCHES.items():
        indices=table["U"]["pos"].get(key,[])
        entry=coll._entry(table,"U",indices[0]) if len(indices)==1 else None
        found=False if entry==(0,0) else True if entry and entry[0]>0 and entry[1]==coll.DONE else None
        owner=SITES.get(name)
        result[name]=(found,coll._hideout_watch_taken(stats,owner) if owner else None)
    return result


def offers(original,stage,changes,error):
    a=status(fl.Save(original))
    b=status(stage._save)
    out=[]
    raw=stage.working_path.read_bytes()
    owned=None
    for name,(found,taken) in b.items():
        recovered=found is True and a[name][0] is False
        looted=taken is True and a[name][1] is False
        if not (recovered or looted):
            continue
        if recovered and taken is False:
            raise error("protected","Recover this watch at its gang hideout first.")
        if found is None:
            continue
        discover=looted and not found
        add=False
        if name in PAIRS:
            if owned is None:
                owned=hw._owned(raw)[0]
            who,key=garment(name)
            add=key not in owned[who]
            if add and any(c.get("mode")=="wardrobe" and c["value"].get(who+"/item/"+fl.hexid(key)) is False for c in changes):
                raise error("protected","Review the conflicting wardrobe removal separately.")
        if discover or add:
            title=label(name) if add else coll.gangs.MAP_NAMES[SITES[name]][1]+" · Watch discovery"
            info=[]
            if discover:
                info.append("Record collection using save time")
            if add:
                info.append("Add to wardrobe without equipping")
            elif name not in PAIRS:
                info.append("Garment unverified")
            out.append(dict(mode="watch_"+name,name=title,action="Grant",detail=" · ".join(info),
                            watch=name,discover=discover,add=add))
    if any(v[0] is None for v in [*a.values(),*b.values()]):
        return out
    before=sum(v[0] for v in a.values())
    fixed=sum(v[0] for v in b.values())
    after=fixed+sum(o["discover"] for o in out)
    for limit,title,uid,tracker in LIMITS:
        if not before<limit<=after or any(c.get("path")=="/cheat/"+uid for c in changes):
            continue
        matches=[r for r in challenges.read_cheats(raw)["cheats"] if (r["id"],r["tracker"],r["name"])==(uid,tracker,title)]
        if len(matches)==1 and matches[0]["state"]==0 and matches[0]["unlocked"] is False:
            out.append(dict(mode="watch_limit_"+uid,action="Grant",name=title,cheat=uid,limit=limit,fixed=fixed,before=before,
                            detail=f"{before} → {after} watches · requires {limit} · menu flag only"))
    return out


def grant(stage,offer,error):
    if offer.get("cheat"):
        watches=status(stage._save)
        if sum(found is True for found,_ in watches.values())<offer["limit"]:
            raise error("protected","The selected watch discoveries do not reach this milestone.")
        stage.update("3000010d","/cheat/"+offer["cheat"],True,False,"cheat")
        return
    name=offer["watch"]
    raw=stage.working_path.read_bytes()
    out=raw
    if offer["discover"]:
        out,_=coll.apply(out,dict(categories=["watches"],watches=[name],watch_items="skip",experimental=["watches"]))
        if status(fl.Save(out))[name]!=(True,True):
            raise error("write_failed","The hideout watch could not be verified.")
    if offer["add"]:
        who,key=garment(name)
        before=hw._owned(out)
        out,_=items.apply(out,{"add":[dict(owner=who,item=fl.hexid(key))]})
        before[0][who].add(key)
        if hw._owned(out)!=before:
            raise error("write_failed","The watch inventory could not be verified.")
    stage._commit(out,"watch","/watch/"+name,offer["name"],False,True)

