"""Apply verified stunt examples with one Stats rebuild per batch."""
from collections import Counter, defaultdict
from decimal import Decimal
import json
import re

import featurelib as fl


SECTION = fl.hexid(fl.STATS)
PATH = re.compile(r"/\$0x7a47cb05/\$0x0635cbd9/(\$0x[0-9a-f]{8})/\$0x450ce2f0/(?:\$data/)?([0-9]+)")
BEST_LABEL = "Best time"


def stage_stunts(editor, changes, error):
    selected = [c for c in changes if c.get("stuntAuto") is True]
    if not selected:
        return set()
    save = fl.Save(editor.working_path.read_bytes())
    if sum(e[0]==fl.STATS for e in save.ents)!=1:
        raise error("not_editable", "The stunt Stats section is unavailable or ambiguous.")
    text = save.text(fl.STATS)
    stats = fl.Stats(text)
    rows = editor._stunt_fields(SECTION)
    controls = {(v.get("path"),v.get("mode")):(v,row) for row in rows if not row.get("unverified")
                for v in row["values"] if v.get("path") and not v.get("readOnly")}
    def address(path):
        match = PATH.fullmatch(path)
        return (match[1],int(match[2])) if match else None

    locations = Counter(address(c["path"]) for c in changes
                        if str(c.get("section") or "").lower().removeprefix("0x")==SECTION)
    pending = {c["path"]:c for c in changes if c.get("section")==SECTION}
    replacements = defaultdict(dict)
    for edit in selected:
        path,mode,value,expected = (edit[k] for k in ("path","mode","value","expected"))
        record = controls.get((path,mode))
        position = address(path)
        if edit.get("section")!=SECTION or not position or not record:
            raise error("not_editable", "Choose a verified stunt example.")
        if locations[position]!=1:
            raise error("bad_request", "Choose one change for each stunt result.")
        group,index = position
        v,row = record
        current = stats.groups[group]["value"][index]
        if expected!=v["expected"] or expected!=current or (type(current) is not float and type(expected) is not type(current)):
            raise error("stale_field", "The stunt record changed. Reload before editing.")
        if v["type"]=="boolean":
            if (value is not True or v["value"] is not False or
                    (mode not in ("stunt_jump","stunt_challenge") and v["label"] not in ("Discovered","Par time beaten"))):
                raise error("bad_value", "Bulk stunt flags may only add a result.")
            if v["label"]=="Par time beaten" or mode=="stunt_challenge":
                best = next((f for f in row["values"] if f["label"]==BEST_LABEL and f.get("maxBestMs")),None)
                planned = pending.get(best["path"]) if best else None
                time = str(planned["value"] if planned else best["value"] if best else "")
                if (not best or not re.fullmatch(r"\d+(?:\.\d{1,3})?",time)
                        or not 0 < Decimal(time)*1000 <= best["maxBestMs"]):
                    raise error("bad_value", "The example must fit the verified BASE par time.")
            new = 3 if mode=="stunt_challenge" else 1 if mode=="stunt_jump" else True
        else:
            suggestion = v.get("suggested")
            if (not suggestion or current!=0 or type(value) not in (int,float,str)
                    or not re.fullmatch(r"\d+(?:\.\d+)?",str(value)) or Decimal(str(value))!=Decimal(suggestion)):
                raise error("bad_value", "Bulk stunt results may only fill empty values from a recorded example.")
            if mode=="run_seconds":
                new = editor._coerce(int(Decimal(suggestion)*1000),current)
            elif mode=="run_mph":
                new = editor._coerce(editor._coerce(value,current)/2.2369362920544,current)
            else:
                new = editor._coerce(value,current)
        replacements[group][index] = new

    patches = []
    for group, values in replacements.items():
        start,end = fl.savedit._val_span(text,group,len(stats.groups[group]["value"]))
        tokens = text[start:end].split(b",")
        for index,value in values.items():
            tokens[index] = json.dumps(value,allow_nan=False).encode("ascii")
        patches.append((start,end,b",".join(tokens)))
    for start,end,tokens in sorted(patches,reverse=True):
        text = fl.splice(text,start,end,tokens)
    final = fl.Stats(text)
    if final.tables!=stats.tables or any(final.groups[group] != {**record,"value":[replacements[group].get(i,v)
            for i,v in enumerate(record["value"])]} for group,record in stats.groups.items()):
        raise error("write_failed", "A saved stunt result did not reparse as requested.")
    save.set_text(fl.STATS,text)
    built = save.build()
    if fl.Save(built).secs != save.secs:
        raise error("write_failed", "The edited stunt results did not survive the save rebuild.")
    editor._commit(built,SECTION,"/stunt-auto","Stunt reference results",None,len(selected))
    return {c["path"] for c in selected}
