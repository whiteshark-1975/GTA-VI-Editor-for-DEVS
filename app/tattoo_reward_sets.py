"""Tattoo reward offers, independent of wear and award history."""
import json
from functools import lru_cache
from pathlib import Path

import featurelib as fl
import progression_catalog as pc
import garage_shop_services
import tattoos


@lru_cache(maxsize=1)
def catalogue():
    groups=json.loads(Path(__file__).with_name('tattoo-reward-sets.json').read_text(encoding='utf8'))
    offers={row['id']:row['who'] for row in tattoos.OFFER.values()}
    named=pc.catalog()['namedUnlocks']
    seen=set()
    for members in groups.values():
        for key,who in members:
            if key in seen or offers.get(key)!=who or named.get(key,[''])[0]!='cosmetic':
                raise fl.FeatureError('tattoo_reward_layout')
            seen.add(key)
    return groups


def snapshot(data):
    try:
        save=fl.Save(data)
        states,paths=garage_shop_services.unlocks(save)
        fields={r['key']:r for r in pc.named_unlock_fields(save,states,paths)}
        history=garage_shop_services.histories(save)
        named=pc.catalog()['namedUnlocks']
        groups=[]
        for award,members in catalogue().items():
            targets=[]
            for key,who in members:
                _,label,detail=named[key];field=fields.get(key)
                targets.append(dict(owner=who,name=label,detail=detail,control=field if field and field['value']!=field['target'] else None,
                                    state='Unknown' if field is None else 'Available' if field['value']==field['target'] else 'Locked'))
            title=' / '.join(dict.fromkeys(t['name'] for t in targets))
            groups.append(dict(title=title,targets=targets,history={who:counts.get(int(award,16),0) if counts is not None else None for who,counts in history.items()}))
        return sorted(groups,key=lambda r:r['title'].casefold())
    except garage_shop_services.READ_ERRORS:
        return []
