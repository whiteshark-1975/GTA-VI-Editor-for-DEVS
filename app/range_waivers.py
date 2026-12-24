"""Missing-only range waiver documents under the verified player root."""

import hashlib

import featurelib as fl
import money
import guns
import gyms
import items


MODE="range_waiver"
SECTION=f"{fl.INVENTORY:08x}"
PREFIX="/range_waiver/"
DOCUMENTS={0x7db06b59:"Griffin Range Waiver",0xf73e3b89:"Rodgers Ranch Waiver"}
READ_ERRORS=(fl.FeatureError,money.SaveError,ValueError,TypeError,KeyError,IndexError)


def inspect(save):
    if sum(e[0]==fl.INVENTORY for e in save.ents)!=1:
        raise fl.FeatureError("inventory_damaged")
    text=save.text(fl.INVENTORY)
    _,invs=guns._inventories(text)
    views={who:guns._view(invs[n],who) for who,n in guns.NTH.items()}
    main=money._inventory(text,0)
    roots=[r for r in views["lucia"]["rows"] if r["item"]==gyms.PLAYER_ROOT and r["list"]==1]
    if len(roots)!=1:
        raise fl.FeatureError("inventory_damaged")
    root=roots[0]["guid"]
    owned=set()
    for who,view in views.items():
        for r in view["rows"]:
            ident=r["item"]
            if ident not in DOCUMENTS:continue
            if (ident in owned or who!="lucia" or r["list"]!=1 or r["parent_guid"]!=root or
                    r["slot"]!=gyms.SLOT_DOCUMENT or main["qty"][r["pos"]]!=1 or
                    guns._column(invs[0][money.K_MAIN][money.K_FLAG],True)[r["pos"]] is not False):
                raise fl.FeatureError("inventory_damaged")
            owned.add(ident)
    return text,invs,views,main,root,owned


def snapshot(save):
    try:
        text,_,_,main,_,owned=inspect(save)
        revision=hashlib.sha256(text).hexdigest()
        capacity=money.item_cap(main["items_n"],items.ITEM_MAX,items.ITEM_HEADROOM,"lucia")-main["items_n"]
        rows=[]
        for ident,name in DOCUMENTS.items():
            row=dict(name=name,owned=ident in owned)
            if ident not in owned and capacity>0:
                row["control"]=dict(section=SECTION,path=PREFIX+f"{ident:08x}",mode=MODE,label="Add waiver document",recordName=name,
                                    type="boolean",value=False,expected=revision)
            rows.append(row)
        return dict(rows=rows,capacity=max(0,capacity))
    except READ_ERRORS:
        return dict(rows=[],problem="Range waiver document layout could not be verified.")


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();save=fl.Save(raw)
        old=snapshot(fl.Save(original));current=snapshot(save)
        offered={r["control"]["path"]:r["control"] for r in old["rows"] if "control" in r}
        ready={r["control"]["path"]:r["control"] for r in current["rows"] if "control" in r}
        selected=[]
        for c in changes:
            path=c["path"];item=offered.get(path)
            if c["section"]!=SECTION or not item or c["value"] is not True or c["expected"]!=item["expected"]:
                raise error("stale_field","Review the missing waiver document again.")
            ident=int(path.removeprefix(PREFIX),16)
            if ident in selected or ready.get(path,{}).get("recordName")!=item["recordName"]:
                raise error("bad_request","Choose each missing waiver only once. Another edit may have changed it.")
            selected.append(ident)
        if len(selected)>current.get("capacity",0):raise error("not_editable","Inventory space for these documents is unavailable.")
        text,invs,views,main,root,owned=inspect(save)
        other=money._inventory(text,1)["used"]
        updated=text
        for ident in selected:
            updated,parent=money._parent_index(updated,0,root)
            values=money._inventory(updated,0)
            values["used"].update(other)
            updated,_,_=money._add_row(updated,0,values,parent,ident,gyms.SLOT_DOCUMENT,1)
        save.set_text(fl.INVENTORY,updated);built=save.build();parsed=fl.Save(built)
        _,new_invs,new_views,new_main,_,new_owned=inspect(parsed)
        if (new_owned!=owned|set(selected) or new_invs[1]!=invs[1] or
                any(new_views["lucia"]["by_guid"].get(guid)!=row for guid,row in views["lucia"]["by_guid"].items()) or
                new_main["qty"][:len(main["qty"])]!=main["qty"] or new_main["items_n"]!=main["items_n"]+len(selected) or
                parsed.secs!=save.secs):
            raise fl.FeatureError("verify_failed")
        stage._commit(built,SECTION,PREFIX,"Shooting range waiver documents",len(owned),len(new_owned))
        return [DOCUMENTS[i]+" · Document added" for i in selected]
    except READ_ERRORS as exc:
        raise error("not_editable","The range waiver documents could not be verified. Nothing applied.") from exc
