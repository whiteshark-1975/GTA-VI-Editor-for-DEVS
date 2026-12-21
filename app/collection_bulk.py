"""Add verified collection records together without moving world pickup evidence."""
from collections import Counter, defaultdict
import json
import re

import card_inventory
import featurelib as fl
import progress_fields as pf
import scan_records


SECTION = pf.COLLECTION_TIME_SECTION
PATH = re.compile(r"/(card|collection|scan)/([0-9a-f]{8})")
WRITABLE = pf.UNIQUE - set(pf.coll.MAGSTYLES.values())
WATCHES = {key:name for name,key in pf.coll.WATCHES.items()}
READ_ERRORS = (*card_inventory.READ_ERRORS, fl.money.SaveError, OSError)


def stage(editor, changes, error):
    selected = [c for c in changes if c.get("collectionBulk") is True]
    if not selected:
        return set()
    paths = Counter(c["path"].split("/")[-1] for c in changes if c.get("mode") in ("card","collection","scan","collection_time"))
    for edit in selected:
        match = PATH.fullmatch(edit["path"])
        if edit.get("section") != SECTION or not match or match[1] != edit["mode"]:
            raise error("not_editable", "Choose a supported collection record.")
        if paths[match[2]] != 1:
            raise error("bad_request", "Choose one change for each saved collection record.")
    if any(c.get("mode") is None and str(c.get("section") or "").lower().removeprefix("0x") == SECTION for c in changes):
        raise error("bad_request", "Apply raw collection table edits separately from bulk changes.")

    coll = pf.coll
    raw = editor.working_path.read_bytes()
    before = fl.Save(raw)
    if sum(e[0] == coll.SEC for e in before.ents) != 1:
        raise error("not_editable", "The collection section is missing or ambiguous.")
    text = before.text(coll.SEC)
    json.loads(text, object_pairs_hook=pf._unique_collection_members)
    tables = coll._tables(text)
    now = coll._save_time(before)
    by_owner, columns, targets = defaultdict(list), defaultdict(dict), {}
    have_cards = any(edit["mode"] == "card" for edit in selected)
    pockets, holders = card_inventory.read(raw) if have_cards else ({}, {})
    scans = any(edit["mode"] == "scan" for edit in selected)
    if scans and not scan_records.bulk_open(before,tables):
        raise error("protected", "Finish the story before adding scans in bulk.")
    watches = None
    for edit in selected:
        mode,path,value,expected = (edit[k] for k in ("mode","path","value","expected"))
        key = int(path[-8:],16)
        family = "I" if mode == "card" else "U"
        positions = tables[family]["pos"].get(key, [])
        if len(positions) != 1:
            raise error("not_editable", "A selected collection record is missing or ambiguous.")
        index, = positions
        old = coll._entry(tables,family,index)
        stamp = old[0] or now
        if not 0 < stamp <= pf._MAX_UTC:
            raise error("not_editable", "A selected record has no supported save time.")
        if mode == "scan":
            pin = scan_records.PINS.get(key)
            if not pin or not pin["Marker ID"] or old != (0,0) or expected != ["0",0] or value != scan_records.utc_text(now):
                raise error("stale_field", "Review the scan pairing, existing record and save time.")
            new = (stamp,coll.DONE)
        else:
            f = pf.record_control(tables,key)
            if mode == "collection" and key in WRITABLE and f and f["expected"] == expected and old == (0,0) and type(value) is int and value == coll.DONE:
                if key in WATCHES:
                    import watch_rewards
                    if watches is None:
                        watches = watch_rewards.status(before)
                    if watches[WATCHES[key]][1] is False:
                        raise error("protected", "Recover the watch at its gang hideout first.")
                new = (stamp,coll.DONE)
            elif mode == "card" and key in coll.CARDS and f:
                fields = pf.card_controls(tables,pockets,key,f["value"],holders)
                ticks = {field["role"]:field["value"] for field in fields}
                item = coll.CARD_ITEM[key]
                if (fields[0].get("expected") != expected or ticks["sold"] or item in holders
                        or type(value) is not dict or value.keys() != pf.CARD_TICKS.keys()
                        or any(type(v) is not bool for v in value.values()) or not value["found"] or value["sold"]):
                    raise error("stale_field", "A selected card changed or already has a holder.")
                owners = [who for who in ("jason","lucia") if value[who]]
                if len(owners)>1 or (ticks["found"] and not owners):
                    raise error("bad_value", "A found card can only receive one new owner.")
                if owners:
                    by_owner[owners[0]].append(item)
                new = (stamp,coll.DONE,1,0)
            else:
                raise error("stale_field", "A selected collection record changed or is already found.")
        if new == old:
            continue
        targets[(family,key)] = (index,new)
        for col,val in zip(coll.COLS[family][1:],new,strict=True):
            columns[(family,col)][index] = str(val).encode("ascii")

    candidate = fl.Save(raw)
    candidate.set_text(coll.SEC,coll._write(text,tables,columns))
    built = candidate.build()
    for who,ids in by_owner.items():
        built,quantity = pf.items.add_pocket_rows(built,who,ids)
        if quantity != len(ids):
            raise error("write_failed", "Cards could not be delivered.")
    verified = fl.Save(built)
    allowed = {candidate.index(pf.items.SEC)} if by_owner else set()
    if any(a != b for i,(a,b) in enumerate(zip(candidate.secs,verified.secs,strict=True)) if i not in allowed):
        raise error("write_failed", "Bulk collection edits changed an unrelated record.")
    final = coll._tables(verified.text(coll.SEC))
    for (family,key),(index,new) in targets.items():
        if final[family]["pos"].get(key) != [index] or coll._entry(final,family,index) != new:
            raise error("write_failed", "Bulk collection records could not be verified.")
    if by_owner:
        expected = holders | {item:(who,1) for who,ids in by_owner.items() for item in ids}
        if card_inventory.read(built)[1] != expected:
            raise error("write_failed", "Only the selected card holders may change.")
    editor._commit(built,SECTION,"/collection-bulk","Bulk collection progress",[],[c["path"] for c in selected])
    return {c["path"] for c in selected}
