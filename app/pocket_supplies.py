"""Exact quantities for verified pocket consumables and collectible stacks."""
from collections import defaultdict
import re

import consumables as cs
import featurelib as fl
import guns
import items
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
COLLECTIBLES={0xfceaca6e:("Gold Doubloon",4),0x11fc3a9d:("Meteorite",5)}
SPECIAL_JEWELRY={
    0xfb475529:('Crowex Watch','Special jewelry',10),
    0x0984f1a4:('Vangelico Ring','Special jewelry',10),
    0x1eb41c02:('Covgari Plate Chain','Special jewelry',10),
    0x2cfab88f:('Amethyst Necklace','Special jewelry',10),
    0xae3a3b10:('Fuego Necklace · Variant 005','Special jewelry',10),
    0xb47d4796:('Fuego Necklace · Variant 006','Special jewelry',10),
    0xc1b6e209:('Buffalo Skull Chain','Special jewelry',10),
    0xd8010e9d:('Novak Watch','Special jewelry',10),
    0x5dfb9ad8:('Gold Blammer','Special jewelry',10),
    0xd8fa9db4:('Diamond Ring','Special jewelry',10),
    0x2d4e4656:('Special jewelry 011','Special jewelry',10),
    0x69ed8f60:("Miss Mojo's Diamond Dog Collar",'Special jewelry',10),
}
CATALOGUE_DOCUMENTS={
    0x33d398af:('Bottled Note 6','Catalogue documents',1),
    0x8352c629:('Untranslated document · 02','Catalogue documents',1),
    0xad3b127e:('Treasure hunt map','Catalogue documents',1),
}
OPTIONAL={
    0xafe9dbaa:('Acid Baggie','Goods',10),
    0xf60e30db:('Rare Cuban Champagne','Goods',1),
    0x61e925fc:('Club VIP Pass','Documents',2),
    0x0216c468:('ScaredShit! Show Card','Documents',1),
    0x93006584:('La Costa Hotel Card','Documents',1),
    0x57bfc3ae:("The Wizard's Ruin",'Documents',1),
    0x7433d770:('Killer Prom','Documents',1),
    0xdd2402eb:('Highlanded','Documents',1),
    0xebc6ed63:('Outback Gas Junkie','Documents',1),
    0xf4cb69f2:('Humanity vs Space','Documents',1),
    0x756ec16a:('Goodnight, Dollface, Goodnight','Documents',1),
    0x27859bb9:('Badlands Revenge','Documents',1),
    0x30671095:('Business Card','Documents',1),
    0x3e383b8c:('Old Photo · Discovery','Documents',1),
    0xfc26258e:('Old Dossier · Puzzle','Documents',1),
    0xc9e2410b:('Old Photo · Puzzle','Documents',1),
    0xef431f14:('Old Note','Documents',1),
    0xb7aecf48:("No Flusher's Note",'Documents',1),
    0xf80db9e1:('The Steel Drop Card','Documents',1),
    0xb1e79a9e:('Old Photo · Secret','Documents',1),
    0xf729d944:('Drawing by Tomás','Documents',1),
    0x6dcfb5ca:('Bottled Note 2','Documents',1),
    0x51c0bd1a:('Bottled Note 3','Documents',1),
    0x65b2166b:('Bottled Note 4','Documents',1),
    0xa615fa32:('Bottled Note 5','Documents',1),
    0x9537a293:('Bottled Note 1','Documents',1),
    0x8eaf02e9:('Old Scrapbook','Documents',1),
    0x89772893:('Photo 2','Documents',1),
    0xc2dcc479:('Photo 3','Documents',1),
    0x81a2c746:('Photo 4','Documents',1),
    0x335fdd2b:('Watch Guard Logbook 2','Documents',1),
    0x900e3256:('Watch Guard Logbook 3','Documents',1),
    0xae625b4b:('Watch Guard Logbook 1','Documents',1),
    0x5f1f5ae2:('Old Band T-Shirt for Jason','Story items',1),
    0xbd6e8542:('Bracelet for Lucia','Story items',1),
    0x2f8097e5:('Blackmail Data','Valuables',10),
    0x6fd2d455:('Cell Phone','Valuables',10),
    0x8db5310b:('Credit Card','Valuables',10),
    0x7572a56f:('Data','Valuables',10),
    0x42356b56:('Diamond Chain','Valuables',1),
    0x84443a8f:('Financial Data','Valuables',10),
    0xb705af17:('Gems','Valuables',5),
    0x11b6ea1e:('Personal Data','Valuables',10),
    0x84648fa4:('Smart Phone','Valuables',99),
    0x8c3a2101:('VIP Data','Valuables',10),
    **SPECIAL_JEWELRY,
    **CATALOGUE_DOCUMENTS,
}
assert len(OPTIONAL)==60 and not OPTIONAL.keys() & (CAPS.keys()|COLLECTIBLES.keys())
STORAGE_MAX=(1<<63)-1


