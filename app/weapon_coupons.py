"""Jason's two gun shop tutorial coupons, as distinct physical inventory items."""
import featurelib as fl
import guns
import money
import root_inventory

MODE='weapon_coupon'
SECTION=fl.hexid(guns.SEC)
PREFIX='/weapon_coupon/'
SLOT=0x8966f3aa
COUPONS={0x5c299a4b:('Weapon coupon',True),0xac012f8a:('Weapon mod coupon',False)}
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


def inspect(save):
    if sum(e[0]==guns.SEC for e in save.ents)!=1:raise fl.FeatureError('items_layout')
    _,invs=guns._inventories(save.text(guns.SEC))
    views={who:guns._view(invs[n],who) for who,n in guns.NTH.items()}
    return invs,views


def snapshot(save):
    try:
        invs,views=inspect(save)
        jason=views['jason'];inv=invs[guns.NTH['jason']]
        qty=guns._column(inv[money.K_MAIN][money.K_QTY],False);flags=guns._column(inv[money.K_MAIN][money.K_FLAG],True)
        root=f"{jason['root'] & 0xffffffffffffffff:016x}"
    except READ_ERRORS:
        return dict(rows=[dict(name=name,inferred=inferred,state='Unknown',reason='Saved inventory could not be verified.') for name,inferred in COUPONS.values()])
    rows=[]
    for ident,(name,inferred) in COUPONS.items():
        matches=[(who,r) for who,view in views.items() for r in view['rows'] if r['item']==ident]
        row=dict(name=name,inferred=inferred,state='Missing')
        if matches:
            if len(matches)==1:
                who,r=matches[0]
                valid=(who=='jason' and r['list']==1 and r['slot']==SLOT and r['parent_guid']==jason['root'] and
                       qty[r['pos']]==1 and flags[r['pos']] is False and not any(a['parent_guid']==r['guid'] for a in jason['rows']))
            else:valid=False
            row['state']='Present' if valid else 'Unknown'
            if not valid:row['reason']='An existing coupon row has an unexpected owner or layout.'
        else:
            row['control']=dict(mode=MODE,section=SECTION,path=PREFIX+fl.hexid(ident),type='boolean',value=False,
                                expected=[0,root],label='Add '+name,recordName=name,inferred=inferred)
        rows.append(row)
    return dict(rows=rows)


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes()
        offered={r['control']['path']:r['control'] for r in snapshot(fl.Save(original))['rows'] if 'control' in r}
        current={r['control']['path']:r['control'] for r in snapshot(fl.Save(raw))['rows'] if 'control' in r}
        chosen=[];names=[]
        for c in changes:
            path=c['path'];control=offered.get(path)
            if not control or c['section']!=SECTION or c['expected']!=control['expected'] or type(c['expected'][0]) is not int or control!=current.get(path):
                raise error('stale_field','Review Jason’s missing coupon again. Another edit may have changed it.')
            ident=int(path.removeprefix(PREFIX),16)
            if c['value'] is not True or ident in chosen:raise error('bad_value','Choose each missing coupon once.')
            chosen.append(ident);names.append('Jason · '+control['recordName']+' · Add unequipped coupon'+(' · Catalogue-based layout, in-game unverified' if control['inferred'] else ''))
        if not chosen:return []
        built=root_inventory.append(raw,'jason',chosen,SLOT,COUPONS)
        states={r['name']:r['state'] for r in snapshot(fl.Save(built))['rows']}
        if any(states[COUPONS[ident][0]]!='Present' for ident in chosen):raise fl.FeatureError('verify_failed')
        stage._commit(built,SECTION,PREFIX,'Jason’s gun shop coupons',None,names)
        return names
    except READ_ERRORS as exc:
        raise error('not_editable','The missing coupon rows could not be verified. No changes applied.') from exc
