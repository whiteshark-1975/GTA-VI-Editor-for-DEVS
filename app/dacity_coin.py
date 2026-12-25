"""DacityCoin shared inventory quantity, independent of wallet and awards."""
import re

import consumables as cs
import featurelib as fl
import guns
import money
import reward_documents as documents
import root_inventory

MODE='dacity_coin'
SECTION=fl.hexid(guns.SEC)
PATH='/dacity_coin/shared'
KEY=0x0662f5f3
SLOT=0xce548cf5
MAXIMUM=(1<<63)-1
assert fl.h('currency_crypto_coin_01')==KEY
READ_ERRORS=documents.READ_ERRORS


def inspect(save):
    invs,views,parents=documents.inspect(save);parent=parents.get('shared');inv=invs[guns.NTH['lucia']]
    if parent is None or inv[money.K_MAIN][money.K_QTY].get('$content')!='int64_array':
        raise fl.FeatureError('coin_layout')
    matches=[(who,r) for who,view in views.items() for r in view['rows'] if r['item']==KEY]
    if not matches:return parent,None,0,invs
    if len(matches)!=1:raise fl.FeatureError('coin_layout')
    who,row=matches[0];guid=row['guid'];pos=row['pos'];view=views['lucia']
    qty=guns._column(inv[money.K_MAIN][money.K_QTY],False)[pos];flag=guns._column(inv[money.K_MAIN][money.K_FLAG],True)[pos]
    if (who!='lucia' or row['list']!=1 or row['slot']!=SLOT or row['parent_guid']!=parent or flag is not False
            or type(qty) is not int or not 1<=qty<=MAXIMUM or any(r['parent_guid']==guid for r in view['rows'])
            or sum(g==guid for other in invs for key in guns.LISTS for g in guns._column(other[key][money.K_GUID],False))!=1):
        raise fl.FeatureError('coin_layout')
    return parent,row,qty,invs


def snapshot(save):
    try:
        parent,row,qty,_=inspect(save)
        expected=[str(qty),f"{row['guid'] & 0xffffffffffffffff:016x}" if row else None,f'{parent & 0xffffffffffffffff:016x}']
        return dict(state='Present' if row else 'Missing',control=dict(mode=MODE,section=SECTION,path=PATH,type='integer',
            label='DacityCoin balance',recordName='DacityCoin',value=str(qty),expected=expected,minimum='1',maximum=str(MAXIMUM)))
    except READ_ERRORS:
        return dict(state='Unknown',problem='Saved DacityCoin inventory layout could not be verified.')


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();saved=fl.Save(raw);before=snapshot(fl.Save(original));current=snapshot(saved)
        if len(changes)!=1:raise error('bad_value','Choose the DacityCoin balance once.')
        c=changes[0];control=before.get('control')
        if (not control or before!=current or c['section']!=SECTION or c['path']!=PATH or c['expected']!=control['expected']
                or type(c['expected'][0]) is not str):
            raise error('stale_field','Review the saved DacityCoin balance again.')
        value=c['value']
        if type(value) not in (int,str) or not re.fullmatch(r'[0-9]{1,19}',str(value)) or not 1<=int(value)<=MAXIMUM:
            raise error('bad_value','Enter a positive whole DacityCoin quantity within the signed 64-bit range.')
        wanted=int(value);parent,row,qty,_=inspect(saved)
        if wanted==qty:raise error('bad_value','Choose a different DacityCoin quantity.')
        built=raw if row else root_inventory.append(raw,'lucia',[KEY],SLOT,[KEY],parent=parent)
        save=fl.Save(built);after_parent,after_row,old_qty,invs=inspect(save)
        if after_parent!=parent or after_row is None or row and after_row['guid']!=row['guid'] or old_qty!=(qty if row else 1):
            raise fl.FeatureError('verify_failed')
        if wanted!=old_qty:
            text=save.text(guns.SEC);nth=guns.NTH['lucia'];edits={after_row['pos']:(old_qty,wanted)}
            changed=cs._set_quantities(text,nth,edits);top,new_invs=guns._inventories(changed);old_top,_=guns._inventories(text)
            if len(new_invs)!=len(invs) or {k:v for k,v in top.items() if k!=guns.K_INVS}!={k:v for k,v in old_top.items() if k!=guns.K_INVS}:
                raise fl.FeatureError('verify_failed')
            cs._only_quantities(invs[nth],new_invs[nth],edits)
            if any(a!=b for i,(a,b) in enumerate(zip(invs,new_invs,strict=True)) if i!=nth):raise fl.FeatureError('verify_failed')
            save.set_text(guns.SEC,changed);built=save.build()
        parsed=fl.Save(built);_,final_row,final_qty,_=inspect(parsed)
        if (parsed.secs!=save.secs or final_qty!=wanted or final_row['guid']!=after_row['guid']
                or any(a!=b for e,a,b in zip(saved.ents,saved.secs,parsed.secs,strict=True) if e[0]!=guns.SEC)):
            raise fl.FeatureError('verify_failed')
        effects=[f'DacityCoin · {qty} → {wanted}'+(' · Create shared inventory entry' if not row else '')]
        stage._commit(built,SECTION,PATH,'DacityCoin balance',str(qty),str(wanted))
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','Saved DacityCoin quantity could not be verified. No changes applied.') from exc