def _collectible(inventories,who,item,view=None):
    """One unique, unequipped pocket stack. No ambiguous non-pocket copies or children."""
    inv=inventories[guns.NTH[who]]
    view=view if view is not None else guns._view(inv,who)
    matches=[r for r in view['rows'] if r['item']==item]
    if inv[money.K_MAIN][money.K_QTY].get('$content')!='int64_array':
        raise fl.FeatureError('collectible_pocket_layout')
    if not matches:return None
    if len(matches)!=1:raise fl.FeatureError('collectible_pocket_layout')
    row=matches[0];guid=row['guid'];pos=row['pos']
    if (row['list']!=1 or row['slot']!=cs.POCKET or row['parent_guid']!=view['root'] or
            any(r['parent_guid']==guid for r in view['rows']) or
            sum(g==guid for other in inventories for key in guns.LISTS
                for g in guns._column(other[key][money.K_GUID],False))!=1):
        raise fl.FeatureError('collectible_pocket_layout')
    qty=guns._column(inv[money.K_MAIN][money.K_QTY],False)[pos]
    flag=guns._column(inv[money.K_MAIN][money.K_FLAG],True)[pos]
    if flag or not 1<=qty<=STORAGE_MAX:raise fl.FeatureError('collectible_pocket_layout')
    return dict(pos=pos,guid=guid,qty=qty)


def _collectible_expected(row):
    return [str(row['qty']),f"{row['guid'] & 0xffffffffffffffff:016x}"] if row else ['0',None]


def _label(item):
    return OPTIONAL[item][0] if item in OPTIONAL else COLLECTIBLES[item][0] if item in COLLECTIBLES else cs.LABEL[item]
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
    result={"owners":{},"items":[],"collectibles":[]}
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
    for item,(label,observed) in COLLECTIBLES.items():
        row=dict(label=label,observed=observed,owners={})
        for who in guns.NTH:
            try:
                if inventories is None:raise fl.FeatureError('collectible_pocket_layout')
                expected=_collectible_expected(_collectible(inventories,who,item))
                row['owners'][who]=dict(section=SECTION,path=PREFIX+who+'/'+fl.hexid(item),mode=MODE,
                    type='integer',value=expected[0],expected=expected,cap=str(STORAGE_MAX),
                    collectiblePocket=True,label=label+' · '+who.title())
            except READ_ERRORS:row['owners'][who]=None
        result['collectibles'].append(row)
    return result


