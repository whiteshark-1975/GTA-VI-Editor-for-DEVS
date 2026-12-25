"""Shared safehouse stock, independently of personal pocket item copies."""
from collections import Counter
import re

import consumables as cs
import featurelib as fl
import guns
import money
import reward_documents as documents
import root_inventory

MODE='safehouse_stock'
SECTION=fl.hexid(guns.SEC)
PREFIX='/safehouse_stock/'
CONTAINER=0x7b3e590a
CONTAINER_SLOT=0x28e5e6dc
SLOT=0xd140c7b7
MAXIMUM=(1<<63)-1
READ_ERRORS=documents.READ_ERRORS
CATALOG={
    0x9a004546:('Barracho Beer','drink',1,True,False),
    0xa3e67035:('Dreich Pilsner','drink',1,False,False),
    0xa8b4c17a:('Lavazas Beer','drink',2,False,False),
    0x1b00d542:('Logger Beer','drink',1,False,False),
    0x367de062:('Patriot Beer','drink',1,False,False),
    0x644970a6:('Pindayho Beer','drink',1,False,False),
    0xf6267653:('Pißwasser Pilsner','drink',1,True,False),
    0xbd76596e:('Stronzo Beer','drink',1,True,False),
    0x6ce9804c:('Pißwasser Can','drink',1,False,False),
    0xa97b9828:('Pißwasser 6-Pack','drink',1,True,False),
    0x0c6e5db4:('Patriot 6-Pack','drink',1,True,False),
    0xaef4a2d2:('Logger 6-Pack','drink',1,True,False),
    0xe7db948f:('Barracho 6-Pack','drink',1,True,False),
    0x1b91fbfb:('Lavazas 6-Pack','drink',1,True,False),
    0x5377ebc6:('Pindayho 6-Pack','drink',1,True,False),
    0x559c7b9f:('Protein Shake','drink',1,False,True),
    0x507f402d:('Champagne','drink',1,True,False),
    0xdd0ac33a:('La Nuit Étoilée Champagne','drink',1,True,False),
    0xd36b5c2b:('Coffee Grounds','drink',1,True,False),
    0x980a7e5e:('Coffee · High tier','drink',1,True,False),
    0x08c43c79:('Coffee · Low tier 1','drink',1,True,False),
    0xf6f998e4:('Coffee · Low tier 2','drink',1,True,False),
    0x422829a1:('Coffee · Middle tier','drink',1,True,False),
    0xeb2f2d22:('Coffee · Mug','drink',1,False,False),
    0xf1141769:('Sprunk Fuel Soda','drink',1,False,False),
    0x258b0101:('Smoothie','drink',1,True,False),
    0x24e8ffc5:('Blitz Berry Smoothie','drink',1,False,True),
    0xb6332257:('Blitz Green Smoothie','drink',1,False,True),
    0xc16ec68a:('Soda Bottle','drink',1,True,False),
    0x74d97430:('eCola Soda','drink',1,False,False),
    0x3f9c09b6:('Sprunk Soda','drink',1,False,False),
    0x40e3c482:('CBD Soda','drink',1,False,True),
    0x69bc5388:('Rainé Water','drink',1,False,False),
    0x2a91a3b2:('Macbeth Whiskey','drink',1,True,False),
    0x2e232a99:('Red: Crimson Harlot','drink',1,False,False),
    0xef98fd0e:("Bam's Buns",'food',1,True,False),
    0x9acf60dc:('Granola Bar','food',1,True,False),
    0x016f1802:('Candybox Milk Chocolate','food',2,False,False),
    0x306775f6:('Meteorite Bar','food',1,False,False),
    0x8c89f165:('Angel-Os','food',1,False,False),
    0x36e74621:('Muesli','food',1,False,False),
    0x590ff684:('Bocadillos Chips','food',1,False,False),
    0xc2af49a0:("Flaming O's Chili Chips",'food',1,True,False),
    0xf3b3957b:('Maize Balls','food',1,True,False),
    0x1bfbee46:('Phat Chips','food',1,True,False),
    0xe4679774:('Quads Chips','food',2,False,False),
    0xa73aaf14:('Belial Hot Sauce','food',1,True,False),
    0xb8399391:('Glazed Donut','food',1,True,False),
    0x835296dd:('Empanada','food',1,True,False),
    0x2beda44a:('Fuel Tank Protein Bar','food',1,False,False),
    0xfb46c2fd:('Throb Protein Bar','food',1,False,False),
    0xf7680b7a:('Apple','food',1,False,False),
    0x342c6fb4:('Hot Dog','food',1,True,False),
    0x5cfd3336:('Mac and Cheese','food',1,False,False),
    0x084e4017:('Cheese Pasta','food',1,True,False),
    0xb34b51f9:('Sandwich','food',1,False,False),
    0x11b52f05:('Adrenaline','pocket',1,True,False),
    0x3c9c3511:('Cigarettes','pocket',1,True,False),
    0x2c9435b6:('Macizo Cigar','pocket',1,True,False),
    0xd2801c3f:('First Aid Kit','pocket',1,True,False),
    0x71368dcf:('Energy Bar','pocket',1,True,False),
    0x06210773:('Vitality Manifestick','pocket',1,True,False),
    0x38586be1:('Pure Manifestick','pocket',1,True,False),
    0x2d06662e:('Zombix','pocket',1,False,False),
    0x5d2bdb2e:('Trauma Kit','pocket',1,True,False),
    0xdbeca8c0:('Driip Vape','pocket',1,True,False),
    0xa6d437af:('Veterinary Pills','pocket',1,True,False),
}
assert len(CATALOG)==67 and sum(not extra for _,_,_,extra,_ in CATALOG.values())==28


