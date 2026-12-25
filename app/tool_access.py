"""Shared access for objective tools with a verified 0/6 flag pair."""
from collections import defaultdict

import featurelib as fl
import garage_shop_services as services
import linked_shop_offers
import tackle_fields

MODE='equipment_tool_access'
TOOLS={'Cut-Off Tool':'4585125a','Slim Jim':'b1a3c751','Snap Gun':'ee916660'}
DYE='8642d967'
assert all(fl.hexid(tackle_fields.keys()[name])==key for name,key in TOOLS.items())


def snapshot(save):
    try:states,paths=services.unlocks(save)
    except services.READ_ERRORS:states,paths={},{}
    result=[]
    for name,key in TOOLS.items():
        value=states.get(key);row=dict(name=name,key=key,state='Unlocked' if value==6 else 'Locked' if value==0 else 'Unknown')
        if value in (0,6) and key in paths:
            section,path=paths[key]
            row['control']=dict(mode=MODE,type='boolean',section=section,path=path,label='Shared tool access',recordName=name,
                                value=value==6,expected=value)
        result.append(row)
    dye=next(r for r in linked_shop_offers.snapshot(save) if r['key']==DYE)
    row=dict(name=dye['label'],key=DYE,state=dye['state'],shopOffer=True)
    if dye.get('control'):
        row['control']=dict(dye['control'],mode='catalog_unlock',type='integer',recordName=dye['label'],label='Dye Pack Jammer · Shop availability')
    result.append(row)
    return result


def check_conflicts(changes,error):
    chosen={(c['section'].lower().removeprefix('0x'),c['path']) for c in changes if c['mode']==MODE}
    for c in changes:
        if c['mode']==MODE:continue
        section=str(c.get('section','')).lower().removeprefix('0x');other=c['path']
        if any(section==s and (p==other or p.startswith(other.rstrip('/')+'/') or other.startswith(p+'/')) for s,p in chosen):
            raise error('bad_request','Review shared tool access separately from overlapping unlock edits.')


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes())
        def fields(s):return {(r['control']['section'],r['control']['path']):r for r in snapshot(s) if r.get('control',{}).get('mode')==MODE}
        before,current=fields(fl.Save(original)),fields(save);states,_=services.unlocks(save)
        chosen={};by_section=defaultdict(list);effects=[]
        for c in changes:
            target=(c['section'],c['path']);row=before.get(target)
            if not row or row!=current.get(target) or type(c['expected']) is not int or c['expected']!=row['control']['expected']:
                raise error('stale_field','Review the shared tool access again.')
            key=row['key']
            if key in chosen or type(c['value']) is not bool or c['value']==row['control']['value']:
                raise error('bad_value','Choose each changed tool access flag once.')
            value=6 if c['value'] else 0;chosen[key]=value
            by_section[c['section']].append((key,c['path'],value))
            effects.append(row['name']+' · '+('Unlock' if value else 'Lock')+' shared access')
        for section,edits in by_section.items():
            sec=int(section,16);text=save.text(sec);spans=[]
            for key,path,value in edits:
                tokens=path.split('/')[1:];start,_=fl.walk(text,*tokens[:-1]);left,right=fl.elements(text,start)[int(tokens[-1])]
                if text[left:right]!=str(states[key]).encode('ascii'):raise fl.FeatureError('verify_failed')
                spans.append((left,right,str(value).encode('ascii')))
            for left,right,value in sorted(spans,reverse=True):text=fl.splice(text,left,right,value)
            save.set_text(sec,text)
        built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs or services.unlocks(parsed)[0]!=states|chosen:raise fl.FeatureError('verify_failed')
        stage._commit(built,MODE,'/equipment_tool_access','Shared tool access',None,effects)
        return effects
    except services.READ_ERRORS as exc:
        raise error('not_editable','Saved tool access flags could not be verified. No changes applied.') from exc
