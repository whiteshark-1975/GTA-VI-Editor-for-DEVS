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


@lru_cache(maxsize=1)
def labelled(display_name):
    result=[];labels=defaultdict(list)
    for r in catalogue():
        parts={p['slot']:p['item'] for p in r['parts']}
        camo=display_name(int(parts.get('06ff21b4','0'),16))
        distinctive=[display_name(int(p['item'],16)) for p in r['parts'] if any(s in p['lookup'] for s in ('_suppressor_','_sight_dot_','_scope_','_sight_tele','_mag_large_','_mag_long_'))]
        label=camo or next((p for p in distinctive if p),'Standard shop build')
        item=dict(weapon=r['weapon'],kit=r['kit'],parts=parts,label=label,sources=[r['id']])
        labels[r['weapon'],label].append(item);result.append(item)
    for group in labels.values():
        if len(group)>1:
            for i,r in enumerate(group,1):r['label']+=f' · Build {i}'
    return result
