"""Garage shop service availability and optional separate award history."""
from collections import defaultdict

import featurelib as fl
import guns
import progression_catalog as pc
import weaponunlocks
import rangerewards

MODE='garage_service'
SALES_MODE='garage_sales'
SALES_KEY='9dea54fb'
assert fl.h('unlock_paynspray_sell_vehicles')==int(SALES_KEY,16)
SECTION='7f587594'
HISTORY_SECTION=fl.hexid(guns.SEC)
PREFIX='/garage_service/'
GROUPS={
    'registration':('Vehicle registration',0x7e6fb4fa,{'4e3a9baf':'Registration fee','c5148b35':'Registration service'}),
    'tracker':('Standard tracker removal',0xa2e37de1,{'9e77f306':'Tracker removal fee'}),
}
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)
assert rangerewards.FLAGS==14


def unlocks(save):
    # Engine parser refuses duplicated or malformed paired arrays.
    weaponunlocks._lists(save)
    paths={};states=pc._unlock_states(save,paths)
    return states,paths


def histories(save):
    result={who:None for who in guns.NTH}
    try:
        if sum(e[0]==guns.SEC for e in save.ents)!=1:return result
        _,invs=guns._inventories(save.text(guns.SEC))
        for who,n in guns.NTH.items():
            guns._view(invs[n],who);awards=guns._award_ids(invs[n],missing_ok=True)
            if awards is not None:
                ids,counts=awards
                if len(ids)==len(set(ids)) and all(type(v) is int and v>0 for v in counts):result[who]=dict(zip(ids,counts,strict=True))
    except READ_ERRORS:pass
    return result


def snapshot(save):
    try:states,paths=unlocks(save)
    except READ_ERRORS:states,paths={},{}
    history=histories(save);rows=[]
    for key,(title,award,members) in GROUPS.items():
        values={ident:states.get(ident) if paths.get(ident,('',))[0]==SECTION else None for ident in members}
        known=all(v in (0,14,15) for v in values.values())
        available=known and all(v&14==14 for v in values.values())
        counts={who:history[who].get(award,0) if history[who] is not None else None for who in guns.NTH}
        row=dict(key=key,title=title,state='Available' if available else 'Partial' if known and any(values.values()) else 'Unavailable' if known else 'Unknown',
                 members=[dict(label=label,value=values[ident]) for ident,label in members.items()],history=counts)
        expected=list(values.values())
        if known and not available:
            row['unlockControl']=dict(mode=MODE,section=SECTION,path=PREFIX+key+'/unlock',type='boolean',value=False,
                expected=expected,label='Unlock '+title,recordName=title)
        if not known:row['reason']='One or more saved service states are unverified.'
        if known and all(count is not None for count in counts.values()) and any(count==0 for count in counts.values()):
            row['historyControl']=dict(mode=MODE,section=HISTORY_SECTION,path=PREFIX+key+'/history',type='boolean',value=False,
                expected=expected+list(counts.values()),label='Record missing '+title+' award history',recordName=title)
        elif any(count is None for count in counts.values()):row['historyReason']='One or both saved award arrays could not be verified.'
        rows.append(row)
    return dict(rows=rows,sales=sales_snapshot(save))


