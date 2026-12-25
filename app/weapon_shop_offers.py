"""Weapon shop availability bundles, distinct from physical weapon grants."""
import featurelib as fl
import progression_catalog as pc
import garage_shop_services

GROUPS={
    'Hauners H-AT':{'1fef3cbd':'Base weapon','ba673de7':'Base kit','96a68870':'Ammunition'},
    'Deever Tech GLR40':{'7115d13a':'Base weapon','8a61ac9b':'Base kit','57bd498f':'Ammunition'},
    'Goodwin LMG 6':{'f2fb85f4':'Base weapon','a1bf5c2b':'Base kit','6aa1343f':'Ammunition'},
    'Baseball Bat':{'29e48687':'Base weapon'},
    'Aluminum Bat':{'a856495a':'Base weapon'},
}


def named_catalogue():
    return {key:['weapon',label,kind] for label,group in GROUPS.items() for key,kind in group.items()}


def snapshot(save):
    try:
        states,paths=garage_shop_services.unlocks(save)
        fields={r['key']:r for r in pc.named_unlock_fields(save,states,paths,include_weapons=True)}
        failed=False
    except garage_shop_services.READ_ERRORS:states,paths,fields,failed={},{},{},True
    result=[]
    for label,group in GROUPS.items():
        targets=[]
        for key,kind in group.items():
            field=fields.get(key)
            status='Unverified' if failed or field is None and key in paths else 'Absent' if field is None else 'Available' if field['value']==field['target'] else 'Locked'
            targets.append(dict(kind=kind,state=status,control=field if field and field['value']!=field['target'] else None))
        result.append(dict(label=label,targets=targets))
    return result


def check_conflicts(save,changes,error):
    paths={};states=pc._unlock_states(save,paths)
    locations={paths[key] for key in named_catalogue() if key in states and key in paths}
    targets={(c['section'],c['path']) for c in changes if c['mode']=='catalog_unlock' and (c['section'],c['path']) in locations}
    for c in changes:
        if c['mode']=='catalog_unlock':continue
        section=str(c.get('section','')).lower().removeprefix('0x');path=c['path']
        if any(section==s and (p==path or p.startswith(path.rstrip('/')+'/') or path.startswith(p+'/')) for s,p in targets):
            raise error('bad_request','Review weapon shop offers separately from overlapping raw unlock edits.')
