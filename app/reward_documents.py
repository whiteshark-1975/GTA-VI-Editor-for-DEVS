"""Physical collection reward documents, separate from award history and service state."""
import featurelib as fl
import guns
import money
import gyms
import root_inventory
import weaponunlocks

MODE='reward_document'
SECTION=fl.hexid(guns.SEC)
PREFIX='/reward_document/'
WYMAN_UNLOCK=0x7441f71a
CRYSTAL=0x0dbbeca3
CRYSTAL_AWARD=0x6ab09730
CRYSTAL_LABEL='Rosebud\u2019s Crystal'
assert fl.h('valuable_rosebud_crystal_001')==CRYSTAL
PAINKILLERS=0x3adcab33
assert fl.h('mission_motel_painkillers_001')==PAINKILLERS
VOUCHER=0xdecf76cb
VOUCHER_SLOT=0xdf364e47
VOUCHER_AWARD=0x11eed6a4
assert fl.h('voucher_ie_broken_vehicle_mod_shop_gift_001')==VOUCHER
PERSONAL_REWARDS={CRYSTAL:(CRYSTAL_LABEL,'jason',CRYSTAL_AWARD,'valuable',0xdfb35a06),
                  PAINKILLERS:('Motel Painkillers','lucia',0x4587b532,'story item',0xdfb35a06),
                  VOUCHER:('Wasteland Off-Road Voucher','lucia',VOUCHER_AWARD,'voucher',VOUCHER_SLOT)}
DOCUMENTS={
    0x137c39e6:('Wyman Tow Service Card',0xb8a755da,gyms.SLOT_DOCUMENT,'shared'),
    0xd4a62854:('Old Dossier',0x153b31cb,0xdfb35a06,'personal'),
}
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


def inspect(save):
    if sum(e[0]==guns.SEC for e in save.ents)!=1:raise fl.FeatureError('items_layout')
    _,invs=guns._inventories(save.text(guns.SEC));views={who:guns._view(invs[n],who) for who,n in guns.NTH.items()}
    lucia=views['lucia'];parents={'personal':lucia['root']}
    shared=[r for r in lucia['rows'] if r['item']==gyms.PLAYER_ROOT]
    if len(shared)==1 and shared[0]['list']==1 and shared[0]['slot']==0xa1212100 and shared[0]['guid']==shared[0]['parent_guid']:
        pos=shared[0]['pos']
        if guns._column(invs[0][money.K_MAIN][money.K_QTY],False)[pos]==1 and guns._column(invs[0][money.K_MAIN][money.K_FLAG],True)[pos] is False:
            parents['shared']=shared[0]['guid']
    return invs,views,parents


def award_count(inv,ident):
    try:
        awards=guns._award_ids(inv,missing_ok=True)
        if awards is None:return None
        ids,counts=awards;matches=[c for k,c in zip(ids,counts,strict=True) if k==ident]
        if not matches:return 0
        return matches[0] if len(matches)==1 and type(matches[0]) is int and matches[0]>=0 else None
    except READ_ERRORS:return None


def personal_reward_snapshot(invs,views,ident):
    label,owner,award,kind,slot=PERSONAL_REWARDS[ident]
    location=owner.title()+('’s voucher inventory' if kind=='voucher' else '’s pocket')
    row=dict(name=label,location=location,owner=owner,state='Unknown',
             history={who:award_count(invs[n],award) if invs is not None else None for who,n in guns.NTH.items()})
    try:
        view=views[owner];parent=view['root'];inv=invs[guns.NTH[owner]]
        if parent is None or parent not in view['by_guid']:raise fl.FeatureError('items_layout')
        matches=[(who,r) for who,v in views.items() for r in v['rows'] if r['item']==ident]
        if matches:
            who,r=matches[0];guid=r['guid'];pos=r['pos']
            valid=(len(matches)==1 and who==owner and r['list']==1 and r['slot']==slot and r['parent_guid']==parent
                   and guns._column(inv[money.K_MAIN][money.K_QTY],False)[pos]==1
                   and guns._column(inv[money.K_MAIN][money.K_FLAG],True)[pos] is False
                   and not any(x['parent_guid']==guid for x in view['rows'])
                   and sum(g==guid for other in invs for key in guns.LISTS for g in guns._column(other[key][money.K_GUID],False))==1)
            if valid:row['state']='Present'
            else:row['reason']='Existing item has an unexpected owner or inventory layout.'
        else:
            row['state']='Missing'
            row['control']=dict(mode=MODE,section=SECTION,path=PREFIX+fl.hexid(ident),type='boolean',value=False,
                expected=[0,f'{parent & 0xffffffffffffffff:016x}',row['history']['lucia'],row['history']['jason']],
                label='Add '+label,recordName=label,recordKind=kind)
    except READ_ERRORS:row['reason']=owner.title()+'’s inventory container could not be verified.'
    return row


