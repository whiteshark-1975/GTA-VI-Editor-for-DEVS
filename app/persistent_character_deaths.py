"""Exact observed persistent character death-record membership."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re

import featurelib as fl
from ambient_interactions import _unique

SEC = 0x56e4cf96
SECTION = f"{SEC:08x}"
MODE = "character_death_record"
PREFIX = "/character_death_record/"
PATH = ("$0x7a47cb05", "$0x56e4cf96", "$0x24447d1b")
ID = "$0xd8469403"
FLAG = "$0x1f9173b0"
READ_ERRORS = (OSError, fl.FeatureError, fl.money.SaveError, ValueError, TypeError, KeyError, IndexError)


@lru_cache(maxsize=1)
def catalog():
    return json.loads(Path(__file__).with_name("persistent-character-death-catalog.json").read_text(encoding="utf8"))


def inspect(save):
    if sum(e[0] == SEC for e in save.ents) != 1:
        raise fl.FeatureError("layout_changed")
    text = save.text(SEC)
    json.loads(text, object_pairs_hook=_unique)
    start,end = fl.walk(text, *PATH)
    if not isinstance(json.loads(text[start:end]),list):
        raise fl.FeatureError("layout_changed")
    records = []
    for left,right in fl.elements(text,start):
        token = text[left:right]
        row = json.loads(token)
        ident = row[ID]["$data"]
        if not isinstance(ident,str) or not re.fullmatch(r"0x[0-9a-fA-F]{1,8}",ident):
            raise fl.FeatureError("layout_changed")
        key = f"{int(ident,16):08x}"
        exact = set(row) == {ID,FLAG} and set(row[ID]) == {"$data"} and row[FLAG] is True
        records.append((key,token,exact))
    return text,start,end,records


def snapshot(save):
    try:
        text,_,_,records = inspect(save)
        revision = hashlib.sha256(text).hexdigest()
        counts = Counter(r[0] for r in records)
        ambiguous = {key for key,_,exact in records if not exact or counts[key] > 1}
        known = catalog()
        rows = []
        for key,entry in sorted(known.items(),key=lambda item:item[1]["name"].casefold()):
            value = key in counts
            row = dict(name=entry["name"],recorded=value,count=counts[key])
            if key not in ambiguous:
                row["control"] = dict(mode=MODE,section=SECTION,path=PREFIX+key,type="boolean",
                                      value=value,expected=[revision,value],recordName=entry["name"],
                                      label="Persistent character death record")
            rows.append(row)
        return dict(rows=rows,unknown=sum(r[0] not in known for r in records))
    except READ_ERRORS:
        return dict(rows=[],problem="Persistent character death records could not be verified.")


def check_conflicts(changes,error):
    if any(c.get("mode") != MODE and str(c.get("section", "")).lower().removeprefix("0x") == SECTION for c in changes):
        raise error("bad_request","Review persistent character death records separately from raw character records.")


def apply(stage,original,changes,error):
    try:
        save = fl.Save(stage.working_path.read_bytes())
        text,start,end,records = inspect(save)
        old,_,_,_ = inspect(fl.Save(original))
        if text != old:
            raise error("stale_field","Review saved character death records again.")
        offered = {r["control"]["path"]:r["control"] for r in snapshot(save)["rows"] if "control" in r}
        chosen = {}
        effects = []
        for c in changes:
            item = offered.get(c["path"])
            if not item or c["section"] != SECTION or c["expected"] != item["expected"]:
                raise error("stale_field","Review saved character death records again.")
            key = c["path"].removeprefix(PREFIX)
            value = c["value"]
            if key in chosen or type(value) is not bool or value == item["value"]:
                raise error("bad_value","Choose each changed character death record once.")
            chosen[key] = value
            effects.append(item["recordName"]+" - Death record "+("added" if value else "cleared"))
        output = [r for r in records if chosen.get(r[0],True)]
        for key,value in chosen.items():
            if value:
                token = b'{"%s":{"$data":"0x%s"},"%s":true}' % (ID.encode(),key.encode(),FLAG.encode())
                output.append((key,token,True))
        changed = fl.splice(text,start,end,b"["+b",".join(r[1] for r in output)+b"]")
        save.set_text(SEC,changed)
        built = save.build()
        parsed = fl.Save(built)
        verified,_,_,after = inspect(parsed)
        if parsed.secs != save.secs or verified != changed or after != output:
            raise fl.FeatureError("verify_failed")
        stage._commit(built,SECTION,PREFIX,"Persistent character death records",None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","Saved character death records could not be verified.") from exc
