"""Saved 0/2 race availability controls from explicit On-only award rules."""
from collections import defaultdict

import activities2
import featurelib as fl
import garage_shop_services as services

MODE='race_access'
# Rule names and labels are exact catalogue matches or the venue/trial names
# in the existing race records. The additional six stay outside bulk actions.
RACING={
    'unlock_racing_boone_speedway':'Boone Speedway',
    'unlock_racing_gellhorn_raceyway':'Gellhorn Raceway',
    'unlock_racing_illegal_offroad_racing':'Illegal off-road racing',
    'unlock_racing_illegal_street_racing':'Illegal street racing',
    'unlock_racing_thrillbilly':'Thrillbilly Mud Club',
    'unlock_racing_ambrosia':'Ambrosia Raceway',
}
CHALLENGES={
    'unlock_race_challenge_tmc_oval_trials':'Thrillbilly Mud Club - Oval Trial',
    'unlock_race_challenge_tmc_mx_time_trials':'Thrillbilly Mud Club - Dirt Track Trial',
    'unlock_race_challenge_tmc_air_time':'Thrillbilly Mud Club - Air Time Stunt Run',
    'unlock_race_challenge_tmc_hillclimb_trial':'Thrillbilly Mud Club - Hill Climb Trial',
    'unlock_race_challenge_tmc_swamp_run':'Thrillbilly Mud Club - Swamp Run Trial',
    'unlock_race_challenge_tmc_drag_strip':'Thrillbilly Mud Club - Drag Trial',
    'unlock_race_challenge_gir_time_trial':'Gellhorn Raceway - Raceway Trial',
    'unlock_race_challenge_gir_drag_strip':'Gellhorn Raceway - Dragway Trial',
    'unlock_race_challenge_kalaga_cycling_trial':'Mount Kalaga - Cycling Trial',
    'unlock_racing_boone_speedway_trial':'Boone Speedway - Speedway Trial',
    'unlock_racing_ambrosia_trial':'Ambrosia Raceway - Raceway Trial',
    'unlock_race_challenge_hamlet_bmx_stunt_run':'Hamlet - BMX Stunt Run',
    'unlock_race_challenge_waning_sands_challenge':'Waning Sands - Motocross Stunt Run',
    'unlock_race_challenge_gir_challenge':'Gellhorn Raceway - Challenge',
}
BULK={name for name,line in activities2.UNLOCKS if line in ('races','racechallenges')}
GROUPS={'racing':RACING,'racing-challenges':CHALLENGES}
ALL=RACING|CHALLENGES
assert len(ALL)==20 and len(BULK)==14 and BULK<=ALL.keys()


def snapshot(save,tab=None):
    try:states,paths=services.unlocks(save)
    except services.READ_ERRORS:states,paths={},{}
    result=[]
    for name,label in (ALL if tab is None else GROUPS[tab]).items():
        key=fl.hexid(fl.h(name));value=states.get(key)
        row=dict(key=key,label=label,bulk=name in BULK,state='Unlocked' if value==2 else 'Locked' if value==0 else 'Unknown')
        if value in (0,2) and key in paths:
            section,path=paths[key]
            row['control']=dict(mode=MODE,section=section,path=path,label='Race access',recordName=label,type='boolean',value=value==2,expected=value)
        result.append(row)
    return result


def check_conflicts(changes,error):
    chosen={(c['section'].lower().removeprefix('0x'),c['path']) for c in changes if c['mode']==MODE}
    for c in changes:
        if c['mode']==MODE:continue
        section=str(c.get('section','')).lower().removeprefix('0x');other=c['path']
        if any(section==s and (p==other or p.startswith(other.rstrip('/')+'/') or other.startswith(p+'/')) for s,p in chosen):
            raise error('bad_request','Review race access separately from overlapping unlock edits.')


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes())
        def fields(s):return {(r['control']['section'],r['control']['path']):r for r in snapshot(s) if 'control' in r}
        before,current=fields(fl.Save(original)),fields(save);states,_=services.unlocks(save)
        chosen={};by_section=defaultdict(list);effects=[]
        for c in changes:
            target=(c['section'],c['path']);row=before.get(target)
            if not row or row!=current.get(target) or type(c['expected']) is not int or c['expected']!=row['control']['expected']:
                raise error('stale_field','Review the saved race access flag again.')
            key=row['key']
            if key in chosen or type(c['value']) is not bool or c['value']==row['control']['value']:
                raise error('bad_value','Choose each changed race access flag once.')
            value=2 if c['value'] else 0;chosen[key]=value
            by_section[c['section']].append((key,c['path'],value))
            effects.append(row['label']+' · '+('Unlock' if value else 'Lock')+' access')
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
        stage._commit(built,MODE,'/race_access','Race access',None,effects)
        return effects
    except services.READ_ERRORS as exc:
        raise error('not_editable','Saved race access flags could not be verified. No changes applied.') from exc
