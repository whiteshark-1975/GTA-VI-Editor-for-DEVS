"""Exact pocket quantities using the verified consumable inventory layout."""
from collections import defaultdict
import re

import consumables as cs
import featurelib as fl
import guns
import money


MODE = "pocket_supply"
SECTION = fl.hexid(cs.SEC)
PREFIX = "/pocket_supply/"
# Exact item IDs and stack limits in the Pocket slot of catalog_sp.
CAPS = {0x11b52f05:3, 0x2d06662e:5, 0x3c9c3511:40, 0x2c9435b6:3,
        0xdbeca8c0:3, 0xa1de5a95:3, 0x06210773:10, 0x38586be1:10,
        0x86c4f67d:5, 0x5d2bdb2e:10, 0xd2801c3f:10, 0x71368dcf:10,
        0xa6d437af:2, 0x98c9086d:10}
assert set(CAPS)==set(cs.MOST)
READ_ERRORS = (fl.FeatureError, fl.money.SaveError, ValueError, KeyError, TypeError, IndexError)


def _inventories(save):
    if sum(entry[0] == cs.SEC for entry in save.ents)!=1:
        raise fl.FeatureError("consumables_layout")
    return guns._inventories(save.text(cs.SEC))


def _expected(state,item):
    row=state.rows.get(item)
    return [row["qty"],f"{row['guid'] & 0xffffffffffffffff:016x}"] if row else [0,None]


def snapshot(save):
    """Keep unknown owner layouts distinct from verified empty pocket slots."""
    try:
        _,inventories=_inventories(save)
    except READ_ERRORS:
        inventories=None
    result={"owners":{},"items":[]}
    states={}
    for who,nth in guns.NTH.items():
        try:
            state=cs._State(inventories[nth],who) if inventories is not None else None
        except READ_ERRORS:
            state=None
        states[who]=state
        count=len(state.view["items"]) if state is not None else None
        result["owners"][who]={"free":None if count is None else money.item_cap(count,cs.ITEM_MAX,cs.ITEM_HEADROOM,who)-count}
    for _,item,most in cs.ALL:
        label=cs.LABEL[item]
        row=dict(label=label,cap=CAPS[item],refill=most,experimental=item in cs.EXP,owners={})
        for who,state in states.items():
            if state is None:
                row["owners"][who]=None
            else:
                expected=_expected(state,item)
                row["owners"][who]=dict(section=SECTION,path=PREFIX+who+"/"+fl.hexid(item),mode=MODE,
                                         type="integer",value=expected[0],expected=expected,cap=CAPS[item],
                                         label=label+" · "+who.title())
        result["items"].append(row)
    return result


def apply(stage, original, changes, error):
    """Append only requested absent rows, then set exact quantities in place."""
    if not changes:
        return
    try:
        _apply(stage,original,changes,error)
    except READ_ERRORS as exc:
        raise error("not_editable",f"The pocket inventory could not be verified ({exc}). Nothing applied.") from exc


def _apply(stage,original,changes,error):
    baseline=fl.Save(original)
    _,old_invs=_inventories(baseline)
    raw=stage.working_path.read_bytes()
    saved=fl.Save(raw)
    _,current_invs=_inventories(saved)
    picks=defaultdict(dict)
    expected_by_owner=defaultdict(dict)
    missing=defaultdict(list)
    states={}
    seen=set()
    for change in changes:
        path=re.fullmatch(PREFIX+r"(lucia|jason)/([0-9a-f]{8})",change["path"])
        if change["section"]!=SECTION or not path:
            raise error("not_editable","Choose a verified pocket consumable.")
        who,key=path.groups()
        item=int(key,16)
        if item not in CAPS or (who,item) in seen:
            raise error("bad_request","Choose each verified pocket consumable once.")
        seen.add((who,item))
        expected=change["expected"]
        if who not in states:
            states[who]=(cs._State(old_invs[guns.NTH[who]],who),cs._State(current_invs[guns.NTH[who]],who))
        old,now=states[who]
        if type(expected) is not list or len(expected)!=2 or type(expected[0]) is not int or expected!=_expected(old,item):
            raise error("stale_field","Reload the saved pocket quantity before editing.")
        if expected!=_expected(now,item):
            raise error("bad_request","Another edit changed this pocket supply. Review the selection separately.")
        value=change["value"]
        if type(value) not in (int,str) or not re.fullmatch(r"[0-9]{1,10}",str(value)) or not 1<=int(value)<=CAPS[item]:
            raise error("bad_value",f"Enter a whole quantity from 1 to {CAPS[item]}.")
        count=int(value)
        if count==expected[0]:
            continue
        picks[who][item]=count
        expected_by_owner[who][item]=expected[0]
        if not expected[0]:
            missing[who].append(key)
    if not any(picks.values()):
        return
    added=cs.apply(raw,dict(missing))[0] if missing else raw
    save=fl.Save(added)
    section_index=saved.index(cs.SEC)
    if len(save.secs)!=len(saved.secs) or any(a!=b for i,(a,b) in enumerate(zip(saved.secs,save.secs)) if i!=section_index):
        raise fl.FeatureError("verify_failed")
    text=save.text(cs.SEC)
    top,invs=guns._inventories(text)
    quantities={}
    for who,items in picks.items():
        nth=guns.NTH[who]
        state=cs._State(invs[nth],who)
        edits={state.rows[item]["pos"]:(state.value(item),count) for item,count in items.items() if state.value(item)!=count}
        quantities[nth]=edits
        if edits:
            text=cs._set_quantities(text,nth,edits)
    final_top,final_invs=guns._inventories(text)
    if len(final_invs)!=len(invs) or {k:v for k,v in top.items() if k!=guns.K_INVS}!={k:v for k,v in final_top.items() if k!=guns.K_INVS}:
        raise fl.FeatureError("verify_failed")
    for nth,(a,b) in enumerate(zip(invs,final_invs,strict=True)):
        if nth in quantities:
            cs._only_quantities(a,b,quantities[nth])
        elif a!=b:
            raise fl.FeatureError("verify_failed")
    for who,wanted in picks.items():
        nth=guns.NTH[who]
        before=cs._State(current_invs[nth],who)
        after=cs._State(final_invs[nth],who)
        if any(after.value(item)!=wanted.get(item,before.value(item)) for item in CAPS):
            raise fl.FeatureError("verify_failed")
    save.set_text(cs.SEC,text)
    built=save.build()
    if fl.Save(built).secs!=save.secs:
        raise fl.FeatureError("verify_failed")
    stage._commit(built,SECTION,PREFIX,"Pocket supply quantities",
                  {who:{cs.LABEL[k]:v for k,v in items.items()} for who,items in expected_by_owner.items()},
                  {who:{cs.LABEL[k]:v for k,v in items.items()} for who,items in picks.items()})
