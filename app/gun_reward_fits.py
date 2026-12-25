"""Verified nested reward configurations for four standard gun kits."""
import json
import featurelib as fl
from functools import lru_cache
from pathlib import Path


# Exact OpenSix award slot/item pairs. Engine metadata must also agree.
SUPPRESSORS=frozenset(('63701876/3ca840bd/f7503ae7/91f589df','362c337e/c4eef685/386173cc/42b2465f'))
NAMES=('Engraved standard setup','Engraved heavy barrel and optic','Suppressed standard setup','Tactical K17 setup',
       'Extended magazine setup','Reward decoration setup','Suppressed extended magazine setup')


@lru_cache(maxsize=1)
def catalogue():
    rows=json.loads(Path(__file__).with_name('fitted-reward-configurations.json').read_text(encoding='utf8'))
    return [dict(row,label=name) for name,row in zip(NAMES,rows,strict=True)]


def recipes(gun,card,permitted,display_name,verified_slot,shop_build=False,stock=False,source_parts=False):
    if gun.std is None:return []
    weapon,kit=map(fl.hexid,(gun.w,gun.std['item']))
    actual=gun.kids(gun.std['guid']);base=next(k for k in card['kits'] if k['standard']);result=[]
    if source_parts:
        import gun_spec_parts
        source=gun_spec_parts.presets()
    elif shop_build or stock:
        import gun_shop_builds
        source=gun_shop_builds.stock_catalogue() if stock else gun_shop_builds.labelled(display_name)
    else:source=catalogue()
    for recipe in source:
        if (recipe['weapon'],recipe['kit'])!=(weapon,kit):continue
        rows=[];appearance={}
        if shop_build and permitted:
            import k17_appearance
            desired={int(s,16):int(i,16) for s,i in recipe['parts'].items()}
            for field in base['parts']:
                if not field.get('recipe'):continue
                zone=field['path'].rsplit('/',1)[1];slots=k17_appearance.zone_slots(zone)
                if zone.endswith('wrap') and any(p['slot'] in slots and p['slot'] not in desired for p in actual):continue
                wanted={(s,i) for s,i in desired.items() if s in slots}
                if not wanted:continue
                for option in field['options']:
                    if option in ('keep','clear'):continue
                    if set(k17_appearance.pairs_for(zone,option))==wanted:
                        stored={(p["slot"],p["item"]) for p in actual if p["slot"] in slots}
                        growth=len(wanted-stored) if field["preserve"] else len(wanted)-len(stored)
                        for slot in wanted:appearance[fl.hexid(slot[0])]=(field,option,growth)
                        break
        for slot,target in recipe['parts'].items():
            parts=[p for p in actual if fl.hexid(p['slot'])==slot]
            fitted=[p for p in parts if gun.st.eq.get(p['guid']) is True]
            field=next((p for p in base['parts'] if p.get('slotKey')==slot),None)
            offer=next((p for p in card['shop'] if p['slotKey']==slot and p['path'].rsplit('/',1)[1]==target),None)
            name=display_name(int(target,16)) or recipe.get('partLabels',{}).get(slot) or ('Unnamed source component' if source_parts else 'Saved reward decoration' if not shop_build and slot=='39a25e94' else 'Unnamed standard component' if stock else 'Unnamed catalogue part' if shop_build else 'Unnamed reward part')
            label=verified_slot(int(slot,16)) or (field or {}).get('label','Part')
            row=dict(slot=slot,label=label,name=name,desired=target,state='Unmatched',reason='No verified fitting for this copy and slot.')
            # A matching single finish is still incomplete if another tint is fitted.
            scope=set(recipe.get('partScopes',{}).get(slot,[]))
            stray_tint=any(fl.hexid(p['slot']) in scope and fl.hexid(p['slot']) not in recipe['parts']
                           and gun.st.eq.get(p['guid']) is True for p in actual)
            if (not stray_tint and len(fitted)==1 and fl.hexid(fitted[0]['item'])==target
                    and all(type(gun.st.eq.get(p['guid'])) is bool for p in parts)):
                row.update(state='Matched',reason='Already fitted')
                if slot in appearance:
                    finish,option,_=appearance[slot]
                    row.update(path=finish['path'],value=option,scopeSlots=finish.get('slotKeys',[]))
            elif slot in appearance:
                finish,option,growth=appearance[slot]
                row.update(state='Fit',path=finish['path'],value=option,reason='Fit verified appearance set',appearance=True,growth=max(0,growth),scopeSlots=finish.get('slotKeys',[]))
            elif permitted and field and not field.get('readOnly') and target in field.get('options',{}):
                row.update(state='Fit',path=field['path'],value=target,reason='Fit owned part')
            elif permitted and offer and not offer.get('readOnly') and not offer['value'] and offer['canBuyFit']:
                row.update(state='Add',path=offer['path'],value='fit',reason='Add and fit part')
            elif not permitted:row['reason']='No verified owned standard kit for this copy.'
            elif offer and offer['kitSpace']==0:row['reason']='Standard kit has no free space.'
            elif offer and offer['slotSpace']==0:row['reason']='Part slot has no free space.'
            rows.append(row)
        result.append(dict(label=recipe['label'],parts=rows,sourceCount=len(recipe['sources'])))
    return result
