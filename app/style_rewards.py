"""Group-linked magazine styles. Never consume a tattoo scan."""
import barberdata, garmentnames
import collectibles2 as coll
import featurelib as fl
import magstyleunlocks as styles

LABELS={"hairstylemale":"Jason · Hair","hairstylefemale":"Lucia · Hair",
        "makeup":"Lucia · Makeup","tattoo":"Tattoo"}
VERIFIED=("hairstylemale","hairstylefemale","makeup")
NAMES=[n for n in coll.MAGSTYLES if n[:-3] in VERIFIED]


def inspect(save,tables):
    reason=""
    try:
        store=styles.status(save,coll._magstyle_complete(tables))
    except fl.FeatureError:
        store={}
        reason="Style unlock lists unavailable"
    groups=[]
    if set(styles.GROUP_ITEMS)!=set(VERIFIED) or len(NAMES)!=22:
        reason="Style catalog changed. Review mappings before editing."
    for group in VERIFIED:
        keys=coll._magstyle_keys(group)
        entries=[coll._entry(tables,"U",i) for key in keys for i in tables["U"]["pos"].get(key,[])]
        if (any(len(tables["U"]["pos"].get(key,[]))!=1 for key in keys)
                or any(row!=(0,0) and not (row[0]>0 and row[1]==coll.DONE) for row in entries)):
            reason="Unrecognized magazine record"
        status=store.get(group,{})
        rewards=[]
        for key in styles.GROUP_ITEMS.get(group,("",()))[1]:
            code=fl.hexid(key)
            name=barberdata.NAMES.get(code) or garmentnames.label(code)
            rewards.append(dict(name=name or "Unnamed style",
                                unlocked=code not in status["locked"] if status else None))
        groups.append(dict(name=LABELS[group],total=len(keys),found=sum(row[1]==coll.DONE for row in entries),
                           rewards=sorted(rewards,key=lambda r:r["name"]), unlocked=status.get("unlocked")))
    if not reason and all(g["found"]==g["unlocked"]==g["total"] for g in groups):
        reason="All linked styles recorded"
    return dict(groups=groups,reason=reason)


def apply(raw,error):
    save=fl.Save(raw)
    tabs=coll._tables(save.text(coll.SEC))
    info=inspect(save,tabs)
    if info["reason"]:
        raise error("protected",info["reason"])
    missing=[n for n in NAMES if coll._entry(tabs,"U",tabs["U"]["pos"][coll.MAGSTYLES[n]][0])==(0,0)]
    if missing:
        if not 0<coll._save_time(save)<=4294967295:
            raise error("protected","Save time unavailable")
        out,_=coll.apply(raw,dict(categories=["magazinestyles"],experimental=["magazinestyles"],magazinestyles=missing))
    else:
        out,_=styles.unlock(raw,list(VERIFIED))
    result=fl.Save(out)
    end=coll._tables(result.text(coll.SEC))
    changes={tabs["U"]["pos"][coll.MAGSTYLES[n]][0] for n in missing}
    for family in ("U","I"):
        if tabs[family]["pos"]!=end[family]["pos"]:
            raise error("write_failed","Magazine positions changed")
        for indices in tabs[family]["pos"].values():
            for i in indices:
                expected=(coll._save_time(save),coll.DONE) if family=="U" and i in changes else coll._entry(tabs,family,i)
                if coll._entry(end,family,i)!=expected:
                    raise error("write_failed","Magazine verification failed")
    if not all(g["found"]==g["unlocked"]==g["total"] for g in inspect(result,end)["groups"]):
        raise error("write_failed","Style unlocks could not be verified")
    return out,[f'{g["name"]} · {g["total"]-g["found"]} new scans · {g["total"]-g["unlocked"]} new unlocks'
                for g in info["groups"] if g["found"]!=g["total"] or g["unlocked"]!=g["total"]]
