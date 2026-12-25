"""Exact measured watch prop records in the indexed Persistence arrays."""
from bisect import bisect_left
from functools import lru_cache
import hashlib
import json
from pathlib import Path

import card_world_transfer as t
import card_hotfix_core as cards
from ambient_interactions import _unique

fl = t.fl
SEC = t.world.SECTION
SECTION = f"{SEC:08x}"
MODE = "watch_world_record"
PREFIX = "/watch_world_record/"
ARRAYS = (t.GUIDS,t.CLEAR,t.EXPIRATION)
INDEXES = (t.CLEAR_INDEX,t.EXPIRATION_INDEX)
READ_ERRORS = (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError,fl.FeatureError,fl.money.SaveError)


@lru_cache(maxsize=1)
def catalog():
    rows=json.loads(Path(__file__).with_name("watch-world-records.json").read_text(encoding="utf8"))
    if len(rows)!=13 or len({r["guid"] for r in rows.values()})!=13:
        raise ValueError("Invalid watch site catalogue")
    if not all(int(r["guid"],16)==r["guide"][t.GUID] and int(r["guid"],16) not in t.world.catalog() for r in rows.values()):
        raise ValueError("Conflicting watch identity")
    return rows


def inspect(save):
    text,_,arrays=t.persistence(save)
    json.loads(text,object_pairs_hook=_unique)
    links=t.links(arrays)
    return text,arrays,links


def identity_matches(current,source):
    return cards._compatible_clear(current,source["clear"])


def clear_matches(current,source):
    return identity_matches(current,source) and current==source["clear"] and type(current["$0x4b621302"]) is int


def expiry_matches(current):
    return (isinstance(current,dict) and set(current)=={"$0x1831000b","$0xea54ae2c","$0x0de70dd3"}
            and type(current["$0x1831000b"]) is int and 0<=current["$0x1831000b"]<=fl.M32
            and type(current["$0xea54ae2c"]) is int and current["$0xea54ae2c"]==0 and current["$0x0de70dd3"] is False)


def state(source,arrays,links):
    ident=int(source["guid"],16)
    record=links.get(ident)
    matches=sum(identity_matches(row,source) for row in arrays[1])
    if record is None:
        return False if matches==0 else None
    if matches==1 and record[0]==source["guide"] and clear_matches(record[1],source) and expiry_matches(record[2]):
        return True
    return None


def snapshot(save):
    try:
        text,arrays,links=inspect(save)
        revision=hashlib.sha256(text).hexdigest()
        rows=[]
        for key,source in catalog().items():
            recorded=state(source,arrays,links)
            row={k:source[k] for k in ("brand","nearby","position")}
            row["recorded"]=recorded
            if recorded is not None:
                row["control"]=dict(mode=MODE,section=SECTION,path=PREFIX+key,type="boolean",value=recorded,
                    expected=[revision,recorded],label="Watch world record",recordName=source["brand"]+" / "+source["nearby"])
            rows.append(row)
        return dict(rows=rows)
    except READ_ERRORS:
        return dict(rows=[],problem="Watch world records could not be verified.")


def check_conflicts(changes,error):
    if any(c.get("mode")!=MODE and str(c.get("section","")).lower().removeprefix("0x")==SECTION for c in changes):
        raise error("bad_request","Review watch world records separately from raw Persistence changes.")


def rewrite(save,chosen):
    text,arrays,old=inspect(save)
    spans=[t.array(text,key) for key in ARRAYS]
    guides,clears,expirations=[tokens for _,tokens in spans]
    remove={guid for guid,value in chosen.items() if not value}
    deleted=tuple(sorted(row[key] for row in arrays[0] if row[t.GUID] in remove) for key in INDEXES)
    new_guid=[]
    for guide,token in zip(arrays[0],guides,strict=True):
        if guide[t.GUID] in remove:continue
        for key,indices in zip(INDEXES,deleted,strict=True):
            index=guide[key]
            if index!=t.ABSENT:
                shifted=index-bisect_left(indices,index)
                if shifted!=index:token=cards._link(token,key,shifted)
        new_guid.append(token)
    deleted_clear,deleted_expiry=map(set,deleted)
    clears=[token for i,token in enumerate(clears) if i not in deleted_clear]
    expirations=[token for i,token in enumerate(expirations) if i not in deleted_expiry]
    expected={guid:values for guid,values in old.items() if guid not in remove}
    sources={int(r["guid"],16):r for r in catalog().values()}
    for guid,value in chosen.items():
        if not value:continue
        source=sources[guid]
        guide=dict(source["guide"])
        t.require(len(new_guid)<t.ABSENT,"No space for additional Persistence GUIDs.")
        guide[t.CLEAR_INDEX]=cards._append_row(clears,json.dumps(source["clear"],separators=(",",":")).encode("ascii"))
        guide[t.EXPIRATION_INDEX]=cards._append_row(expirations,json.dumps(source["expiration"],separators=(",",":")).encode("ascii"))
        new_guid.append(json.dumps(guide,separators=(",",":")).encode("ascii"))
        expected[guid]=(source["guide"],source["clear"],source["expiration"])
    for (start,end),tokens in sorted(zip((span for span,_ in spans),(new_guid,clears,expirations)),reverse=True):
        text=fl.splice(text,start,end,b"["+b",".join(tokens)+b"]")
    save.set_text(SEC,text)
    built=save.build()
    parsed=fl.Save(built)
    checked,_,actual=inspect(parsed)
    t.require(parsed.secs==save.secs and checked==text and actual==expected,"Watch record reference verification failed.")
    return built


def apply(stage,original,changes,error):
    try:
        original_save=fl.Save(original)
        _,_,before=inspect(original_save)
        offered={r["control"]["path"]:r["control"] for r in snapshot(original_save)["rows"] if "control" in r}
        save=fl.Save(stage.working_path.read_bytes())
        _,arrays,current=inspect(save)
        chosen={};effects=[]
        for c in changes:
            item=offered.get(c["path"])
            if not item or c["section"]!=SECTION or c["expected"]!=item["expected"] or type(c["expected"][-1]) is not bool:
                raise error("stale_field","Review the saved watch world records again.")
            source=catalog()[c["path"].removeprefix(PREFIX)]
            guid=int(source["guid"],16);value=c["value"]
            if guid in chosen or type(value) is not bool or item["value"]==value:
                raise error("bad_value","Choose each changed watch site once.")
            if before.get(guid)!=current.get(guid) or state(source,arrays,current) is not item["value"]:
                raise error("stale_field","Another change modified this watch world record.")
            chosen[guid]=value
            effects.append(item["recordName"]+" / World record "+("added" if value else "cleared"))
        built=rewrite(save,chosen)
        stage._commit(built,SECTION,PREFIX,"Watch world records",None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","Watch Persistence records could not be safely verified.") from exc
