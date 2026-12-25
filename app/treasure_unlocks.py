"""Exact treasure site and detector availability flags."""
from collections import defaultdict

import featurelib as fl
import kentondata
import garage_shop_services

MODE='treasure_unlock'
SITE_IDS={'shipwreck001':'5e972853','shipwreck002':'50c48cae','shipwreck003':'cb3a81a4','shipwreck004':'fd016531','shipwreck005':'377fda29','divespotnorth':'04424a90','divespotwest':'14aef3b6'}
SITES={key:title for prefix,key in SITE_IDS.items() for title,items in kentondata.TREASURES.items()
       if all(name.startswith(prefix) for name in items.values())}
assert len(SITES)==len(SITE_IDS)
DETECTOR='3698eb9f'
LABELS=SITES|{DETECTOR:'Metal detector range extension'}
READ_ERRORS=garage_shop_services.READ_ERRORS


def snapshot(save):
    try:states,paths=garage_shop_services.unlocks(save)
    except READ_ERRORS:states,paths={},{}
    result=[]
    for key,label in LABELS.items():
        value=states.get(key);row=dict(key=key,label=label,detector=key==DETECTOR,state='Unlocked' if value==2 else 'Locked' if value==0 else 'Unknown')
        if value in (0,2) and key in paths:
            section,path=paths[key]
            row['control']=dict(section=section,path=path,mode=MODE,label='Availability',recordName=label,type='boolean',value=value==2,expected=value)
        result.append(row)
    return result


def check_conflicts(changes,error):
    targets={(c['section'].lower().removeprefix('0x'),c['path']) for c in changes if c['mode']==MODE}
    for c in changes:
        if c['mode']==MODE:continue
        section=str(c.get('section','')).lower().removeprefix('0x');path=c['path']
        if any(section==s and (p==path or p.startswith(path.rstrip('/')+'/') or path.startswith(p+'/')) for s,p in targets):
            raise error('bad_request','Review treasure availability separately from overlapping raw unlock edits.')


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes())
        def fields(s):return {(r['control']['section'],r['control']['path']):r for r in snapshot(s) if 'control' in r}
        before,current=fields(fl.Save(original)),fields(save);states,paths=garage_shop_services.unlocks(save)
        selected={};by_section=defaultdict(list);effects=[]
        for c in changes:
            target=(c['section'],c['path']);row=before.get(target)
            if not row or row!=current.get(target) or type(c['expected']) is not int or c['expected']!=row['control']['expected']:
                raise error('stale_field','Review the saved treasure availability again.')
            key=row['key']
            if key in selected or type(c['value']) is not bool:raise error('bad_value','Choose each treasure availability flag once.')
            value=2 if c['value'] else 0;selected[key]=value
            if value!=states[key]:
                by_section[c['section']].append((key,c['path'],value))
                effects.append(row['label']+' · '+('Unlock' if value else 'Lock')+' availability')
        if not by_section:return []
        for section,edits in by_section.items():
            sec=int(section,16);text=save.text(sec);spans=[]
            for key,path,value in edits:
                tokens=path.split('/')[1:];start,_=fl.walk(text,*tokens[:-1]);left,right=fl.elements(text,start)[int(tokens[-1])]
                if text[left:right]!=str(states[key]).encode('ascii'):raise fl.FeatureError('verify_failed')
                spans.append((left,right,str(value).encode('ascii')))
            for left,right,value in sorted(spans,reverse=True):text=fl.splice(text,left,right,value)
            save.set_text(sec,text)
        built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs or garage_shop_services.unlocks(parsed)[0]!=states|selected:raise fl.FeatureError('verify_failed')
        stage._commit(built,MODE,'/treasure_availability','Treasure site availability',None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','Saved treasure availability flags could not be verified. No changes applied.') from exc
