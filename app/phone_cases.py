"""Missing-only phone case inventory from exact owner-specific catalogue definitions."""
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path

import featurelib as fl
import guns
import items
import item_swatches
import money
import root_inventory
import weaponunlocks

MODE='phone_case_grant'
SECTION=fl.hexid(guns.SEC)
PREFIX='/phone_case_grant/'
SLOT=0x851847c4
DEFAULTS={0x075e9cd4,0x840502d0}
# All 21 additional designs co-occurred in one file. This is inventory evidence only.
EXTRA_CASES=frozenset(int(x,16) for x in (
 '129d682d 8ee560b3 64270b37 bd913e1a 7fc1c26c 27cb9281 3999361c '
 '95a3d1ee 8ba43def e16b697c d38ecdc3 6aef3b55 5d409ff8 867bf26e '
 '78865683 a1c6a903 7e1ee04e 53a18b54 ab91bb3b fd1ade4c c76472e0').split())
CATALOG=Path(__file__).with_name('phone-cases.json')
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


@lru_cache(maxsize=1)
def catalogue():
    rows=json.loads(CATALOG.read_text(encoding='utf-8'))
    result={}
    for r in rows:
        ident=int(r['id'],16);who=r['owner'];sex={'lucia':'f','jason':'m'}[who]
        if r['id']!=fl.hexid(ident) or ident in result or fl.h(r['internal'])!=ident or not r['internal'].startswith('phone_mod_case_'+sex+'_') or not r['label']:
            raise ValueError('Invalid phone case catalogue')
        if r['price'] is not None and (type(r['price']) is not int or r['price']<0):raise ValueError('Invalid case price')
        kind=r['internal'].split('_')[4]
        result[ident]=dict(r,kind={'default':'Plain Color','color':'Plain Color','camo':'Camo','pattern':'Patterned','branded':'Branded'}[kind],observed=ident in DEFAULTS or ident in EXTRA_CASES)
    if len(result)!=44 or any(sum(r['owner']==who for r in result.values())!=22 for who in guns.NTH):raise ValueError('Incomplete phone case catalogue')
    return result


def inspect(save):
    if sum(e[0]==guns.SEC for e in save.ents)!=1:raise fl.FeatureError('items_layout')
    _,invs=guns._inventories(save.text(guns.SEC))
    states={who:items._State(invs[n],who) for who,n in guns.NTH.items()}
    parents={}
    for who,n in guns.NTH.items():
        state=states[who];view=state.view
        rows=[r for r in view['rows'] if r['item']==items.PHONE]
        if len(rows)!=1 or state.phone is None or rows[0]['guid']!=state.phone:continue
        qty=guns._column(invs[n][money.K_MAIN][money.K_QTY],False)
        if qty[rows[0]['pos']]!=1:continue
        parents[who]=state.phone
    return invs,states,parents


def snapshot(save):
    rows=[]
    try:
        invs,states,parents=inspect(save)
    except READ_ERRORS:
        invs,states,parents=None,{},{}
    try:unlocks=weaponunlocks._lists(save)[0]
    except READ_ERRORS:unlocks=None
    for ident,r in sorted(catalogue().items(),key=lambda x:(x[1]['owner'],x[1]['kind'],x[1]['label'])):
        who=r['owner'];row={k:r[k] for k in ('owner','label','kind','price','observed')};row['default']=ident in DEFAULTS;row['state']='Unknown';row['shopSwatch']=item_swatches.get(fl.hexid(ident))
        if invs is None or who not in parents:
            row['reason']='Saved phone container could not be verified.'
        else:
            state=states[who];parent=parents[who];matches=[(name,x) for name,st in states.items() for x in st.view['rows'] if x['item']==ident]
            if matches:
                owner,entry=matches[0]
                qty=guns._column(invs[guns.NTH[who]][money.K_MAIN][money.K_QTY],False)
                valid=(len(matches)==1 and owner==who and entry['list']==1 and entry['parent_guid']==parent and entry['slot']==SLOT and qty[entry['pos']]==1 and not state.kids[entry['guid']])
                row['state']='Owned' if valid else 'Unknown'
                if not valid:row['reason']='An existing case row has an unexpected owner or layout.'
            elif unlocks is None or ident in unlocks:
                row['reason']='Saved unlock records could not be verified for an inventory-only grant.'
            else:
                row['state']='Missing'
                row['control']=dict(mode=MODE,section=SECTION,path=PREFIX+who+'/'+fl.hexid(ident),type='boolean',value=False,
                                    expected=[0,f'{parent & 0xffffffffffffffff:016x}'],label='Add '+r['label'],recordName=r['label'],owner=who,price=r['price'],observed=r['observed'])
        rows.append(row)
    return dict(rows=rows)


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();old=snapshot(fl.Save(original));current=snapshot(fl.Save(raw))
        offered={r['control']['path']:r['control'] for r in old['rows'] if 'control' in r}
        ready={r['control']['path']:r['control'] for r in current['rows'] if 'control' in r}
        _,_,parents=inspect(fl.Save(raw))
        chosen=defaultdict(list);names=[];totals=defaultdict(int);unpriced=defaultdict(int);seen=set()
        for c in changes:
            path=c['path'];control=offered.get(path)
            if not control or c['section']!=SECTION or c['expected']!=control['expected'] or type(c['expected'][0]) is not int or control!=ready.get(path):
                raise error('stale_field','Review the missing phone case again. Another edit may have changed it.')
            if c['value'] is not True or path in seen:raise error('bad_value','Choose each missing case once.')
            seen.add(path);who=control['owner'];ident=int(path.rsplit('/',1)[1],16)
            chosen[who].append(ident);price=control['price']
            if price is None:unpriced[who]+=1
            else:totals[who]+=price
            names.append(who.title()+' · '+control['recordName']+' · Add unequipped case'+(' · Catalogue-based, in-game unverified' if not control['observed'] else ''))
        built=raw
        for who,ids in chosen.items():
            allowed={ident for ident,r in catalogue().items() if r['owner']==who}
            built=root_inventory.append(built,who,ids,SLOT,allowed,parent=parents[who])
        if not chosen:return []
        after={(r['owner'],r['label']):r['state'] for r in snapshot(fl.Save(built))['rows']}
        if any(after.get((who,catalogue()[ident]['label']))!='Owned' for who,ids in chosen.items() for ident in ids):
            raise fl.FeatureError('verify_failed')
        stage._commit(built,SECTION,PREFIX,'Owned phone cases',None,names)
        effects=[]
        for who,ids in chosen.items():
            note=f'{who.title()} · {len(ids)} cases · Listed price total ${totals[who]:,}'
            if unpriced[who]:note+=f' · {unpriced[who]} without listed price'
            effects.append(note+' · No charge')
        return effects+names
    except READ_ERRORS as exc:
        raise error('not_editable','The missing phone case rows could not be verified. No changes applied.') from exc
