"""Optional saved cheat flags, verified independently of the menu catalogue."""
from collections import defaultdict

import featurelib as fl
import weaponunlocks
from cheat_extras import _parts, READ_ERRORS

MODE='optional_cheat'
MASK=2
SPECS={
    '21f9d5cb':('unlock_cheat_vehicle_spawn_lowline',0x7f587594,'Spawn Lowline'),
    '4d184a67':('unlock_cheat_vehicle_spawn_mamba_gt',0x6df5d2cf,'Spawn Mamba GT'),
    '27db004a':('unlock_cheat_ultra_force_ped',0x6df5d2cf,'Ultra Force · Pedestrians'),
    'de6a8ada':('unlock_cheat_ultra_force_vehicle',0x7f587594,'Ultra Force · Vehicles'),
}
assert all(fl.h(name)==int(key,16) for key,(name,section,label) in SPECS.items())


def snapshot(save):
    try:found,lists=weaponunlocks._lists(save)
    except READ_ERRORS:found,lists={},{}
    rows=[]
    for key,(_,section,label) in SPECS.items():
        row=dict(key=key,label=label,state='Unknown')
        record=found.get(int(key,16))
        if record is not None:
            index,pos,value=record
            if save.ents[index][0]==section and sum(e[0]==section for e in save.ents)==1 and lists[index][1][pos]==str(value).encode('ascii'):
                base=f'/{fl.CODE}/{fl.key(section)}'
                row.update(state='On' if value&MASK else 'Off',control=dict(mode=MODE,section=fl.hexid(section),
                    path=f'{base}/{weaponunlocks.K_STATES}/$data/{pos}',sourceIdPath=f'{base}/{weaponunlocks.K_IDS}/$data/{pos}',
                    label=label,recordName=label,type='boolean',value=bool(value&MASK),expected=value))
        rows.append(row)
    return rows


def check_conflicts(save,changes,error):
    fields={(r['control']['section'],r['control']['path']):r['control'] for r in snapshot(save) if 'control' in r}
    selected=[fields[(c['section'],c['path'])] for c in changes if c['mode']==MODE and (c['section'],c['path']) in fields]
    for c in changes:
        if c['mode']==MODE:continue
        section=c['section'].lower().removeprefix('0x');parts=_parts(c['path'])
        for field in selected:
            if section==field['section']:
                for name in ('path','sourceIdPath'):
                    target=_parts(field[name])
                    if target[:len(parts)]==parts or parts[:len(target)]==target:
                        raise error('bad_request','Review the optional cheat separately from the overlapping saved field.')


def apply(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes())
        def fields(s):return {(r['control']['section'],r['control']['path']):r for r in snapshot(s) if 'control' in r}
        before,current=fields(fl.Save(original)),fields(save);found,_=weaponunlocks._lists(save)
        chosen={};by_section=defaultdict(list);effects=[]
        for c in changes:
            target=(c['section'],c['path']);row=before.get(target)
            if not row or row!=current.get(target) or type(c['expected']) is not int or c['expected']!=row['control']['expected']:
                raise error('stale_field','Review the optional saved cheat flag again.')
            ident=int(row['key'],16);index,pos,old=found[ident]
            if ident in chosen or type(c['value']) is not bool or c['value']==bool(old&MASK):
                raise error('bad_value','Choose each changed optional cheat flag once.')
            value=old|MASK if c['value'] else old&~MASK
            chosen[ident]=(index,pos,value);by_section[c['section']].append((c['path'],old,value))
            effects.append(row['label']+' · Saved flag '+('on' if c['value'] else 'off')+' · In-game effect unverified')
        for section,edits in by_section.items():
            sec=int(section,16);text=save.text(sec);spans=[]
            for path,old,value in edits:
                tokens=path.split('/')[1:];start,_=fl.walk(text,*tokens[:-1]);left,right=fl.elements(text,start)[int(tokens[-1])]
                if text[left:right]!=str(old).encode('ascii'):raise fl.FeatureError('verify_failed')
                spans.append((left,right,str(value).encode('ascii')))
            for left,right,value in sorted(spans,reverse=True):text=fl.splice(text,left,right,value)
            save.set_text(sec,text)
        built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs or weaponunlocks._lists(parsed)[0]!=found|chosen:raise fl.FeatureError('verify_failed')
        stage._commit(built,MODE,'/optional_cheat','Optional saved cheat flags',None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','Saved optional cheat flags could not be verified. No changes applied.') from exc
