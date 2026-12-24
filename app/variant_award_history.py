"""Verified dedicated variant award history, separate from owned weapons."""
from collections import defaultdict
from functools import lru_cache
import csv
import json
from pathlib import Path
import re

import featurelib as fl
import guns
import money
import variant_fields as vf
import weaponawards


MODE="variant_award_history"
SECTION=vf.SECTION
PREFIX="/variant_award_history/"
CATALOG=Path(__file__).with_name("variant-awards.json")
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


def generate(source):
    result={}
    awards=set()
    with source.open(encoding="utf-8-sig",newline="") as handle:
        for row in csv.DictReader(handle,delimiter="\t"):
            key,base,award=(int(row[k],16) for k in ("Kit ID","Base ID","Award ID"))
            linked=row["History recipe"]=="Linked"
            if (key in result or award in awards or key not in vf.CATALOG or vf.CATALOG[key][0]!=base
                    or row["History recipe"] not in ("Linked","Independent") or
                    linked!=(key in weaponawards.AWARDS) or linked and weaponawards.AWARDS[key][0]!=award):
                raise ValueError("Invalid dedicated variant award")
            price=int(row["Cash price"]) if row["Cash price"] else None
            if bool(row["Shop"]) != (price is not None) or price is not None and price<=0:
                raise ValueError("Invalid variant price")
            result[key]=dict(award=fl.hexid(award),linked=linked,shop=row["Shop"] or None,price=price)
            awards.add(award)
    if set(result)!=set(vf.CATALOG):
        raise ValueError("Incomplete variant catalogue")
    return {fl.hexid(key):value for key,value in sorted(result.items())}


@lru_cache(maxsize=1)
def catalog():
    result=json.loads(CATALOG.read_text(encoding="utf8"))
    if set(map(lambda key:int(key,16),result))!=set(vf.CATALOG):
        raise ValueError("Incomplete variant award catalogue")
    return result


def _pairs(view,inventory,key):
    """Exactly linked, one-unit kit rows on their canonical owned base."""
    base,slot=vf.CATALOG[key]
    rows={r["guid"]:r for r in view["rows"]}
    quantities=guns._column(inventory[money.K_MAIN][money.K_QTY],False)
    pairs=[]
    for kit in rows.values():
        if kit["item"]!=key or kit["list"]!=1 or kit["slot"]!=slot or quantities[kit["pos"]]!=1:
            continue
        parent=rows.get(kit["parent_guid"])
        if parent and (parent["item"],parent["list"],parent["parent_guid"],parent["slot"]) == (
                base,3,view["container"],guns.OWNED_SLOT):
            pairs.append([f"{parent['guid'] & 0xffffffffffffffff:016x}",f"{kit['guid'] & 0xffffffffffffffff:016x}",0])
    return pairs


def snapshot(data,ownership=None):
    save=fl.Save(data)
    meta=catalog()
    result={key:{} for key in meta}
    ownership=vf.fields(data) if ownership is None else ownership
    try:
        if sum(e[0]==guns.SEC for e in save.ents)!=1:
            raise fl.FeatureError("guns_layout")
        _,invs=guns._inventories(save.text(guns.SEC))
    except READ_ERRORS:
        invs=None
    for who,n in guns.NTH.items():
        view=None
        counts=None
        try:
            if invs is not None:
                view=guns._view(invs[n],who)
                award_rows=guns._award_ids(invs[n],missing_ok=True)
                if award_rows:
                    ids,amounts=award_rows
                    if len(ids)==len(set(ids)) and all(type(amount) is int and amount>0 for amount in amounts):
                        counts=dict(zip(ids,amounts,strict=True))
        except READ_ERRORS:
            pass
        for ident,record in meta.items():
            key,award=int(ident,16),int(record["award"],16)
            count=counts.get(award,0) if counts is not None else None
            offer=dict(count=count,linked=record["linked"])
            result[ident][who]=offer
            if count is None:
                offer["reason"]="Award history unavailable"
            elif count:
                offer["reason"]="Saved award history"
            elif record["linked"]:
                offer["reason"]="Handled by the linked variant recipe"
            elif vf.ownership(ownership.get(f"/variant_owner/{who}/{ident}")) is not True:
                offer["reason"]="Owned variant could not be verified"
            else:
                pairs=_pairs(view,invs[n],key)
                if len(pairs)!=1:
                    offer["reason"]="Canonical owned base and kit pair unavailable or ambiguous"
                    continue
                offer["control"]=dict(section=SECTION,path=PREFIX+who+"/"+ident,mode=MODE,
                                      type="boolean",value=False,expected=pairs[0],label="Record award history")
    return result


def apply(stage,original,changes,error):
    if not changes:
        return
    try:
        _apply(stage,original,changes,error)
    except READ_ERRORS as exc:
        raise error("not_editable",f"The variant award history could not be verified ({exc}). Nothing applied.") from exc


def _apply(stage,original,changes,error):
    before=snapshot(original)
    raw=stage.working_path.read_bytes()
    current=snapshot(raw)
    save=fl.Save(raw)
    text=save.text(guns.SEC)
    _,invs=guns._inventories(text)
    choices=defaultdict(list)
    views={}
    seen=set()
    for change in changes:
        match=re.fullmatch(PREFIX+r"(lucia|jason)/([0-9a-f]{8})",change["path"])
        if change["section"]!=SECTION or not match or change["value"] is not True:
            raise error("bad_value","Choose a missing independent variant award history entry.")
        who,key=match.groups()
        if (who,key) in seen:
            raise error("bad_request","Choose each missing history entry once.")
        seen.add((who,key))
        offered=before.get(key,{}).get(who,{}).get("control")
        now=current.get(key,{}).get(who,{}).get("control")
        expected=change["expected"]
        if (not offered or type(expected) is not list or len(expected)!=3 or type(expected[2]) is not int
                or offered["expected"]!=expected):
            raise error("stale_field","Review the owned variant and its missing award history again.")
        if not now or now["expected"]!=expected:
            raise error("bad_request","Another edit changed the owned variant or its award history. Review separately.")
        choices[who].append(int(catalog()[key]["award"],16))
    plans={}
    for who,awards in choices.items():
        views[who]=guns._view(invs[guns.NTH[who]],who)
        plans[who]=dict(rows=[],off=[],awards=awards)
    updated,_=guns._write_kits(text,invs,views,plans)
    _,after_invs=guns._inventories(updated)
    for who,awards in choices.items():
        old_ids,old_counts=guns._award_ids(invs[guns.NTH[who]])
        if guns._award_ids(after_invs[guns.NTH[who]])!=(old_ids+awards,old_counts+[1]*len(awards)):
            raise fl.FeatureError("verify_failed")
    save.set_text(guns.SEC,updated)
    built=save.build()
    if fl.Save(built).secs!=save.secs:
        raise fl.FeatureError("verify_failed")
    stage._commit(built,SECTION,PREFIX,"Independent variant award history",0,len(seen))


if __name__=="__main__":
    source=CATALOG.parent.parent/"local-knowledge/progress/variant-awards.tsv"
    CATALOG.write_text(json.dumps(generate(source),ensure_ascii=False,separators=(",",":")),encoding="utf8")
