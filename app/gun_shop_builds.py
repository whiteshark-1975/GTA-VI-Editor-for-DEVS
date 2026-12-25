"""Exact standard-kit shop build data and engine-compatible extra parts."""
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path

import featurelib as fl
import items


@lru_cache(maxsize=1)
def catalogue():
    rows=json.loads(Path(__file__).with_name('shop-gun-builds.json').read_text(encoding='utf8'))
    seen=set()
    for r in rows:
        weapon,kit=r['weapon'],r['kit']
        if r['id'] in seen or fl.h(r['name'])!=int(r['id'],16) or items.GUNS.get(int(weapon,16),{}).get('kit')!=kit:
            raise fl.FeatureError('shop_build_layout')
        seen.add(r['id']);slots=set()
        for p in r['parts']:
            if p['slot'] in slots or fl.h(p['lookup'])!=int(p['item'],16) or fl.h(p['slotName'])!=int(p['slot'],16):
                raise fl.FeatureError('shop_build_layout')
            slots.add(p['slot'])
    return rows


def compatible_pairs():
    pairs=set()
    for r in catalogue():
        weapon,kit=r['weapon'],r['kit']
        for p in r['parts']:
            slot,key=p['slot'],p['item'];meta=items.ITEMS.get(int(key,16),{})
            if meta.get('k') in items.PART_KINDS and weapon in meta.get('g',()) and (meta.get('gs') or {}).get(weapon,meta.get('s'))==slot:
                pairs.add(f'{weapon}/{kit}/{slot}/{key}')
    return frozenset(pairs)


def material_label(part):
    token=part['lookup'].removeprefix('weapondeco_material_')
    token=token.partition('_')[2]
    for prefix in ('finish_', 'tint_', 'wpn_', 'metals_'):
        token=token.removeprefix(prefix)
    for term in ('steelmatte','glydonmatte','glydongloss','goldpolish','nickelboron'):
        readable={'steelmatte':'steel matte','glydonmatte':'glydon matte','glydongloss':'glydon gloss',
                  'goldpolish':'gold polish','nickelboron':'nickel boron'}[term]
        token=token.replace(term,readable)
    return token.replace('_',' ').title()


@lru_cache(maxsize=1)
def labelled(display_name):
    result=[];labels=defaultdict(list)
    for r in catalogue():
        parts={p['slot']:p['item'] for p in r['parts']}
        camo=display_name(int(parts.get('06ff21b4','0'),16))
        distinctive=[display_name(int(p['item'],16)) for p in r['parts'] if any(s in p['lookup'] for s in ('_suppressor_','_sight_dot_','_scope_','_sight_tele','_mag_large_','_mag_long_'))]
        label=camo or next((p for p in distinctive if p),'Standard shop build')
        material_prefix='slotid_weapondeco_material_'
        scopes={}
        for p in r['parts']:
            if p['slotName'].startswith(material_prefix):
                material,_,kind=p['slotName'][len(material_prefix):].rpartition('_')
                if material and kind in ('finish','tint'):
                    scopes[p['slot']]=[fl.hexid(fl.h(material_prefix+material+'_'+k)) for k in ('finish','tint')]
        item=dict(weapon=r['weapon'],kit=r['kit'],parts=parts,label=label,sources=[r['id']],partScopes=scopes,
                  partLabels={p['slot']:material_label(p) for p in r['parts'] if p['lookup'].startswith('weapondeco_material_')})
        labels[r['weapon'],label].append(item);result.append(item)
    for group in labels.values():
        if len(group)>1:
            for i,r in enumerate(group,1):r['label']+=f' · Build {i}'
    return result


@lru_cache(maxsize=1)
def stock_catalogue():
    rows=json.loads(Path(__file__).with_name('stock-gun-parts.json').read_text(encoding='utf8'))
    seen=set()
    for row in rows:
        weapon,kit=row['weapon'],row['kit']
        engine=items.GUNS.get(int(weapon,16),{})
        if (weapon in seen or engine.get('kit')!=kit or set(row['sources'])!={weapon,kit}
                or set(row['parts'].items())!={(slot,part) for part,slot in engine.get('p',())}):
            raise fl.FeatureError('stock_parts_layout')
        seen.add(weapon)
    return [dict(row,label='Standard components',partLabels={slot:'Null stock' for slot,item in row['parts'].items()
                 if items.ITEMS.get(int(item,16),{}).get('n')=='weaponmod_autorifle_assault_stock_null'}) for row in rows]


def material_recipes():
    """Use complete material finish/tint groups from exact shop-kit templates."""
    seen=set()
    for row in catalogue():
        groups=defaultdict(dict)
        for part in row['parts']:
            prefix='slotid_weapondeco_material_'
            if not part['slotName'].startswith(prefix):
                continue
            material,_,kind=part['slotName'][len(prefix):].rpartition('_')
            if material and kind in ('finish','tint'):
                groups[material][kind]=part
        for material,group in groups.items():
            if 'finish' not in group:
                continue
            pairs=tuple(sorted((int(p['slot'],16),int(p['item'],16)) for p in group.values()))
            key=int(row['weapon'],16),int(row['kit'],16),material,pairs
            if key not in seen:
                seen.add(key)
                yield (*key,group)
