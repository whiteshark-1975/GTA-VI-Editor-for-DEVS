"""Known phone directory changes and selected published news flags."""

import csv
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

import featurelib as fl
import newsapp
import phonecontacts


CONTACT_MODE = "phone_contact"
NEWS_MODE = "phone_news"
CONTACT_SECTION = f"{phonecontacts.SEC:08x}"
NEWS_SECTION = f"{newsapp.SEC:08x}"
CATALOG = Path(__file__).with_name("news-headlines.json")
READ_ERRORS = (fl.FeatureError, fl.money.SaveError, ValueError, KeyError, TypeError, IndexError)


def generate(source):
    result = {}
    with Path(source).open(encoding="utf8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            key = row["Article ID"]
            if key != f"{int(key,16):08x}" or key in result or not row["Headline"].strip():
                raise ValueError(f"Invalid or duplicate headline {key}")
            result[key] = row["Headline"]
    return result


@lru_cache(maxsize=1)
def headlines():
    return json.loads(CATALOG.read_text(encoding="utf8"))


def control(section, mode, ident, label, value, expected):
    return dict(section=section, mode=mode, path=f"/{mode}/{ident}", label=label,
                type="boolean", value=value, expected=expected)


def contacts(data):
    save = fl.Save(data)
    if any(sum(e[0]==section for e in save.ents)!=1 for section in (phonecontacts.SEC,phonecontacts.SEC_E)):
        raise fl.FeatureError("layout_changed")
    _, saved, _ = phonecontacts._contacts(save.text(phonecontacts.SEC))
    if len({r[0] for r in saved})!=len(saved):
        raise fl.FeatureError("layout_changed")
    by_id={r[0]:r for r in saved}
    offers=phonecontacts.read(data)
    if offers.get("problem"):
        raise fl.FeatureError("layout_changed")
    available={row["id"]: (action,row["phones"]) for action in ("add","restore") for row in offers[action]}
    rows=[]
    for ident,(name,_,_) in sorted(phonecontacts.CONTACTS.items(),key=lambda pair:pair[1][0].casefold()):
        key=f"{ident:08x}"
        record=by_id.get(ident)
        phones=[phonecontacts.PHONE.get(p,"unknown") for p in record[1]] if record else []
        action, targets=available.get(key,(None,[]))
        row=dict(name=name,phones=phones,status="On phone" if phones else "Removed by story" if record else "Not in save",targets=targets)
        if action:
            row["control"]=control(CONTACT_SECTION,CONTACT_MODE,key,("Add " if action=="add" else "Restore ")+name,False,[action,targets])
        rows.append(row)
    unknown=[r for r in saved if r[0] not in phonecontacts.CONTACTS and r[0]!=fl.h("sticky_bomb_detonation")]
    return dict(rows=rows,unknown=len(unknown),unknownOnPhones=sum(bool(r[1]) for r in unknown),
                saved=sum(1 for r in saved if r[0]!=fl.h("sticky_bomb_detonation")),onPhones=sum(bool(r[1]) for r in saved if r[0]!=fl.h("sticky_bomb_detonation")))


def news(data):
    save=fl.Save(data)
    if sum(e[0]==newsapp.SEC for e in save.ents)!=1:
        raise fl.FeatureError("layout_changed")
    entries=newsapp._rows(save.text(newsapp.SEC))
    duplicate={i for i,n in Counter(row[0] for row in entries).items() if n>1}
    titles=headlines()
    rows=[]
    for index,(ident,flag,_) in enumerate(entries):
        key=f"{ident:08x}"
        name=titles.get(key) or f"Published article {index+1}"
        row=dict(name=name,read=bool(flag),known=key in titles)
        if ident not in duplicate:
            row["control"]=control(NEWS_SECTION,NEWS_MODE,key,"Read · "+name,bool(flag),flag)
        rows.append(row)
    return dict(rows=rows,unread=sum(not r["read"] for r in rows))


def snapshot(data):
    result={}
    for key, reader in (("contacts",contacts),("news",news)):
        try:
            result[key]=reader(data)
        except READ_ERRORS:
            result[key]=dict(rows=[],problem="Saved records could not be verified.")
    return result


def apply(stage, original, changes, error):
    if not changes:
        return
    try:
        raw=stage.working_path.read_bytes()
        before=snapshot(original)
        current=snapshot(raw)
        chosen={"add":[],"restore":[]}
        flags={}
        seen=set()
        for change in changes:
            mode=change["mode"]
            group, section=("contacts",CONTACT_SECTION) if mode==CONTACT_MODE else ("news",NEWS_SECTION)
            key=change["path"]
            if change["section"]!=section or key in seen or type(change["value"]) is not bool:
                raise error("bad_value","Choose each verified phone record once.")
            seen.add(key)
            def find(view):
                return next((r["control"] for r in view[group]["rows"] if r.get("control",{}).get("path")==key),None)
            old,now=find(before),find(current)
            if not old or type(change["expected"]) is not type(old["expected"]) or old["expected"]!=change["expected"] or old!=now:
                raise error("stale_field","Review the phone record again before applying.")
            ident=key.rsplit("/",1)[-1]
            if mode==CONTACT_MODE:
                if change["value"] is not True:
                    raise error("bad_value","Choose a missing or removed contact to add.")
                chosen[old["expected"][0]].append(ident)
            elif change["value"]!=old["value"]:
                flags[int(ident,16)]=int(change["value"])
        if any(chosen.values()):
            built,log=phonecontacts.apply(raw,chosen)
            stage._commit(built,CONTACT_SECTION,"/phone_contact","Phone directory",0,log)
            raw=built
        if flags:
            save=fl.Save(raw)
            text=save.text(newsapp.SEC)
            rows=newsapp._rows(text)
            edited=bytearray(text)
            for ident,_,(a,b) in rows:
                if ident in flags:
                    edited[a:b]=str(flags[ident]).encode("ascii")
            target=bytes(edited)
            if [(i,f) for i,f,_ in newsapp._rows(target)]!=[(i,flags.get(i,f)) for i,f,_ in rows]:
                raise fl.FeatureError("verify_failed")
            save.set_text(newsapp.SEC,target)
            built=save.build()
            if fl.Save(built).secs!=save.secs:
                raise fl.FeatureError("verify_failed")
            stage._commit(built,NEWS_SECTION,"/phone_news","Published news flags",0,len(flags))
    except READ_ERRORS as exc:
        raise error("not_editable","Saved phone records could not be verified. Nothing applied.") from exc


if __name__=="__main__":
    source=CATALOG.parent.parent/"local-knowledge/progress/news-headlines.tsv"
    CATALOG.write_text(json.dumps(generate(source),ensure_ascii=False,separators=(",",":")),encoding="utf8")
