"""Recover original phone inventory items independently of active phone settings."""
from collections import defaultdict, Counter

import featurelib as fl
import guns
import money
import phone_cases
import root_inventory

MODE='phone_item_recovery'
SECTION=fl.hexid(guns.SEC)
PREFIX='/phone_item_recovery/'
RINGTONE=0x02ce3956
WALLPAPER=0x848f6ebb
TINT=0xd22a3d23
CATALOG={
    'lucia':{0x559c163e:('Original ringtone 03',RINGTONE),0x6ad98804:('Original wallpaper 05',WALLPAPER),
             0x176b1b7d:('Home background',WALLPAPER),0x40a6167d:('Original tint 009',TINT),0x37607792:('Original tint 010',TINT)},
    'jason':{0x645db3c1:('Original ringtone 02',RINGTONE),0xd0b953ca:('Original wallpaper 01',WALLPAPER),
             0xac16f4d6:('Home background',WALLPAPER),0x40a6167d:('Original tint 009',TINT)},
}
READ_ERRORS=phone_cases.READ_ERRORS


def snapshot(save):
    try:
        invs,states,parents=phone_cases.inspect(save)
        guids=Counter(g for inv in invs for key in guns.LISTS for g in guns._column(inv[key][money.K_GUID],False))
    except READ_ERRORS:invs,states,parents,guids=None,{},{},{}
    rows=[]
    for who,items in CATALOG.items():
        for ident,(label,slot) in items.items():
            row=dict(owner=who,label=label,state='Unknown')
            if who in parents:
                state=states[who];parent=parents[who];n=guns.NTH[who]
                matches=[r for r in state.view['rows'] if r['item']==ident]
                wrong_owner=any(ident not in CATALOG[other] and any(r['item']==ident for r in st.view['rows']) for other,st in states.items() if other!=who)
                if wrong_owner or guids[parent]!=1:row['reason']='Saved phone inventory identity could not be verified.'
                elif matches:
                    r=matches[0];qty=guns._column(invs[n][money.K_MAIN][money.K_QTY],False)
                    valid=(len(matches)==1 and r['list']==1 and r['parent_guid']==parent and r['slot']==slot and qty[r['pos']]==1
                           and state.eq.get(r['guid']) is False and not state.kids.get(r['guid']) and guids[r['guid']]==1)
                    if valid:row['state']='Present'
                    else:row['reason']='Existing phone item has an unexpected layout.'
                else:
                    row['state']='Missing'
                    row['control']=dict(mode=MODE,section=SECTION,path=PREFIX+who+'/'+fl.hexid(ident),type='boolean',value=False,
                        expected=[0,f'{parent & 0xffffffffffffffff:016x}'],label='Recover '+label,recordName=label,owner=who)
            else:row['reason']='Saved phone container could not be verified.'
            rows.append(row)
    return rows


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();old=snapshot(fl.Save(original));current=snapshot(fl.Save(raw))
        def fields(rows):return {r['control']['path']:r['control'] for r in rows if 'control' in r}
        offered,ready=fields(old),fields(current);_,_,parents=phone_cases.inspect(fl.Save(raw))
        chosen=defaultdict(list);names=[];selected=set()
        for c in changes:
            path=c['path'];control=offered.get(path)
            if not control or c['section']!=SECTION or c['expected']!=control['expected'] or type(c['expected'][0]) is not int or control!=ready.get(path):
                raise error('stale_field','Review the missing phone item again.')
            if c['value'] is not True or path in selected:raise error('bad_value','Choose each missing phone item once.')
            selected.add(path);who=control['owner'];ident=int(path.rsplit('/',1)[1],16);label,slot=CATALOG[who][ident]
            chosen[who,slot].append(ident);names.append(f'{who.title()} · {label} · Recover unequipped item')
        built=raw
        for (who,slot),ids in chosen.items():
            built=root_inventory.append(built,who,ids,slot,CATALOG[who],parent=parents[who],parent_scoped=True)
        if not chosen:return []
        after=snapshot(fl.Save(built))
        for before,new in zip(current,after,strict=True):
            path=before.get('control',{}).get('path');expected='Present' if path in selected else before['state']
            if new['state']!=expected:raise fl.FeatureError('verify_failed')
        stage._commit(built,SECTION,PREFIX,'Original phone inventory',None,names)
        return names
    except READ_ERRORS as exc:
        raise error('not_editable','Saved phone item recovery could not be verified. No changes applied.') from exc
