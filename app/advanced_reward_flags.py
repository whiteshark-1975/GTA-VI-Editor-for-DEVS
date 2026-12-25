"""Residual advanced reward availability flags with exact per-record masks."""
import progression_catalog as pc
import garage_shop_services

CHARTER='e0a9593a'
NEW={
    '0c7ed785':['weaponkit','Hawk & Little Morgan standard kit','Shop availability only. Existing weapon ownership and fittings stay separate.'],
    '74113c00':['fee','Advanced tracker removal fee','Fee availability only. Vehicle trackers and mission progress stay separate.'],
    '381809f8':['vehiclespec',"’55 Stanier",'Base vehicle availability only. Preorder flow and garage vehicles stay separate.'],
    '58aa0cbe':['vehiclepreset','Daisy Stanier preset','Visibility only. Preorder flow and garage vehicles stay separate.'],
    CHARTER:['unlock','Kenton treasure charter','Story flow flag shared with Treasure hunting Help gate. May affect gameplay; charter access is unverified. Cash, award history, sites and detector stay separate. Individual selection only.'],
}
MASKS={'58aa0cbe':4}


def snapshot(save):
    try:
        states,paths=garage_shop_services.unlocks(save)
        fields={r['key']:r for r in pc.named_unlock_fields(save,states,paths,include_advanced=True)}
    except garage_shop_services.READ_ERRORS:fields={}
    result=[]
    for key,(_,label,detail) in NEW.items():
        field=fields.get(key);visible=key in MASKS
        row=dict(label=label,detail=detail,visibilityOnly=visible,individualOnly=key==CHARTER,
                 state='Unknown' if field is None else ('Visible' if visible else 'Available') if field['value']==field['target'] else ('Hidden' if visible else 'Locked'))
        if field:row.update(value=field['value'],target=field['target'],control=field if field['value']!=field['target'] else None)
        result.append(row)
    return result


def check_conflicts(save,changes,error):
    paths={};states=pc._unlock_states(save,paths)
    locations={paths[key] for key in NEW if key in states and key in paths}
    targets={(c['section'],c['path']) for c in changes if c['mode']=='catalog_unlock' and (c['section'],c['path']) in locations}
    for c in changes:
        if c['mode']=='catalog_unlock':continue
        section=str(c.get('section','')).lower().removeprefix('0x');path=c['path']
        if any(section==s and (p==path or p.startswith(path.rstrip('/')+'/') or path.startswith(p+'/')) for s,p in targets):
            raise error('bad_request','Review advanced reward flags separately from overlapping Help gate or raw unlock edits.')
