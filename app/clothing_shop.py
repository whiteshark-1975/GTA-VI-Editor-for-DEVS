"""Exact wardrobe shop-availability offers, separate from ownership grants."""
import json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import featurelib as fl
import guns
import items
import progression_catalog as pc
import wardrobe_fields as wardrobe
import item_swatches
import garment_shop_links
import garage_shop_services


@lru_cache(maxsize=1)
def catalogue():
    raw=json.loads(Path(__file__).with_name('clothing-shop.json').read_text(encoding='utf8'))
    groups=defaultdict(list);result={}
    for key,(label,lookup) in raw.items():
        ident=int(key,16);meta=items.ITEMS[ident];tokens=lookup.split('_');owner={'fr1':'lucia','mr1':'jason'}[tokens[3]]
        if fl.h(lookup)!=ident or meta['c']!=owner[0].upper() or tokens[:2]!=['garment','s01']:
            raise fl.FeatureError('clothing_shop_catalogue')
        kind=meta['k']
        category='Grills' if kind=='grillz' else 'Nail polish' if kind=='nail_polish' else 'Watches' if tokens[2].startswith('watch') else wardrobe.group(meta,label)
        result[key]=dict(owner=owner,label=label,category=category,detail='')
        groups[owner,label,category].append(key)
    for keys in groups.values():
        if len(keys)>1:
            for i,key in enumerate(sorted(keys),1):result[key]['detail']=f'Offer {i} of {len(keys)}'
    return result


def named_catalogue():
    return {key:['garment',r['label'],r['owner'].title()+' · '+r['category']+((' · '+r['detail']) if r['detail'] else '')] for key,r in catalogue().items()}


def snapshot(raw,who):
    try:
        save=fl.Save(raw);states,paths=garage_shop_services.unlocks(save)
        fields={r['key']:r for r in pc.named_unlock_fields(save,states,paths,include_clothing=True)}
        _,invs=guns._inventories(save.text(guns.SEC));owned=items._State(invs[guns.NTH[who]],who).have
        result=[]
        for key,row in catalogue().items():
            if row['owner']!=who:continue
            field=fields.get(key)
            result.append(dict(**row,id=key,shopSwatch=item_swatches.get(key),shopLabel=garment_shop_links.label(key),owned=int(key,16) in owned,
                               state='Unknown' if field is None else 'Available' if field['value']==field['target'] else 'Locked',
                               control=field if field and field['value']!=field['target'] else None))
        return sorted(result,key=lambda r:(r['label'].casefold(),r['detail']))
    except garage_shop_services.READ_ERRORS:return []


def check_conflicts(save,changes,error):
    paths={};states=pc._unlock_states(save,paths)
    locations={paths[key]:key for key in catalogue() if key in states and key in paths}
    chosen={(c['section'],c['path']):locations[(c['section'],c['path'])] for c in changes if c['mode']=='catalog_unlock' and (c['section'],c['path']) in locations}
    if not chosen:return
    selected=set(chosen.values())
    def contains(value):
        if isinstance(value,str):return value in selected
        if isinstance(value,dict):return any(k.rsplit('/',1)[-1] in selected or contains(v) for k,v in value.items())
        if isinstance(value,list):return any(contains(v) for v in value)
        return False
    for c in changes:
        if c['mode']=='catalog_unlock':continue
        section=str(c.get('section','')).lower().removeprefix('0x');path=c['path']
        if any(section==s and (p==path or p.startswith(path.rstrip('/')+'/') or path.startswith(p+'/')) for s,p in chosen):
            raise error('bad_request','Review clothing shop flags separately from overlapping raw unlock edits.')
        if c['mode'] in ('wardrobe','salon_edit') and (path.rsplit('/',1)[-1] in selected or contains(c['value'])):
            raise error('bad_request','Apply the clothing shop unlock separately from ownership or appearance changes for that item.')
