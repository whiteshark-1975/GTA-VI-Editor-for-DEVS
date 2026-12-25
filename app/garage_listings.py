"""Saved garage catalogue availability flags, independent of property ownership."""
from collections import defaultdict

import featurelib as fl
import garage_studio_engine as garage
import garage_shop_services

MODE='garage_listing'
PREFIX='/garage_listing/'
LABELS={
    '03a8c82a':'Del Rio Boulevard Garage','1d285cdb':'Ocean Beach garage','1d2920c4':'Bonita Court Garage',
    '25797657':'Atlantic Court Garage','3bb3ec12':'Big Pine garage','4035403b':'Vela Rota Drive Garage',
    '6a1e2fa5':'Southside Storage','7223969a':'Wyatt Motors','846ae545':'Persistence Road Garage',
    'ba1ca319':'Balsero garage','d11302f8':'7th Ave Garage','4b6dc92f':"Store n’ Bolt",'3ce76600':'Mitchel Auto Center',
}
NON_VANILLA={'1d285cdb','3bb3ec12'}
# Catalogue modifier 2591437d links these eight garage items to a factor of
# 0.8, conditional on the chapter 3 bank add-on (condition 4bb51682).
BASE_PRICES={
    '1d2920c4':42500, '25797657':50000, '3ce76600':5000,
    '4035403b':30000, '4b6dc92f':21000, '7223969a':27000,
    '846ae545':9500, 'd11302f8':15000,
}
READ_ERRORS=garage_shop_services.READ_ERRORS


def snapshot(save,properties=None):
    try:states,paths=garage_shop_services.unlocks(save)
    except READ_ERRORS:states,paths={},{}
    if properties is None:
        try:properties=garage.read(save.orig)['properties']
        except READ_ERRORS:properties=[]
    by_id={p['id']:p for p in properties}
    rows=[]
    for key,label in sorted(LABELS.items(),key=lambda x:x[1].casefold()):
        meta=garage.PROPERTIES[int(key,16)];section=fl.hexid(meta['section'])
        owned=by_id.get(key,{}).get('owned');value=states.get(key) if paths.get(key,('',))[0]==section else None
        row=dict(label=label,owned=owned,nonVanilla=key in NON_VANILLA,story=meta['storyGiven'],state='Listed' if value==15 else 'Unlisted' if value==0 else 'Unknown')
        if key in BASE_PRICES:
            base=BASE_PRICES[key]
            row['cataloguePrice']=dict(base=base,conditional=base*4//5)
        if value in (0,15) and type(owned) is bool:
            row['control']=dict(mode=MODE,section=section,path=PREFIX+key,type='boolean',value=value==15,
                                expected=[value,owned],label='Catalogue listed',recordName=label,nonVanilla=row['nonVanilla'])
        else:row['reason']='Saved catalogue flag or parking ownership could not be verified.'
        rows.append(row)
    return dict(rows=rows)


def check_conflicts(save,changes,error):
    selected={c['path'].removeprefix(PREFIX) for c in changes if c['mode']==MODE and c['path'].startswith(PREFIX)}
    if not selected:return
    try:_,paths=garage_shop_services.unlocks(save)
    except READ_ERRORS:paths={}
    targets=[paths[key] for key in selected if key in paths]
    for c in changes:
        if c['mode']==MODE:continue
        section=str(c.get('section','')).lower().removeprefix('0x');path=c['path']
        if any(section==s and (p==path or p.startswith(path.rstrip('/')+'/') or path.startswith(p+'/')) for s,p in targets):
            raise error('bad_request','Apply these catalogue flags separately from overlapping raw unlock edits.')
        if c['mode']=='garage' and isinstance(c['value'],dict):
            for field,value in c['value'].items():
                if value and any(field in ('give/'+key,'unown/'+key,'remove/'+key) or field.startswith('add/'+key+':') for key in selected):
                    raise error('bad_request','Apply catalogue availability separately from ownership or vehicle additions at the same garage.')


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();save=fl.Save(raw)
        old=snapshot(fl.Save(original));current=snapshot(save)
        def offered(data):return {r['control']['path']:r['control'] for r in data['rows'] if 'control' in r}
        before,now=offered(old),offered(current);states,paths=garage_shop_services.unlocks(save)
        chosen={};by_section=defaultdict(list);effects=[]
        for c in changes:
            path=c['path'];control=before.get(path)
            if not control or c['section']!=control['section'] or c['expected']!=control['expected'] or type(c['expected'][0]) is not int or type(c['expected'][1]) is not bool or control!=now.get(path):
                raise error('stale_field','Review the saved garage listing and ownership again.')
            key=path.removeprefix(PREFIX)
            if key in chosen or type(c['value']) is not bool:raise error('bad_value','Choose each saved catalogue flag once.')
            desired=15 if c['value'] else 0;chosen[key]=desired
            if desired==states[key]:continue
            by_section[control['section']].append((key,paths[key][1],desired))
            effects.append(control['recordName']+' · '+('List' if desired else 'Clear listing')+' · Parking ownership preserved')
        if not by_section:return []
        for section,edits in by_section.items():
            sec=int(section,16);text=save.text(sec);replacements=[]
            for key,path,desired in edits:
                tokens=path.split('/')[1:];start,_=fl.walk(text,*tokens[:-1]);left,right=fl.elements(text,start)[int(tokens[-1])]
                if text[left:right]!=str(states[key]).encode('ascii'):raise fl.FeatureError('verify_failed')
                replacements.append((left,right,str(desired).encode('ascii')))
            for left,right,value in sorted(replacements,reverse=True):text=fl.splice(text,left,right,value)
            save.set_text(sec,text)
        built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs or garage_shop_services.unlocks(parsed)[0]!=states|chosen:raise fl.FeatureError('verify_failed')
        stage._commit(built,'garage_listing',PREFIX,'Garage catalogue availability',None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','The saved garage catalogue flags could not be verified. No changes applied.') from exc
