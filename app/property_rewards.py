"""Observed property reward flags, independent of physical garage ownership."""
from collections import defaultdict

import featurelib as fl
import garage_studio_engine as garage
import garage_shop_services

MODE='property_reward'
PREFIX='/property_reward/'
GROUPS={
    '242f09fb':('Salton garage',('242f09fb','f8639559'),(0,15),'Paired garage and container flags · Non-vanilla'),
    '5f5294a6':('Scuttlebutt Drive Garage',('5f5294a6',),(0,15),'Saved reward flag · Parking availability unverified'),
    '54b80379':('McClane Garage',('54b80379',),(0,15),'Saved reward flag · Parking availability unverified'),
    '82398b06':('Shore Court Garage',('82398b06',),(0,15),'Story-associated location'),
    '72254fb4':('Thompson Court Garage',('72254fb4',),(0,15),'Story-associated location'),
    'bb1c2bf6':('NE 15th Street Garage',('bb1c2bf6',),(0,14),'Story-associated location'),
    '398a64a7':('Big house stash',('398a64a7',),(0,1,15),'Choose its observed state separately'),
}
STASH='398a64a7'
READ_ERRORS=garage_shop_services.READ_ERRORS


def snapshot(save,properties=None):
    try:states,paths=garage_shop_services.unlocks(save)
    except READ_ERRORS:states,paths={},{}
    if properties is None:
        try:properties=garage.read(save.orig)['properties']
        except READ_ERRORS:properties=[]
    owned={p['id']:p.get('owned') for p in properties};result=[]
    for key,(label,targets,options,note) in GROUPS.items():
        actual=[states.get(t) for t in targets];section=fl.hexid(garage.PROPERTIES[int(key,16)]['section'])
        row=dict(label=label,note=note,stash=key==STASH,nonVanilla=key=='242f09fb',owned=owned.get(key),targetCount=len(targets),state='Unknown')
        if actual and all(v==actual[0] for v in actual) and actual[0] in options and all(t in paths for t in targets) and paths[key][0]==section and type(row['owned']) is bool:
            value=actual[0];row['state']='Off' if value==0 else 'Partial' if value==1 else 'Available'
            row['control']=dict(mode=MODE,section=section,path=PREFIX+key,type='integer',value=value,expected=[actual,row['owned']],
                                label='Reward availability',recordName=label,options={str(v):'Off' if v==0 else 'Partial (observed)' if v==1 else 'Available' for v in options})
            row['availableState']=options[-1]
        else:row['reason']='Saved reward flag, paired state or ownership could not be verified.'
        result.append(row)
    return result


def check_conflicts(save,changes,error):
    selected={c['path'].removeprefix(PREFIX) for c in changes if c['mode']==MODE and c['path'].startswith(PREFIX)}
    if not selected:return
    try:_,paths=garage_shop_services.unlocks(save)
    except READ_ERRORS:paths={}
    targets=[paths[t] for key in selected if key in GROUPS for t in GROUPS[key][1] if t in paths]
    for c in changes:
        if c['mode']==MODE:continue
        section=str(c.get('section','')).lower().removeprefix('0x');path=c['path']
        if any(section==s and (p==path or p.startswith(path.rstrip('/')+'/') or path.startswith(p+'/')) for s,p in targets):
            raise error('bad_request','Review property reward flags separately from overlapping raw unlock edits.')
        if c['mode']=='garage' and isinstance(c['value'],dict):
            if any(value and any(field in ('give/'+key,'unown/'+key,'remove/'+key) or field.startswith('add/'+key+':') for key in selected) for field,value in c['value'].items()):
                raise error('bad_request','Review property reward flags separately from ownership or vehicle additions at the same garage.')


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes());states,paths=garage_shop_services.unlocks(save)
        def fields(s):return {r['control']['path']:r['control'] for r in snapshot(s) if 'control' in r}
        before,current=fields(fl.Save(original)),fields(save);selected={};by_section=defaultdict(list);effects=[]
        for c in changes:
            path=c['path'];control=before.get(path);expect=c['expected']
            if not control or control!=current.get(path) or c['section']!=control['section'] or expect!=control['expected'] or type(expect[1]) is not bool or any(type(v) is not int for v in expect[0]):
                raise error('stale_field','Review the saved property reward and ownership again.')
            key=path.removeprefix(PREFIX);label,targets,options,_=GROUPS[key];value=c['value']
            if key in selected or type(value) is not int or value not in options:raise error('bad_value','Choose each property reward once using an observed state.')
            selected[key]=value
            for target in targets:
                if states[target]!=value:
                    section,actual_path=paths[target];by_section[section].append((target,actual_path,value))
            if value!=control['value']:effects.append(label+' · '+control['options'][str(control['value'])]+' → '+control['options'][str(value)]+(' · Paired flags' if len(targets)>1 else ''))
        if not by_section:return []
        for section,edits in by_section.items():
            sec=int(section,16);text=save.text(sec);spans=[]
            for key,path,value in edits:
                tokens=path.split('/')[1:];start,_=fl.walk(text,*tokens[:-1]);left,right=fl.elements(text,start)[int(tokens[-1])]
                if text[left:right]!=str(states[key]).encode('ascii'):raise fl.FeatureError('verify_failed')
                spans.append((left,right,str(value).encode('ascii')))
            for left,right,value in sorted(spans,reverse=True):text=fl.splice(text,left,right,value)
            save.set_text(sec,text)
        built=save.build();parsed=fl.Save(built);desired={t:value for key,value in selected.items() for t in GROUPS[key][1]}
        if parsed.secs!=save.secs or garage_shop_services.unlocks(parsed)[0]!=states|desired:raise fl.FeatureError('verify_failed')
        actual=fields(parsed)
        if any(actual.get(PREFIX+key,{}).get('expected',[None,None])[1]!=before[PREFIX+key]['expected'][1] for key in selected):raise fl.FeatureError('verify_failed')
        stage._commit(built,MODE,PREFIX,'Property reward availability',None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','Saved property reward flags could not be verified. No changes applied.') from exc
