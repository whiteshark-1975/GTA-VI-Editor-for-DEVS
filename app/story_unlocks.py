"""Eight exact story unlock bytes, independently editable from Help and results."""
from collections import defaultdict

import featurelib as fl
import garage_shop_services as services
import help_gates

MODE='story_unlock'
CATALOG={
    'd961c9c9':('unlock_mo_tier_2','Mo tier 2'),
    '84a9205d':('unlock_mo_tier_3','Mo tier 3'),
    '6f01e888':('unlock_randy_tier_2','Randy tier 2'),
    '20804b92':('unlock_randy_tier_4','Randy tier 4'),
    '1d68e3ef':('unlock_dealer_higher','Dealer higher tier'),
    '1e568b38':('unlock_addict_higher','Addict higher tier'),
    'f1438300':('unlock_keys_boss_lower','Keys boss lower tier'),
    '5760e7f4':('unlock_flow_drive_to_town','Drive to town'),
}
assert not CATALOG.keys() & help_gates.CATALOG.keys()
assert all(fl.h(lookup)==int(key,16) for key,(lookup,label) in CATALOG.items())


def snapshot(save):
    try:states,paths=services.unlocks(save)
    except services.READ_ERRORS:states,paths={},{}
    result=[]
    for key,(lookup,label) in CATALOG.items():
        value=states.get(key);row=dict(key=key,title=label,lookup=lookup,value=value)
        if type(value) is int and 0<=value<=255 and key in paths:
            section,path=paths[key]
            row['control']=dict(mode=MODE,section=section,path=path,label='Saved story unlock byte',recordName=label,
                                type='integer',value=value,expected=value,minimum=0,maximum=255)
        result.append(row)
    return result


def check_conflicts(changes,error):
    chosen={(c['section'].lower().removeprefix('0x'),c['path']) for c in changes if c['mode']==MODE}
    for c in changes:
        if c['mode']==MODE:continue
        section=str(c.get('section','')).lower().removeprefix('0x');other=c['path']
        if any(section==s and (p==other or p.startswith(other.rstrip('/')+'/') or other.startswith(p+'/')) for s,p in chosen):
            raise error('bad_request','Review story unlocks separately from overlapping raw unlock edits.')


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes())
        def fields(s):return {(r['control']['section'],r['control']['path']):r for r in snapshot(s) if 'control' in r}
        before,current=fields(fl.Save(original)),fields(save);states,_=services.unlocks(save)
        chosen={};by_section=defaultdict(list);effects=[]
        for c in changes:
            target=(c['section'],c['path']);row=before.get(target)
            if not row or row!=current.get(target) or type(c['expected']) is not int or c['expected']!=row['value']:
                raise error('stale_field','Review the saved story unlock again.')
            key=row['key'];value=c['value']
            if key in chosen or type(value) is not int or not 0<=value<=255 or value==row['value']:
                raise error('bad_value','Choose each changed story unlock once and enter a byte from 0 to 255.')
            chosen[key]=value;by_section[c['section']].append((key,c['path'],value))
            effects.append(row['title']+' · Story unlock '+str(row['value'])+' → '+str(value))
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
        stage._commit(built,MODE,'/story_unlocks','Story unlock bytes',None,effects)
        return effects
    except services.READ_ERRORS as exc:
        raise error('not_editable','Saved story unlock bytes could not be verified. No changes applied.') from exc
