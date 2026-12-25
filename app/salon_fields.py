"""Owner- and slot-verified nail salon replacements and repairs."""
import copy
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import barber
import featurelib as fl
import guns
import items
import money
import nails
import item_swatches

MODE="salon_edit"
SECTION=f"{barber.LOOKS:08x}"
PREFIX="/salon_edit/"
READ_ERRORS=(fl.FeatureError,money.SaveError,ValueError,TypeError,KeyError,IndexError)
WHO="lucia"


@lru_cache(maxsize=1)
def catalogue():
    rows=json.loads(Path(__file__).with_name("salon-labels.json").read_text(encoding="utf8"))
    result={}
    for key,(kind,label,size,design,variant) in rows.items():
        item=items.ITEMS[int(key,16)]
        if item['c']!='L' or int(item['s'],16)!=nails.KINDS[kind] or item['k']!=('nail_polish' if kind=='manicure' else 'toenail_polish') or item['l']!=1:
            raise fl.FeatureError("salon_catalogue")
        result[int(key,16)]=dict(id=key,kind=kind,name=label,size=size,design=design,variant=variant)
    return result


def inspect(raw):
    save=fl.Save(raw)
    if any(sum(e[0]==sec for e in save.ents)!=1 for sec in (money.SEC_INV,barber.LOOKS)):
        raise fl.FeatureError("salon_layout")
    inv=save.text(money.SEC_INV);looks=save.text(barber.LOOKS)
    _,invs=guns._inventories(inv);state=items._State(invs[guns.NTH[WHO]],WHO)
    records=barber._records(looks,WHO);cat=catalogue()
    if len({r['slot'] for r in records})!=len(records) or any(r['odd'] for r in records):
        raise fl.FeatureError("salon_layout")
    result={}
    for kind,slot in nails.KINDS.items():
        pool={k:v for k,v in cat.items() if v['kind']==kind}
        known_rows=[r for r in state.view['rows'] if r['slot']==slot]
        approved=nails._rows(state.view,slot)
        references=[(rec,i,kit) for rec in records for i,kit in enumerate(rec['kits']) if kit[0] in pool]
        count_by_id={ident:sum(kit[0]==ident for _,_,kit in references) for ident in pool}
        # Any occurrence outside the selected owner's known look records cannot be safely changed.
        exact=all(looks.count(b'0x%08x' % ident)==count for ident,count in count_by_id.items())
        rows_valid=all(r in approved and r['item'] in pool and r['list']==1 and r['parent_guid']==state.wardrobe and not state.kids.get(r['guid']) and items._column(invs[guns.NTH[WHO]][items.LISTS[0]][items.Q])[r['pos']]==1 for r in known_rows)
        ids={r['item'] for r in known_rows}
        equipped=[r for r in known_rows if state.eq.get(r['guid']) is True]
        worn={kit[0] for _,_,kit in references}
        coherent=exact and rows_valid and len(ids)==len(known_rows) and worn<=ids and all(sum(r['item']==ident for r in state.view['rows'])==1 for ident in ids)
        # All appearance references must point to the sole equipped item; leave unknown/unmatched layouts alone.
        linked=coherent and len(equipped)==1 and worn=={equipped[0]['item']} and bool(references) and len({r['slot'] for r,_,_ in references})==len(references)
        switch=linked and len(known_rows)==1
        keep=linked and len(known_rows)>1
        natural_clear=coherent and bool(known_rows) and (not references or (linked and kind=='manicure' and all(i>0 for _,i,_ in references)))
        result[kind]=dict(pool=pool,other_owned=state.have-ids,rows=known_rows,equipped=equipped,references=references,linked=linked,switch=switch,keep=keep,clear=natural_clear)
    return save,inv,looks,invs,state,result