def optional_snapshot(save):
    """The catalogue items are separate from regular supplies and pickups."""
    try:
        _,inventories=_inventories(save)
    except READ_ERRORS:inventories=None
    views={}
    for who,n in guns.NTH.items():
        try:views[who]=guns._view(inventories[n],who)
        except READ_ERRORS:views[who]=None
    rows=[]
    for item,(label,group,cap) in OPTIONAL.items():
        row=dict(label=label,group=group,cap=cap,owners={},catalogueOnly=item in SPECIAL_JEWELRY or item in CATALOGUE_DOCUMENTS)
        for who,view in views.items():
            try:
                if view is None:raise fl.FeatureError('collectible_pocket_layout')
                expected=_collectible_expected(_collectible(inventories,who,item,view))
                row['owners'][who]=dict(section=SECTION,path=PREFIX+who+'/'+fl.hexid(item),mode=MODE,
                    type='integer',value=expected[0],expected=expected,cap=cap,optionalPocket=True,
                    label=label+' · '+who.title(),recordName=label+' · '+who.title())
            except READ_ERRORS:row['owners'][who]=None
        rows.append(row)
    return rows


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
    missing_collectibles=defaultdict(list)
    states={}
    seen=set()
    for change in changes:
        path=re.fullmatch(PREFIX+r"(lucia|jason)/([0-9a-f]{8})",change["path"])
        if change["section"]!=SECTION or not path:
            raise error("not_editable","Choose a verified pocket item.")
        who,key=path.groups()
        item=int(key,16)
        if (item not in CAPS and item not in COLLECTIBLES and item not in OPTIONAL) or (who,item) in seen:
            raise error("bad_request","Choose each verified pocket item once.")
        seen.add((who,item))
        expected=change["expected"]
        collectible=item in COLLECTIBLES or item in OPTIONAL
        if collectible:
            before=_collectible_expected(_collectible(old_invs,who,item))
            current=_collectible_expected(_collectible(current_invs,who,item))
        else:
            if who not in states:
                states[who]=(cs._State(old_invs[guns.NTH[who]],who),cs._State(current_invs[guns.NTH[who]],who))
            old,now=states[who]
            before,current=_expected(old,item),_expected(now,item)
        if type(expected) is not list or len(expected)!=2 or type(expected[0]) is not type(before[0]) or expected!=before:
            raise error("stale_field","Reload the saved pocket quantity before editing.")
        if expected!=current:
            raise error("bad_request","Another edit changed this pocket item. Review the selection separately.")
        value=change["value"]
        limit=OPTIONAL[item][2] if item in OPTIONAL else STORAGE_MAX if collectible else CAPS[item]
        if type(value) not in (int,str) or not re.fullmatch(r"[0-9]{1,19}",str(value)) or not 1<=int(value)<=limit:
            raise error("bad_value","Enter a positive whole quantity within the saved integer range." if item in COLLECTIBLES else f"Enter a whole quantity from 1 to {limit}.")
        count=int(value)
        old_count=int(expected[0])
        if count==old_count:
            continue
        picks[who][item]=count
        expected_by_owner[who][item]=old_count
        if not old_count:
            if collectible:missing_collectibles[who].append(item)
            else:missing[who].append(key)
    if not any(picks.values()):
        return
    added=cs.apply(raw,dict(missing))[0] if missing else raw
    for who,ids in missing_collectibles.items():
        added=items.add_pocket_rows(added,who,ids,qty=1)[0]
    save=fl.Save(added)
    section_index=saved.index(cs.SEC)
    if len(save.secs)!=len(saved.secs) or any(a!=b for i,(a,b) in enumerate(zip(saved.secs,save.secs)) if i!=section_index):
        raise fl.FeatureError("verify_failed")
    text=save.text(cs.SEC)
    top,invs=guns._inventories(text)
    quantities={}
    for who,requested in picks.items():
        nth=guns.NTH[who]
        state=cs._State(invs[nth],who) if any(item in CAPS for item in requested) else None
        edits={}
        for item,count in requested.items():
            row=_collectible(invs,who,item) if item in COLLECTIBLES or item in OPTIONAL else state.rows[item]
            if row is None:raise fl.FeatureError('verify_failed')
            if row['qty']!=count:edits[row['pos']]=(row['qty'],count)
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
        if any(item in CAPS for item in wanted):
            before=cs._State(current_invs[nth],who)
            after=cs._State(final_invs[nth],who)
            if any(after.value(item)!=wanted.get(item,before.value(item)) for item in CAPS):
                raise fl.FeatureError("verify_failed")
        for item,count in wanted.items():
            if item not in COLLECTIBLES and item not in OPTIONAL:continue
            before=_collectible(current_invs,who,item)
            after=_collectible(final_invs,who,item)
            if not after or after['qty']!=count or before and before['guid']!=after['guid']:
                raise fl.FeatureError('verify_failed')
    save.set_text(cs.SEC,text)
    built=save.build()
    if fl.Save(built).secs!=save.secs:
        raise fl.FeatureError("verify_failed")
    stage._commit(built,SECTION,PREFIX,"Pocket quantities",
                  {who:{_label(k):str(v) if k in COLLECTIBLES else v for k,v in items.items()} for who,items in expected_by_owner.items()},
                  {who:{_label(k):str(v) if k in COLLECTIBLES else v for k,v in items.items()} for who,items in picks.items()})
