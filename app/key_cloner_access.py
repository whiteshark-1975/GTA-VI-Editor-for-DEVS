"""Shared Key Cloner access, independent of physical inventory and Help topics."""
import featurelib as fl
import garage_shop_services as services

MODE='key_cloner_access'
KEY='80718941'
assert fl.h('tool_key_cloner')==int(KEY,16)


def snapshot(save):
    try:
        states,paths=services.unlocks(save)
        value=states.get(KEY)
        if value in (0,2) and KEY in paths:
            section,path=paths[KEY]
            return dict(section=section,path=path,mode=MODE,label='Shared Key Cloner access',recordName='Key Cloner access',type='boolean',value=value==2,expected=value)
    except services.READ_ERRORS:
        pass
    return None


def check_conflicts(save,changes,error):
    control=snapshot(save)
    if not control:return
    path=control['path']
    for c in changes:
        other=c['path'];section=str(c.get('section','')).lower().removeprefix('0x')
        if c['mode']!=MODE and section==control['section'] and (other==path or path.startswith(other.rstrip('/')+'/') or other.startswith(path+'/')):
            raise error('bad_request','Review Key Cloner access separately from overlapping unlock edits.')


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();save=fl.Save(raw)
        field=snapshot(fl.Save(original));current=snapshot(save)
        if len(changes)!=1:raise error('bad_value','Choose the shared Key Cloner flag once.')
        c=changes[0]
        if not field or field!=current or c['section']!=field['section'] or c['path']!=field['path'] or type(c['expected']) is not int or c['expected']!=field['expected']:
            raise error('stale_field','Review the shared Key Cloner access again.')
        if type(c['value']) is not bool or c['value']==field['value']:
            raise error('bad_value','Choose a different shared Key Cloner access state.')
        value=2 if c['value'] else 0;states,_=services.unlocks(save)
        section=int(c['section'],16);text=save.text(section);tokens=c['path'].split('/')[1:]
        start,_=fl.walk(text,*tokens[:-1]);left,right=fl.elements(text,start)[int(tokens[-1])]
        if text[left:right]!=str(field['expected']).encode('ascii'):raise fl.FeatureError('verify_failed')
        save.set_text(section,fl.splice(text,left,right,str(value).encode('ascii')))
        built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs or services.unlocks(parsed)[0]!=states|{KEY:value}:raise fl.FeatureError('verify_failed')
        effects=['Key Cloner access · '+('Unlock for both characters' if value else 'Lock for both characters')]
        stage._commit(built,MODE,'/key_cloner_access','Shared Key Cloner access',None,effects)
        return effects
    except services.READ_ERRORS as exc:
        raise error('not_editable','Saved Key Cloner access could not be verified. No changes applied.') from exc