def snapshot(save):
    try:
        invs,views,parents=inspect(save)
        qty=guns._column(invs[0][money.K_MAIN][money.K_QTY],False);flags=guns._column(invs[0][money.K_MAIN][money.K_FLAG],True)
    except READ_ERRORS:
        invs,views,parents=None,{},{}
    try:
        unlock=weaponunlocks._lists(save)[0].get(WYMAN_UNLOCK)
        service=unlock[2] if unlock is not None else None
    except READ_ERRORS:service=None
    rows=[]
    for ident,(label,award,slot,location) in DOCUMENTS.items():
        history={who:award_count(invs[n],award) if invs is not None else None for who,n in guns.NTH.items()}
        row=dict(name=label,location='Shared inventory' if location=='shared' else 'Lucia’s pocket',history=history,state='Unknown')
        parent=parents.get(location)
        if invs is None or parent is None:
            row['reason']='Saved document container could not be verified.'
        else:
            matches=[(who,r) for who,v in views.items() for r in v['rows'] if r['item']==ident]
            if matches:
                who,r=matches[0]
                valid=(len(matches)==1 and who=='lucia' and r['list']==1 and r['parent_guid']==parent and r['slot']==slot and
                       qty[r['pos']]==1 and flags[r['pos']] is False and not any(x['parent_guid']==r['guid'] for x in views['lucia']['rows']))
                row['state']='Present' if valid else 'Unknown'
                if not valid:row['reason']='Existing document has an unexpected owner or inventory layout.'
            else:
                row['state']='Missing'
                row['control']=dict(mode=MODE,section=SECTION,path=PREFIX+fl.hexid(ident),type='boolean',value=False,
                    expected=[0,f'{parent & 0xffffffffffffffff:016x}',history['lucia'],history['jason'],service if location=='shared' else None],
                    label='Add '+label,recordName=label)
        if location=='shared':row['serviceFlag']=service
        rows.append(row)
    return dict(rows=rows,valuables=[personal_reward_snapshot(invs,views,CRYSTAL)],
                storyItems=[personal_reward_snapshot(invs,views,PAINKILLERS)],
                vouchers=[personal_reward_snapshot(invs,views,VOUCHER)])


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();old=snapshot(fl.Save(original));current=snapshot(fl.Save(raw))
        offered={r['control']['path']:r['control'] for r in old['rows']+old['valuables']+old['storyItems']+old['vouchers'] if 'control' in r}
        ready={r['control']['path']:r['control'] for r in current['rows']+current['valuables']+current['storyItems']+current['vouchers'] if 'control' in r}
        _,_,parents=inspect(fl.Save(raw));chosen=[];names=[]
        for c in changes:
            path=c['path'];control=offered.get(path)
            if not control or c['section']!=SECTION or c['expected']!=control['expected'] or any(type(a) is not type(b) for a,b in zip(c['expected'],control['expected'],strict=True)) or control!=ready.get(path):
                raise error('stale_field','Review the missing collection reward again. Another edit may have changed its saved records.')
            ident=int(path.removeprefix(PREFIX),16)
            if c['value'] is not True or ident in chosen:raise error('bad_value','Choose each missing reward item once.')
            chosen.append(ident);names.append(control['recordName']+' · Add physical '+(PERSONAL_REWARDS[ident][3] if ident in PERSONAL_REWARDS else 'document'))
        if not chosen:return []
        built=raw
        for ident in chosen:
            if ident in PERSONAL_REWARDS:
                built=root_inventory.append(built,PERSONAL_REWARDS[ident][1],[ident],PERSONAL_REWARDS[ident][4],[ident])
            else:
                _,_,slot,location=DOCUMENTS[ident]
                built=root_inventory.append(built,'lucia',[ident],slot,[ident],parent=parents[location])
        after=snapshot(fl.Save(built));wanted={PERSONAL_REWARDS[ident][0] if ident in PERSONAL_REWARDS else DOCUMENTS[ident][0] for ident in chosen}
        for before,new in zip(current['rows']+current['valuables']+current['storyItems']+current['vouchers'],after['rows']+after['valuables']+after['storyItems']+after['vouchers'],strict=True):
            if before['history']!=new['history'] or before.get('serviceFlag')!=new.get('serviceFlag') or new['state']!=('Present' if before['name'] in wanted else before['state']):
                raise fl.FeatureError('verify_failed')
        stage._commit(built,SECTION,PREFIX,'Collection reward items',None,names)
        return names
    except READ_ERRORS as exc:
        raise error('not_editable','The missing collection reward rows could not be verified. No changes applied.') from exc