def snapshot(raw):
    try:
        _,inv,looks,_,_,data=inspect(raw)
        expected=[hashlib.sha256(t).hexdigest() for t in (inv,looks)]
        output={}
        for kind,g in data.items():
            pool=g['pool'];rowids={r['item'] for r in g['rows']};worn={kit[0] for _,_,kit in g['references']};applied={r['item'] for r in g['equipped']}
            options=[dict(v,shopSwatch=item_swatches.get(v["id"]),owned=k in rowids,worn=k in worn,applied=k in applied,available=k not in g['other_owned']) for k,v in pool.items()]
            output[kind]=dict(options=options,rows=len(g['rows']),looks=len(g['references']),switch=g['switch'],keep=g['keep'],clear=g['clear'],
                current=[pool[i]['name'] for i in sorted(worn)],equipped=[pool[i]['name'] for i in sorted(applied) if i in pool])
        return dict(kinds=output,expected=expected)
    except READ_ERRORS:
        return dict(problem="Lucia’s saved nail records could not be verified.")


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();old,now=map(snapshot,(original,raw));picks={}
        for c in changes:
            kind=c['path'].removeprefix(PREFIX)
            if c['section']!=SECTION or c['path']!=PREFIX+kind or kind not in nails.KINDS or kind in picks or old.get('problem') or now.get('problem') or old['expected']!=now['expected'] or c['expected']!=old['expected']:
                raise error("stale_field","Review the saved nail records again. Appearance or inventory may have changed.")
            value=c['value'];g=old['kinds'][kind]
            if type(value) is not str or not (value=='clear' and g['clear'] or value=='keep' and g['keep'] or g['switch'] and value in {r['id'] for r in g['options'] if not r['owned'] and r['available']}):
                raise error("not_editable","Choose a verified linked polish or an available repair.")
            picks[kind]=value
        save,inv,looks,invs,state,groups=inspect(raw)
        plan=dict(swaps=[],inserts=[],drops=[],expected={},changed=[],skipped=[])
        # Group appearance modifications by saved look, retaining all other kits and state tokens.
        edits={};inventory_edits={};repair={};effects=[]
        for kind,value in picks.items():
            g=groups[kind];equipped=g['equipped'][0] if g['linked'] else None
            if value in ('clear','keep'):
                repair[kind]='none' if value=='clear' else f"{equipped['item']:08x}"
                if value=='clear':
                    for rec,i,kit in g['references']:edits.setdefault(rec['slot'],(rec,{}))[1][i]=None
                effects.append(f"Lucia · {nails.LABEL[kind]} · {len(g['rows'])-int(value=='keep')} inventory rows removed · {len(g['references']) if value=='clear' else 0} polish kits removed.")
            else:
                ident=int(value,16);inventory_edits[equipped['pos']]=ident
                for rec,i,kit in g['references']:edits.setdefault(rec['slot'],(rec,{}))[1][i]=ident
                effects.append(f"Lucia · {nails.LABEL[kind]} · {g['pool'][ident]['name']} · {len(g['references'])} matched appearance kits and one equipped inventory item replaced.")
        for slot,(rec,replacements) in edits.items():
            expected=[]
            for i,(ident,state_id,span,at) in enumerate(rec['kits']):
                new=replacements.get(i,ident)
                if new is None:
                    if i==0:raise fl.FeatureError("salon_layout")
                    plan['drops'].append((rec['kits'][i-1][2][1],span[1]))
                else:
                    expected.append((new,state_id))
                    if new!=ident:plan['swaps'].append((at,ident,new))
            plan['expected'][slot]=expected;plan['changed'].append(slot)
        updated_looks=barber._write_looks(looks,{WHO:plan});barber._verify_looks(looks,updated_looks,{WHO:plan})
        # Keep the existing row GUID, parent, EquippedFlags and quantity. Only replace its item ID.
        if inventory_edits:
            arr,_=fl.walk(inv,fl.CODE,fl.key(money.SEC_INV),items.K_INVS)
            a,_=fl.elements(inv,arr)[guns.NTH[WHO]]
            main,_=fl.member(inv,a,items.LISTS[0]);col,_=fl.member(inv,main,items.I)
            tokens=items._array_tokens(inv,col)
            for pos,ident in inventory_edits.items():tokens[pos]=str(ident).encode('ascii')
            updated_inv=items._rewrite_array(inv,col,tokens)
            old_doc=json.loads(inv);want=copy.deepcopy(old_doc)
            inv_list=want[fl.CODE][fl.key(money.SEC_INV)][items.K_INVS]
            expected_col=items._column(inv_list[guns.NTH[WHO]][items.LISTS[0]][items.I])
            for pos,ident in inventory_edits.items():expected_col[pos]=ident
            if json.loads(updated_inv)!=want:raise fl.FeatureError("verify_failed")
            items._State(guns._inventories(updated_inv)[1][guns.NTH[WHO]],WHO)
            save.set_text(money.SEC_INV,updated_inv)
        save.set_text(barber.LOOKS,updated_looks);built=save.build()
        if repair:built,_=nails.apply(built,{WHO:repair})
        new_save,_,final_looks,_,_,final=inspect(built)
        if final_looks!=updated_looks or any(a!=b for entry,a,b in zip(fl.Save(raw).ents,fl.Save(raw).secs,new_save.secs,strict=True) if entry[0] not in (money.SEC_INV,barber.LOOKS)):
            raise fl.FeatureError("verify_failed")
        for kind,value in picks.items():
            g=final[kind]
            if value=='clear' and (g['rows'] or g['references']) or value=='keep' and not g['switch'] or value not in ('clear','keep') and (not g['switch'] or g['equipped'][0]['item']!=int(value,16)):
                raise fl.FeatureError("verify_failed")
        stage._commit(built,SECTION,PREFIX,"Lucia nail salon",None,list(picks))
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","Saved nail inventory and appearance could not be verified. Nothing applied.") from exc
