"""Linked reward offer flags with exact per-record masks."""
import featurelib as fl
import progression_catalog as pc
import garage_shop_services
import clothing_shop

NEW={
    'e292c5e3':['vehiclemod','Venturas BLVD Pro Racer','Elegy livery'],
    'fdc63d86':['vehiclepreset','Elegy preset','Visibility only'],
    '9a02c28a':['unlock','Signature hair','Availability'],
    '1acf881b':['costume','Hunting outfit','Lucia · Outfit offer'],
    'c43151db':['costume','Hunting outfit','Jason · Outfit offer'],
    '8642d967':['tool','Dye Pack Jammer','Shop availability'],
    'e3c07ceb':['outfit','Bathrobe','Appearance availability'],
    '1d057a54':['garmentset','Chapter 3 wardrobe set','Lucia · Appearance availability'],
    '3b247520':['costume','Day-one outfit','Lucia'],
    'd0a3e2e9':['costume','Day-one outfit','Jason'],
    '4c4ecae2':['groom','Layered Flow','Jason · Hairstyle'],
    '89a8d826':['groom','Voluminous Curly Lob','Lucia · Hairstyle'],
    '60b03d92':['weapondeco','The OG','Weapon finish'],
    '747a2e80':['cosmetic','80s Soft Smoky Glam','Face cosmetic'],
    'd7286217':['cosmetic','80s Pop Shimmer','Salon face cosmetic'],
    'cdb118a2':['groom','Lilac-Brown 90s Beachy Waves','Salon hairstyle'],
}
MASKS={'fdc63d86':4}
GROUPS={
    'Venturas BLVD Pro Racer':('e292c5e3','fdc63d86'),
    'Signature hair':('9a02c28a','cce8414e'),
    'Hunting outfit · Lucia':('1acf881b','07ade72b','23509bd2','35072046','614ead3c','9d37f3ef'),
    'Hunting outfit · Jason':('c43151db','278b48a0','28179fec','77e9ffd6','ae080664','ee4f4831'),
    'Dye Pack Jammer':('8642d967',),
    'Bathrobe':('e3c07ceb',),
    'Chapter 3 wardrobe · Lucia':('1d057a54',),
    'Salon appearance offers':('d7286217','cdb118a2'),
    'Day-one appearance offers':('3b247520','d0a3e2e9','4c4ecae2','89a8d826','60b03d92','747a2e80','2ee206ee','3a8aaeef','57091078','6970846a','8ffbf352','9c4880c9','ac0c448a','aec558f3','f927f34a'),
}


def snapshot(save):
    names=pc.catalog()['namedUnlocks']|clothing_shop.named_catalogue()|NEW
    try:
        states,paths=garage_shop_services.unlocks(save)
        fields={r['key']:r for r in pc.named_unlock_fields(save,states,paths,include_clothing=True,include_linked=True)}
    except garage_shop_services.READ_ERRORS:fields={}
    rows=[]
    for group,keys in GROUPS.items():
        for key in keys:
            _,label,detail=names[key];field=fields.get(key)
            row=dict(key=key,group=group,label=label,detail=detail,visibilityOnly=key in MASKS,
                     state='Unknown' if field is None else 'Available' if field['value']==field['target'] and key not in MASKS else 'Visible' if field['value']==field['target'] else 'Locked' if key not in MASKS else 'Hidden')
            if field:row['value']=field['value'];row['target']=field['target'];row['control']=field if field['value']!=field['target'] else None
            rows.append(row)
    return rows


def check_conflicts(save,changes,error):
    paths={};states=pc._unlock_states(save,paths)
    locations={paths[key] for keys in GROUPS.values() for key in keys if key in states and key in paths}
    targets={(c['section'],c['path']) for c in changes if c['mode']=='catalog_unlock' and (c['section'],c['path']) in locations}
    for c in changes:
        if c['mode']=='catalog_unlock':continue
        section=str(c.get('section','')).lower().removeprefix('0x');path=c['path']
        if any(section==s and (p==path or p.startswith(path.rstrip('/')+'/') or path.startswith(p+'/')) for s,p in targets):
            raise error('bad_request','Review linked shop offers separately from overlapping raw unlock edits.')
