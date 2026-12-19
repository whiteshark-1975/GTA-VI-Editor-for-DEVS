"""Challenge milestones keyed by the menu flag and the independent tracker."""
import challenges

# Category order is 5, then 10. Names and conditions must agree independently.
KEYS={
    "combat":(("bb1b89c4","c2737d73"),("b92c5887","d40c07aa")),
    "criminal":(("a7ad0fda","d67c8051"),("2f1e4968","9896d0e2")),
    "exploration":(("c6d9590b","6ca2e622"),("afbb1143","73049a44")),
    "fitness":(("f0623e2a","69d73f42"),("17f89863","95e3faca")),
    "shopping":(("2891bfcc","fb6c7959"),("0e0ac767","e9902a97")),
    "sports":(("2429a411","ccda9645"),("e13de1d8","5d5dc42e")),
    "survival":(("139e9b12","f01756a3"),("6a5de5c5","fbd6b7fe")),
    "vehicle":(("26404ec9","71d02e27"),("d6b40416","81b4c218")),
    "overall":(("9cd9ebef","a976680f"),),
}


def milestones(data,report=None):
    if report is None:
        report=challenges.read(data)
    groups=report["categories"]
    ids=[r["id"] for g in groups for r in g["challenges"]]
    if (len(groups)!=8 or {g["key"] for g in groups}!=set(KEYS)-{"overall"} or
            len(set(ids))!=80 or any(len(g["challenges"])!=10 for g in groups)):
        return []
    cheats=challenges.read_cheats(data)["cheats"]
    result=[]
    overall=dict(label="All categories",key="overall",rewards=["Hauners P-996 LAZER"],
                 challenges=[r for g in groups for r in g["challenges"]])
    for g in groups+[overall]:
        group=g["key"]
        if any(type(r["done"]) is not bool for r in g["challenges"]):
            continue
        count=sum(r["done"] for r in g["challenges"])
        for i,(uid,tracker) in enumerate(KEYS[group]):
            limit=80 if group=="overall" else (5,10)[i]
            condition="Complete all challenges." if limit==80 else f"Complete {'5' if i==0 else 'all'} {group} challenges."
            matches=[r for r in cheats if r["id"]==uid or r["tracker"]==tracker]
            if len(matches)!=1 or i>=len(g["rewards"]):
                continue
            c=matches[0]
            if (c["id"],c["tracker"],c["name"],c["condition"])!=(uid,tracker,g["rewards"][i],condition):
                continue
            result.append(dict(group=group,label=g["label"],count=count,limit=limit,name=c["name"],
                               uid=uid,unlocked=c["unlocked"],trackerDone=c["trackerDone"],state=c["state"]))
    return result


def offers(original,edited,changes):
    prior={r["uid"]:r for r in milestones(original)}
    result=[]
    for r in milestones(edited):
        uid=r["uid"]
        old=prior.get(uid)
        if (not old or not old["count"]<r["limit"]<=r["count"] or
                old["state"]!=0 or r["state"]!=0 or r["unlocked"] is not False or
                any(c.get("path")=="/cheat/"+uid for c in changes)):
            continue
        result.append(dict(mode="challenge_"+uid,action="Unlock",name=r["name"],uid=uid,
                           detail=f'{r["label"]} · {old["count"]} → {r["count"]} · requires {r["limit"]} · spawn cheat only'))
    return result


SPACE_SCANS = (0x553284be, 0x27642922, 0x79964d85)
POWDERED = "a43f93f2"
SPACE_CONDITION = "Scan all space debris with WAiNK."


def locked(data,uid,tracker,name,condition):
    matches=[c for c in challenges.read_cheats(data)["cheats"] if c["id"]==uid or c["tracker"]==tracker]
    return len(matches)==1 and all(matches[0][k]==v for k,v in dict(
        id=uid,tracker=tracker,name=name,condition=condition,state=0,unlocked=False).items())


def collectible_offers(original,edited,changes):
    import collectibles2 as coll
    import featurelib as fl
    teams=[k for k in coll.CARDS if coll.CARD_TEAM[k]=="flamingos"]
    rules=[
        ("U",SPACE_SCANS,3,3,"Powdered Sugar",POWDERED,"c77c2c46",SPACE_CONDITION,"C0-B8 scans","filter"),
        ("I",teams,24,24,"Bubblegum","bb75eddf","54a75aa0","Find all 24 collectible cards for the Vice City Flamingos.","Flamingos cards","filter"),
        ("U",list(coll.FLAMINGOS.values()),125,50,"Inflatable Flamingo","298f1645","cc6427bc","Destroy 50 cocaine flamingos.","Cocaine Flamingos","spawn cheat"),
    ]
    paths={c["path"] for c in changes}
    tables=None
    offers=[]
    for family,keys,size,limit,name,uid,tracker,condition,label,kind in rules:
        prefixes=("scan",) if uid==POWDERED else ("collection","card")
        if (len(set(keys))!=size or "/cheat/"+uid in paths or
                not any(f"/{prefix}/{k:08x}" in paths for k in keys for prefix in prefixes)):
            continue
        if tables is None:
            tables=[coll._tables(fl.Save(b).text(coll.SEC)) for b in (original,edited)]
        def count(t):
            total=0
            for key in keys:
                positions=t[family]["pos"].get(key,[])
                if len(positions)!=1:
                    return None
                entry=coll._entry(t,family,positions[0])
                if not any(entry):
                    continue
                if uid==POWDERED and entry[0]>253402300799:
                    return None
                if entry[0]<=0 or entry[1] not in ((5,7) if family=="I" else (5,)):
                    return None
                total+=1
            return total
        before,after=map(count,tables)
        if before is None or after is None or not before<limit<=after:
            continue
        if all(locked(data,uid,tracker,name,condition) for data in (original,edited)):
            detail=f"{label} · {before} → {after} · requires {limit} · {kind} menu flag only"
            if uid==POWDERED:
                detail=f"C0-B8 scans · {before} → {after}. Manual filter unlock only. In-game trigger unverified."
            offers.append(dict(mode="challenge_"+uid,action="Unlock",name=name,uid=uid,detail=detail))
    return offers
