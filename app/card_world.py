"""Read-only physical card evidence. Collection flags are independent."""
from functools import lru_cache
import json
import math
from pathlib import Path
import featurelib as fl

SECTION=0x5399d3f4
RECORDED="Pickup recorded"
ABSENT="No pickup record"


@lru_cache(maxsize=1)
def catalog():
    path=Path(__file__).parent/"static"/"atlas"/"card-world.json"
    return {int(guid,16):row for guid,row in json.loads(path.read_text("utf8")).items()}


def evidence(save):
    if sum(e[0]==SECTION for e in save.ents)!=1:
        raise ValueError("Missing or repeated persistence section")
    data=fl.payload(save.text(SECTION),SECTION)
    entries,cleared,expiration=(data[k] for k in ("$0xf4d28191","$0x1abb83d2","$0xba974a88"))
    if not all(isinstance(table,list) for table in (entries,cleared,expiration)):
        raise ValueError("Invalid persistence table")
    known=catalog()
    result=dict.fromkeys(known,ABSENT)
    seen=set()
    for row in entries:
        guid=row["$0xd8cbe729"]
        if type(guid) is not int:
            raise ValueError("Invalid world identifier")
        if guid not in known:
            continue
        if guid in seen:
            result[guid]=None
            continue
        seen.add(guid)
        i,j=row["$0xfdc448ec"],row["$0x041e46a6"]
        if type(i) is not int or type(j) is not int or (j!=65535 and not 0<=j<len(expiration)):
            result[guid]=None
            continue
        if i==65535:
            continue
        result[guid]=None
        if not 0<=i<len(cleared):
            continue
        item=cleared[i]
        prop,_,_,*xyz=known[guid]
        pos=[item["$0x0c928991"]["$"+axis] for axis in "xyz"]
        if (item["$0x00e97e62"]["$data"]==prop and all(type(n) in (float,int) for n in pos)
                and math.dist(pos,xyz)<0.001):
            result[guid]=RECORDED
    return result


def paired(save):
    try:
        links={guid:key for guid,(_,key,*_) in catalog().items() if key}
    except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,fl.FeatureError):
        return {}
    try:
        states=evidence(save)
        return {key:states[guid] or "Unverified record" for guid,key in links.items()}
    except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,fl.FeatureError):
        return dict.fromkeys(links.values(),"Pickup data unavailable")


def comparison(save):
    states=evidence(save)
    for guid,(_,key,name,x,y,_) in catalog().items():
        if states[guid] is None:
            continue
        label=name if key else f"Nearby pin · {name} ({x:.0f}, {y:.0f})"
        yield ("Card world records" if key else "Card props · unpaired",guid),label,states[guid]