def check_conflicts(save,changes,error):
    selected={c['path'].removeprefix(PREFIX).split('/')[0] for c in changes if c['mode']==MODE and c['path'].startswith(PREFIX)}
    if not selected:return
    try:_,paths=unlocks(save)
    except READ_ERRORS:return
    targets=[paths[ident] for key in selected if key in GROUPS for ident in GROUPS[key][2] if ident in paths]
    for c in changes:
        if c['mode']==MODE:continue
        section=str(c.get('section','')).lower().removeprefix('0x');path=c['path']
        if any(section==s and (p==path or p.startswith(path.rstrip('/')+'/') or path.startswith(p+'/')) for s,p in targets):
            raise error('bad_request','Apply these garage service flags separately from overlapping raw unlock edits.')


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();save=fl.Save(raw)
        old=snapshot(fl.Save(original));current=snapshot(save)
        def offered(data):return {r[k]['path']:r[k] for r in data['rows'] for k in ('unlockControl','historyControl') if k in r}
        before,now=offered(old),offered(current);selected=defaultdict(set);seen=set()
        for c in changes:
            path=c['path'];control=before.get(path)
            if not control or c['section']!=control['section'] or c['expected']!=control['expected'] or any(type(a) is not type(b) for a,b in zip(c['expected'],control['expected'],strict=True)) or control!=now.get(path):
                raise error('stale_field','Review the saved garage service and award history again.')
            if c['value'] is not True or path in seen:raise error('bad_value','Choose each missing service record once.')
            seen.add(path);key,action=path.removeprefix(PREFIX).split('/');selected[key].add(action)
        states,paths=unlocks(save);edits={};awards=defaultdict(list);effects=[]
        rows={r['key']:r for r in current['rows']}
        for key,actions in selected.items():
            title,award,members=GROUPS[key];row=rows[key]
            if 'unlock' in actions:
                edits.update({ident:15 for ident in members if states[ident]==0})
                effects.append(title+' · Set missing service flags to the observed available state')
            if 'history' in actions:
                if 'unlock' not in actions and row['state']!='Available':
                    raise error('bad_value','Choose the related service unlock before recording its award history.')
                for who,count in row['history'].items():
                    if count==0:awards[who].append(award)
                effects.append(title+' · Record missing history for '+', '.join(who.title() for who,count in row['history'].items() if count==0))
        if edits:
            text=save.text(int(SECTION,16));replacements=[]
            for ident,value in edits.items():
                path=paths[ident][1];a,b=fl.walk(text,*path.split('/')[1:-1]);spans=fl.elements(text,a)
                left,right=spans[int(path.rsplit('/',1)[1])]
                if text[left:right]!=b'0':raise fl.FeatureError('verify_failed')
                replacements.append((left,right,b'15'))
            for left,right,value in sorted(replacements,reverse=True):text=fl.splice(text,left,right,value)
            save.set_text(int(SECTION,16),text)
        if awards:
            text=save.text(guns.SEC);_,invs=guns._inventories(text)
            views={who:guns._view(invs[guns.NTH[who]],who) for who in awards}
            plans={who:dict(rows=[],off=[],awards=ids) for who,ids in awards.items()}
            updated,_=guns._write_kits(text,invs,views,plans)
            _,after=guns._inventories(updated)
            for who,ids in awards.items():
                n=guns.NTH[who];old_ids,old_counts=guns._award_ids(invs[n]);
                if guns._award_ids(after[n])!=(old_ids+ids,old_counts+[1]*len(ids)):raise fl.FeatureError('verify_failed')
            save.set_text(guns.SEC,updated)
        built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs or unlocks(parsed)[0]!=states|edits:raise fl.FeatureError('verify_failed')
        stage._commit(built,SECTION,PREFIX,'Garage shop services',None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','The saved garage service records could not be verified. No changes applied.') from exc


def sales_snapshot(save):
    row=dict(title='Pay \u2019n\u2019 Spray vehicle sales',state='Unknown')
    try:
        states,paths=unlocks(save);value=states.get(SALES_KEY)
        if value in (0,6) and SALES_KEY in paths:
            section,path=paths[SALES_KEY]
            row['state']='Available' if value else 'Unavailable'
            row['control']=dict(mode=SALES_MODE,section=section,path=path,type='boolean',value=value==6,expected=value,
                                label='Vehicle sales availability',recordName=row['title'])
    except READ_ERRORS:pass
    return row


def check_sales_conflicts(changes,error):
    targets={(c['section'].lower().removeprefix('0x'),c['path']) for c in changes if c['mode']==SALES_MODE}
    for c in changes:
        if c['mode']==SALES_MODE:continue
        section=str(c.get('section','')).lower().removeprefix('0x');other=c['path']
        if any(section==s and (p==other or p.startswith(other.rstrip('/')+'/') or other.startswith(p+'/')) for s,p in targets):
            raise error('bad_request','Review vehicle sales availability separately from overlapping unlock edits.')


def apply_sales(stage,original,changes,error):
    try:
        save=fl.Save(stage.working_path.read_bytes());before=sales_snapshot(fl.Save(original));current=sales_snapshot(save)
        if len(changes)!=1:raise error('bad_value','Choose the vehicle sales availability once.')
        c=changes[0];control=before.get('control')
        if not control or before!=current or c['section']!=control['section'] or c['path']!=control['path'] or type(c['expected']) is not int or c['expected']!=control['expected']:
            raise error('stale_field','Review the saved vehicle sales availability again.')
        if type(c['value']) is not bool or c['value']==control['value']:
            raise error('bad_value','Choose a different vehicle sales availability state.')
        value=6 if c['value'] else 0;states,_=unlocks(save)
        sec=int(c['section'],16);text=save.text(sec);tokens=c['path'].split('/')[1:]
        start,_=fl.walk(text,*tokens[:-1]);left,right=fl.elements(text,start)[int(tokens[-1])]
        if text[left:right]!=str(control['expected']).encode('ascii'):raise fl.FeatureError('verify_failed')
        save.set_text(sec,fl.splice(text,left,right,str(value).encode('ascii')))
        built=save.build();parsed=fl.Save(built)
        if parsed.secs!=save.secs or unlocks(parsed)[0]!=states|{SALES_KEY:value}:raise fl.FeatureError('verify_failed')
        effects=[before['title']+' \u00b7 '+('Unlock' if value else 'Lock')+' availability']
        stage._commit(built,SALES_MODE,'/garage_sales','Vehicle sales availability',None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','Saved vehicle sales availability could not be verified. No changes applied.') from exc
