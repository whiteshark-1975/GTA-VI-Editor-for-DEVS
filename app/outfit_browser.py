"""Read-only look catalogue. Resolve every selection from the server's own data."""
from functools import lru_cache

import charlooks
import featurelib as fl
import garmentnames
import outfiteditor as oe
import equip
import items
from outfit_index import OUTFITS, TYPES, FACES


@lru_cache(maxsize=2)
def faces(who):
    matches = {}
    for (owner,pid),preset in charlooks.PRESETS.items():
        if owner == who:
            for kit,_ in preset["face"]:
                if charlooks.is_head(who,kit):
                    matches.setdefault(kit, []).append(pid)
    result = []
    for owner,name,head in FACES:
        if owner == who:
            ids = matches.get(head,[])
            result.append(dict(name=name,preset=ids[0] if len(ids)==1 else None))
    return result


def selection(who, key):
    if not isinstance(key,str) or key not in OUTFITS:
        raise fl.FeatureError("Unknown outfit")
    person,_,_,label,words,reason = OUTFITS[key]
    if person!=who or reason:
        raise fl.FeatureError("Choose a compatible clothing preset")
    return dict(kits=[[k[:8],k[8:]] for k in words.split()],label=f"{label or oe.GENERIC:08x}",
                flag=0,allowUnwritten=True)


def browse(data,who):
    if who not in ("lucia","jason"):
        raise fl.FeatureError("Unknown character")
    save=fl.Save(data)
    ev=oe._Evidence(save.text(oe.SEC),save.text(items.SEC),who)
    result=[]
    labels={}
    @lru_cache(maxsize=None)
    def blocked(kit):
        codes=ev.garment(int(kit[:8],16),int(kit[8:],16),allow=True)
        return next((code for code in codes if code in oe.HARD_CODES),None)
    for key,(owner,group,name,label,words,reason) in OUTFITS.items():
        if owner!=who:
            continue
        keys=words.split()
        ids=[int(k[:8],16) for k in keys]
        if not reason:
            if label and label not in ev.labels:
                reason="Unknown outfit label"
            elif any(int(k[8:],16) not in ev.known_states for k in keys):
                reason="Unverified wear state"
            elif len(set(ids))!=len(ids) or oe.slot_clash([(i,equip._kit_slot(i,ev.rowmap)) for i in ids]):
                reason="Conflicting layers"
            elif any(i in equip.HIDES.get(who,{}) or i in oe.tryonpieces.NO_SHOW_INT for i in ids):
                reason="Unsupported piece"
            else:
                for kit in keys:
                    problem=blocked(kit)
                    if problem:
                        reason=("Game removes this piece" if problem=="garment_dropped"
                                else problem.replace("_"," ").capitalize())
                        break
        for k in keys:
            if k not in labels:
                labels[k]=garmentnames.label(k[:8]) or TYPES.get(k) or "Unidentified piece"
        result.append(dict(id=key,group=group,name=name,exact=bool(label),reason=reason,pieces=keys))
    return dict(rows=result,labels=labels,faces=faces(who))
