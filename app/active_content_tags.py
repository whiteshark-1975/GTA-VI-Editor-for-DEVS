"""Exact stable active content tag membership, independent of linked story mechanics."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re

import featurelib as fl
import socialposts as story
from ambient_interactions import _unique
import house_paint

SEC=story.SEC_TAGS
SECTION=f"{SEC:08x}"
MODE="active_content_tag"
PREFIX="/active_content_tag/"
FIRST="$0xc4a17a2d"
SECOND="$0x75ccd129"
READ_ERRORS=(OSError,ValueError,TypeError,KeyError,IndexError,fl.FeatureError,fl.money.SaveError)


@lru_cache(maxsize=1)
def catalog():
    rows=json.loads(Path(__file__).with_name("content-tag-catalog.json").read_text(encoding="utf8"))
    if len(rows)!=437 or any(fl.h(r["lookup"].lower())!=int(key,16) for key,r in rows.items()):
        raise ValueError("Invalid active content tag catalogue")
    if rows.keys() & house_paint.PAINTS.keys():
        raise ValueError("Bedroom paint has a dedicated colour selection")
    return rows


def inspect(save):
    if sum(e[0]==SEC for e in save.ents)!=1:
        raise fl.FeatureError("layout_changed")
    text=save.text(SEC)
    json.loads(text,object_pairs_hook=_unique)
    start,end=fl.walk(text,story.CODE,fl.key(SEC),story.K_ACTIVE_TAGS)
    if not isinstance(json.loads(text[start:end]),list):
        raise fl.FeatureError("layout_changed")
    records=[]
    for left,right in fl.elements(text,start):
        token=text[left:right];row=json.loads(token)
        ident=row[story.K_TAG_ID]["$data"]
        if not isinstance(ident,str) or not re.fullmatch(r"0x[0-9a-fA-F]{8}",ident):
            raise fl.FeatureError("layout_changed")
        key=f"{int(ident,16):08x}"
        exact=(set(row)=={story.K_TAG_ID,FIRST,SECOND} and set(row[story.K_TAG_ID])=={"$data"}
               and type(row[FIRST]) is int and row[FIRST]==0 and type(row[SECOND]) is int and row[SECOND]==0)
        records.append((key,token,exact))
    if story._tag_ids(save)!=[int(key,16) for key,_,_ in records]:
        raise fl.FeatureError("layout_changed")
    return text,start,end,records


def snapshot(save):
    try:
        text,_,_,records=inspect(save)
        revision=hashlib.sha256(text).hexdigest()
        counts=Counter(r[0] for r in records)
        ambiguous={key for key,_,exact in records if not exact or counts[key]>1}
        known=catalog();rows=[]
        for key,entry in sorted(known.items(),key=lambda pair:(pair[1]["group"],pair[1]["name"].casefold())):
            value=key in counts;row=dict(entry,recorded=value)
            if key not in ambiguous:
                row["control"]=dict(mode=MODE,section=SECTION,path=PREFIX+key,type="boolean",value=value,
                    expected=[revision,value],recordName=entry["name"],label="Active content tag")
            rows.append(row)
        return dict(rows=rows,unknown=sum(r[0] not in known for r in records),dynamic=sum(not r[2] for r in records))
    except READ_ERRORS:
        return dict(rows=[],problem="Active content tags could not be verified.")


def check_conflicts(changes,error):
    if any(c.get("mode")!=MODE and (str(c.get("section","")).lower().removeprefix("0x")==SECTION
            or c.get("mode")=="studio" and c.get("path")=="story-event/noPawsClause") for c in changes):
        raise error("bad_request","Review active content tags separately from bedroom paint, raw tag edits and the linked No Paws Clause repair.")


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes());text,start,end,records=inspect(save)
        if text!=inspect(fl.Save(original))[0]:raise error("stale_field","Review the active content tags again.")
        offered={r["control"]["path"]:r["control"] for r in snapshot(save)["rows"] if "control" in r}
        chosen={};effects=[]
        for c in changes:
            item=offered.get(c["path"])
            if not item or c["section"]!=SECTION or c["expected"]!=item["expected"] or type(c["expected"][-1]) is not bool:
                raise error("stale_field","Review the active content tags again.")
            key=c["path"].removeprefix(PREFIX);value=c["value"]
            if key in chosen or type(value) is not bool or item["value"]==value:
                raise error("bad_value","Choose each changed content tag once.")
            chosen[key]=value
            effects.append(item["recordName"]+" / Tag "+("added" if value else "cleared"))
        output=[r for r in records if chosen.get(r[0],True)]
        for key,value in chosen.items():
            if value:
                token=b'{"%s":{"$data":"0x%s"},"%s":0,"%s":0}'%(story.K_TAG_ID.encode(),key.encode(),FIRST.encode(),SECOND.encode())
                output.append((key,token,True))
        changed=fl.splice(text,start,end,b"["+b",".join(r[1] for r in output)+b"]")
        save.set_text(SEC,changed);built=save.build();parsed=fl.Save(built)
        verified,_,_,after=inspect(parsed)
        if parsed.secs!=save.secs or verified!=changed or after!=output:
            raise fl.FeatureError("verify_failed")
        stage._commit(built,SECTION,PREFIX,"Active content tags",None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","Saved active content tags could not be verified.") from exc
