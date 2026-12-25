"""Per-owner saved phone settings, preserving all unobserved app bits."""
from functools import reduce
from operator import or_

import featurelib as fl
import heistprep
import phonecontacts as phones

MODE='phone_settings'
SECTION=fl.hexid(phones.SEC)
PATH=(phones.SCRIPT,fl.key(phones.SEC),phones.INNER,phones.K_SIMS)
OWNERS={'jason':phones.SIMS['j'],'lucia':phones.SIMS['l']}
FIELDS={'ringtone':'$0xdc742dba','apps':'$0x13964c2c','theme':'$0x056fb7e4'}
RINGTONES={0x1aac98d3:'Ringtone 02',0x21752790:'Ringtone 10'}
assert fl.h('cellphone_ringtone_02')==0x1aac98d3 and fl.h('cellphone_ringtone_10')==0x21752790
PRESETS={
    'jason':{0:'Observed save',512:'Chapter 1 · Lab Fees checkpoint',3631:'Observed save',7791:'Additional observed save',8111:'999% reference save'},
    'lucia':{0:'Observed save',3631:'Observed save',7727:'999% reference save',7791:'Additional observed save'},
}
MASKS={who:reduce(or_,presets,0) for who,presets in PRESETS.items()}
BITS={who:[bit for bit in range(13) if mask&(1<<bit)] for who,mask in MASKS.items()}
MINIMUM=-(1<<31)
MAXIMUM=(1<<31)-1
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


def records(save):
    if sum(e[0]==phones.SEC for e in save.ents)!=1:raise fl.FeatureError('phone_settings_layout')
    text=save.text(phones.SEC);start=0
    for key in PATH:
        matches=[a for name,a,_ in fl.members(text,start) if name==key]
        if len(matches)!=1:raise fl.FeatureError('phone_settings_layout')
        start=matches[0]
    result={};seen=set()
    for index,(left,_) in enumerate(fl.elements(text,start)):
        members=fl.members(text,left);names=[name for name,_,_ in members]
        if len(set(names))!=len(names) or phones.K_SIMID not in names:raise fl.FeatureError('phone_settings_layout')
        spans={name:(a,b) for name,a,b in members};sim=heistprep._id(text,spans[phones.K_SIMID][0])
        if sim in seen:raise fl.FeatureError('phone_settings_layout')
        seen.add(sim)
        who=next((k for k,v in OWNERS.items() if v==sim),None)
        if who is None:continue
        values={}
        for field,name in FIELDS.items():
            if name not in spans:raise fl.FeatureError('phone_settings_layout')
            a,b=spans[name];value=phones._int(text,a,b)
            if text[a:b]!=str(value).encode('ascii') or not MINIMUM<=value<=fl.M32:raise fl.FeatureError('phone_settings_layout')
            values[field]=dict(value=value,span=(a,b),path='/'+ '/'.join((*PATH,str(index),name)))
        result[who]=dict(sim=sim,values=values)
    if result.keys()!=OWNERS.keys():raise fl.FeatureError('phone_settings_layout')
    return result


def snapshot(save):
    try:source=records(save)
    except READ_ERRORS:return dict(problem='Saved SIM settings could not be verified.',owners=[])
    owners=[]
    for who,record in source.items():
        row=dict(owner=who,bits=BITS[who],presets=[dict(value=n,source=label) for n,label in PRESETS[who].items()],controls={})
        for field,info in record['values'].items():
            raw=info['value'];label={'ringtone':'Ringtone','apps':'Saved app bits','theme':'Theme ID'}[field]
            control=dict(mode=MODE,section=SECTION,path=info['path'],type='integer',recordName=who.title()+' · '+label,
                         label=label,owner=who,setting=field,value=raw,expected=[record['sim'],raw])
            if field=='ringtone':
                options={str(k):v for k,v in RINGTONES.items()}
                if raw not in RINGTONES:options[str(raw)]='Saved unrecognised ringtone'
                control['options']=options
            elif field=='apps':
                control['value']=raw&MASKS[who];row['savedMask']=str(raw)
                row['unobservedBits']=str((raw&fl.M32)&~MASKS[who])
            elif field=='theme':
                control.update(minimum=MINIMUM,maximum=MAXIMUM)
            row['controls'][field]=control
        owners.append(row)
    return dict(owners=owners)


def check_conflicts(changes,error):
    targets={(c['section'].lower().removeprefix('0x'),c['path']) for c in changes if c['mode']==MODE}
    for c in changes:
        if c['mode']==MODE:continue
        section=str(c.get('section','')).lower().removeprefix('0x');other=c['path']
        if any(section==s and (p==other or p.startswith(other.rstrip('/')+'/') or other.startswith(p+'/')) for s,p in targets):
            raise error('bad_request','Review phone settings separately from overlapping raw SIM edits.')


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes());before=snapshot(fl.Save(original));current=snapshot(save)
        def fields(data):return {c['path']:c for row in data['owners'] for c in row['controls'].values()}
        old,now=map(fields,(before,current));source=records(save);chosen=set();patches=[];effects=[];expected={who:{field:record['values'][field]['value'] for field in FIELDS} for who,record in source.items()}
        for c in changes:
            path=c['path'];control=old.get(path)
            if not control or control!=now.get(path) or c['section']!=SECTION or c['expected']!=control['expected'] or not all(type(v) is int for v in c['expected']):
                raise error('stale_field','Review the saved phone settings again.')
            value=c['value'];who=control['owner'];field=control['setting'];raw=control['expected'][1]
            if path in chosen or type(value) is not int or value==control['value']:
                raise error('bad_value','Choose each changed phone setting once.')
            chosen.add(path)
            if field=='ringtone':
                if value not in RINGTONES:raise error('bad_value','Choose an observed ringtone.')
            elif field=='apps':
                if value<0 or value&~MASKS[who]:raise error('bad_value','Choose only app bits observed on this phone.')
                value=(raw&~MASKS[who])|value
            elif not MINIMUM<=value<=MAXIMUM:
                raise error('bad_value','Enter an exact signed 32-bit theme ID.')
            left,right=source[who]['values'][field]['span'];patches.append((left,right,str(value).encode('ascii')))
            expected[who][field]=value
            effects.append(control['recordName']+' · '+(RINGTONES[value] if field=='ringtone' else str(raw)+' → '+str(value)))
        text=save.text(phones.SEC)
        for left,right,value in sorted(patches,reverse=True):text=fl.splice(text,left,right,value)
        save.set_text(phones.SEC,text);built=save.build();parsed=fl.Save(built);after=records(parsed)
        if parsed.secs!=save.secs or {who:{field:r['values'][field]['value'] for field in FIELDS} for who,r in after.items()}!=expected:
            raise fl.FeatureError('verify_failed')
        stage._commit(built,SECTION,'/phone_settings','Phone settings',None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','Saved phone settings could not be verified. No changes applied.') from exc
