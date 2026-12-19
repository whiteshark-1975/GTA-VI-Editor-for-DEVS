"""Replay the Jason-only changes observed between the two SARC0003 files."""
import json

import alien_reference as ref
import charlooks as c
import featurelib as fl
import items
import jsonedit as je
import money

DIRECTOR = 0x20c37cf5
ENTRY = [fl.CODE, fl.key(c.LOOKS), c.K_OUTFITS]
SCRIPTS = ["$0x24d043f2", fl.key(DIRECTOR), "$0x45a134ec", "$0xb77ca06f"]


def jason(text):
    entries = json.loads(je.get(text, ENTRY))
    idx, = [i for i, e in enumerate(entries) if e and e.get("$key") == "0x072b3ff4"]
    return ENTRY+[idx], entries[idx]


def matches(data):
    t = fl.Save(data).text(c.LOOKS)
    _, entry = jason(t)
    slots = {s["$key"]:s[c.K_KITS] for s in entry[c.K_SAVED] if s and s.get("$key") in ref.KITS}
    return entry[c.K_CACHE] == json.loads(ref.CACHE) and slots == {k:json.loads(v) for k,v in ref.KITS.items()}


def update(save, section, replacements):
    text = save.text(section)
    expected = json.loads(text)
    for path, token in replacements:
        cursor = expected
        for key in path[:-1]:
            cursor = cursor[key]
        cursor[path[-1]] = json.loads(token)
        text = je.put(text,path,token)
    if json.loads(text)!=expected:
        raise fl.FeatureError("verify_failed")
    save.set_text(section,text)


def rebuild(data):
    if matches(data):
        return data
    # The only item deleted by the donor is this specific hair style.
    if "e2e1e38b" in items.removable_status(data)["jason"].get("items",[]):
        data,_ = items.remove(data,{"remove":[dict(owner="jason",item="e2e1e38b")]})
    save = fl.Save(data)
    text = save.text(c.LOOKS)
    path, entry = jason(text)
    if any(entry[k]["$data"] != "0x9d26590d" for k in (c.K_ACTIVE,c.K_LAST)):
        raise fl.FeatureError("Use Jason’s regular active outfit before applying the alien reference.")
    edits = [(path+[c.K_CACHE],ref.CACHE),(path+["$0x65be54f8"],b"true")]
    for slot, token in ref.KITS.items():
        i, = [n for n,s in enumerate(entry[c.K_SAVED]) if s and s.get("$key")==slot]
        edits.append((path+[c.K_SAVED,i,c.K_KITS],token))
    for k,v in (("$0x00621e80",b"0"),("$0x7f35453e",b"0"),("$0x0a320cad",b"0.000000")):
        edits.append((path+["$0x86a96822",k],v))
    update(save,c.LOOKS,edits)
    # Match the character and the old appearance value, never a fixed list index.
    entries = json.loads(je.get(save.text(DIRECTOR),SCRIPTS))
    fixes = []
    for i,row in enumerate(entries):
        if row and row.get("$0x6930c493")==c.P.OUTFIT_KEY["jason"] and row.get("$0xac7773e7")==-1544627661:
            for k,v in (("$0xac7773e7",b"0"),("$0x477567c0",b"false"),("$0x1f53b786",b"false"),("$0xde26ece4",b"0")):
                fixes.append((SCRIPTS+[i,k],v))
    if fixes:
        update(save,DIRECTOR,fixes)
    out = money.repad(save.build())
    if not matches(out):
        raise fl.FeatureError("verify_failed")
    return out


def apply(data):
    try:
        return rebuild(data)
    except (ValueError, KeyError, TypeError, IndexError, je.PathError) as exc:
        raise fl.FeatureError("Unsupported appearance layout") from exc