def inspect(save):
    invs,views,parents=documents.inspect(save);view=views['lucia'];inv=invs[guns.NTH['lucia']]
    shared=parents.get('shared');matches=[(who,r) for who,v in views.items() for r in v['rows'] if r['item']==CONTAINER]
    if shared is None or len(matches)!=1 or inv[money.K_MAIN][money.K_QTY].get('$content')!='int64_array':
        raise fl.FeatureError('safehouse_layout')
    who,row=matches[0];pos=row['pos'];parent=row['guid'];qty=guns._column(inv[money.K_MAIN][money.K_QTY],False);flags=guns._column(inv[money.K_MAIN][money.K_FLAG],True)
    guids=Counter(g for other in invs for key in guns.LISTS for g in guns._column(other[key][money.K_GUID],False))
    if (who!='lucia' or row['list']!=1 or row['slot']!=CONTAINER_SLOT or row['parent_guid']!=shared
            or qty[pos]!=1 or flags[pos] is not False or guids[parent]!=1):
        raise fl.FeatureError('safehouse_layout')
    children={r['parent_guid'] for r in view['rows']};stock={}
    for ident in CATALOG:
        # Same item IDs in another container, including either pocket, are independent.
        found=[r for r in view['rows'] if r['item']==ident and r['parent_guid']==parent]
        if not found:stock[ident]=None;continue
        r=found[0];count=qty[r['pos']] if r['list']==1 else None
        if (len(found)!=1 or r['list']!=1 or r['slot']!=SLOT or flags[r['pos']] is not False or r['guid'] in children
                or guids[r['guid']]!=1 or type(count) is not int or not 1<=count<=MAXIMUM):
            stock[ident]=False;continue
        stock[ident]=r|{'qty':count}
    return parent,stock,invs


def snapshot(save):
    try:parent,stock,_=inspect(save)
    except READ_ERRORS:parent,stock=None,{}
    rows=[]
    for ident,(label,kind,suggested,extra,one) in CATALOG.items():
        row=dict(label=label,kind=kind,suggestion=suggested,optional=extra,cap=str(1 if one else MAXIMUM),state='Unknown')
        if parent is not None and stock[ident] is not False:
            record=stock[ident];count=record['qty'] if record else 0
            row.update(state='Present' if record else 'Missing',control=dict(mode=MODE,section=SECTION,path=PREFIX+fl.hexid(ident),
                type='integer',label=label,recordName=label,value=str(count),cap=row['cap'],collectiblePocket=True,
                expected=[str(count),f"{record['guid'] & 0xffffffffffffffff:016x}" if record else None,f'{parent & 0xffffffffffffffff:016x}']))
        rows.append(row)
    return rows


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();saved=fl.Save(raw);before={r['control']['path']:r for r in snapshot(fl.Save(original)) if 'control' in r}
        current={r['control']['path']:r for r in snapshot(saved) if 'control' in r};parent,stock,_=inspect(saved)
        wanted={};missing=[]
        for c in changes:
            row=before.get(c['path'])
            if not row or row!=current.get(c['path']) or c['section']!=SECTION or c['expected']!=row['control']['expected']:
                raise error('stale_field','Review the saved safehouse stock before editing.')
            key=int(c['path'].removeprefix(PREFIX),16);value=c['value']
            if key in wanted or type(value) not in (int,str) or not re.fullmatch(r'[0-9]{1,19}',str(value)) or not 1<=int(value)<=int(row['cap']):
                raise error('bad_value','Choose each stock item once and enter a positive quantity within its limit.')
            if stock[key] and int(value)==stock[key]['qty']:raise error('bad_value','Choose a different quantity.')
            if not stock[key]:missing.append(key)
            wanted[key]=int(value)
        built=root_inventory.append(raw,'lucia',missing,SLOT,CATALOG,parent=parent,parent_scoped=True) if missing else raw
        save=fl.Save(built);after_parent,after_stock,invs=inspect(save)
        if after_parent!=parent:raise fl.FeatureError('verify_failed')
        edits={};effects=[]
        for key,value in wanted.items():
            row=after_stock[key];old=stock[key]
            if not row or old and row['guid']!=old['guid'] or row['qty']!=(old['qty'] if old else 1):raise fl.FeatureError('verify_failed')
            if row['qty']!=value:edits[row['pos']]=(row['qty'],value)
            effects.append(f"{CATALOG[key][0]} · Safehouse stock {old['qty'] if old else 0} → {value}")
        if edits:
            text=save.text(guns.SEC);nth=guns.NTH['lucia'];changed=cs._set_quantities(text,nth,edits)
            top,new_invs=guns._inventories(changed);old_top,_=guns._inventories(text)
            if len(new_invs)!=len(invs) or {k:v for k,v in top.items() if k!=guns.K_INVS}!={k:v for k,v in old_top.items() if k!=guns.K_INVS}:
                raise fl.FeatureError('verify_failed')
            cs._only_quantities(invs[nth],new_invs[nth],edits)
            if any(a!=b for i,(a,b) in enumerate(zip(invs,new_invs,strict=True)) if i!=nth):raise fl.FeatureError('verify_failed')
            save.set_text(guns.SEC,changed);built=save.build()
        parsed=fl.Save(built);final_parent,final_stock,_=inspect(parsed)
        if (parsed.secs!=save.secs or final_parent!=parent or any(not final_stock[key] or final_stock[key]['qty']!=value or final_stock[key]['guid']!=after_stock[key]['guid'] for key,value in wanted.items())
                or any(a!=b for e,a,b in zip(saved.ents,saved.secs,parsed.secs,strict=True) if e[0]!=guns.SEC)):
            raise fl.FeatureError('verify_failed')
        stage._commit(built,SECTION,PREFIX,'Safehouse stock',None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','Saved safehouse stock could not be verified. No changes applied.') from exc
