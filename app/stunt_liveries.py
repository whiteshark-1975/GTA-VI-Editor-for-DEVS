"""Sanchez livery availability rewards for completed stunt jumps."""
import featurelib as fl
import garage_shop_services
import preset_stunts

MODE='stunt_livery'
PREFIX='/stunt_livery/'
OFFER_PREFIX='stunt_livery_'
LABELS={'5fd19d8e':'Sanchez · Berserker Rush Blue','7488c6fc':'Sanchez · Berserker Rush Green'}
READ_ERRORS=garage_shop_services.READ_ERRORS


def snapshot(save):
    try:states,paths=garage_shop_services.unlocks(save)
    except READ_ERRORS:states,paths={},{}
    result=[]
    for key,label in LABELS.items():
        value=states.get(key);row=dict(key=key,label=label,state=value if value in (13,15) else None)
        if value in (13,15) and key in paths:
            section,path=paths[key];row['location']=(section,path)
            if value==13:row['control']=dict(mode=MODE,section=section,path=path,type='boolean',value=False,expected=13,label='Unlock livery',recordName=label)
        result.append(row)
    return result


def patch(raw,key,expected,value,error):
    save=fl.Save(raw);states,paths=garage_shop_services.unlocks(save)
    if key not in LABELS or expected not in (13,15) or value not in (13,15) or expected==value or states.get(key)!=expected or key not in paths:
        raise error('stale_field','Review the saved Sanchez livery flag again.')
    section,path=paths[key];sec=int(section,16);text=save.text(sec);tokens=path.split('/')[1:]
    start,_=fl.walk(text,*tokens[:-1]);left,right=fl.elements(text,start)[int(tokens[-1])]
    if text[left:right]!=str(expected).encode('ascii'):raise error('stale_field','The saved livery flag changed.')
    save.set_text(sec,fl.splice(text,left,right,str(value).encode('ascii')))
    built=save.build();parsed=fl.Save(built)
    if parsed.secs!=save.secs or garage_shop_services.unlocks(parsed)[0]!=states|{key:value}:
        raise error('write_failed','The saved livery flag could not be verified.')
    return built


def explicit_targets(save,changes):
    targets=set()
    for row in snapshot(save):
        if 'location' not in row:continue
        section,path=row['location']
        for c in changes:
            if str(c.get('section','')).lower().removeprefix('0x')==section and (c['path']==path or path.startswith(c['path'].rstrip('/')+'/') or c['path'].startswith(path+'/')):
                targets.add(row['key'])
    return targets


def check_conflicts(save,changes,error):
    direct=[c for c in changes if c['mode']==MODE]
    other=[c for c in changes if c['mode']!=MODE]
    if explicit_targets(save,direct)&explicit_targets(save,other):
        raise error('bad_request','Review Sanchez livery availability separately from overlapping raw unlock edits.')


def apply(stage,original,changes,error):
    try:
        before={r['location']:r for r in snapshot(fl.Save(original)) if 'control' in r}
        current={r['location']:r for r in snapshot(stage._save) if 'control' in r};selected=set()
        for c in changes:
            target=(c['section'],c['path']);row=before.get(target)
            if not row or row!=current.get(target) or type(c['expected']) is not int or c['expected']!=13:
                raise error('stale_field','Review the saved Sanchez livery availability again.')
            key=row['key']
            if key in selected or c['value'] is not True:raise error('bad_value','Choose each locked livery once.')
            selected.add(key)
            built=patch(stage.working_path.read_bytes(),key,13,15,error)
            stage._commit(built,MODE,PREFIX+key,LABELS[key],13,15)
        return [LABELS[k]+' · Unlock availability' for k in selected]
    except READ_ERRORS as exc:
        raise error('not_editable','Saved Sanchez livery flags could not be verified. No changes applied.') from exc


def offers(editor,stage,changes,session_grant):
    before=preset_stunts.jump_count(editor._save.text(fl.STATS));after=preset_stunts.jump_count(stage._save.text(fl.STATS))
    if before is None or after is None or (before==130)==(after==130):return []
    old=snapshot(editor._save);current=snapshot(stage._save);explicit=explicit_targets(editor._save,changes)
    result=[]
    for prior,now in zip(old,current,strict=True):
        key=prior['key'];state=prior['state']
        if key in explicit or prior!=now:continue
        grant=after==130 and state==13
        remove=before==130 and state==15 and session_grant(editor,PREFIX+key)
        if grant or remove:result.append(dict(mode=OFFER_PREFIX+key,name=LABELS[key],action='Grant' if grant else 'Remove',group='Stunt jumps',before=before,after=after,needed=130,
            detail=f'Stunt jumps · {before} → {after} / 130 · livery availability only'))
    return result


def decide(stage,offer,selected,error):
    key=offer['mode'].removeprefix(OFFER_PREFIX);grant=offer['action']=='Grant';path=PREFIX+key
    if selected:
        old,value=(13,15) if grant else (15,13)
        built=patch(stage.working_path.read_bytes(),key,old,value,error)
        stage._commit(built,MODE,path,LABELS[key],old,value)
        stage._history[-1]['linkedGrant']=grant
    elif not grant:stage._history[-1].setdefault('keptRewards',[]).append(path)
