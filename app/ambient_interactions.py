"""Known, observed world interaction membership records, independent of story progress."""
import hashlib
import json

import featurelib as fl
import heistprep

SEC=0xa59a2a6d
SECTION=fl.hexid(SEC)
MODE='ambient_interaction'
PREFIX='/ambient_interaction/'
SCRIPT='$0x24d043f2'
INNER='$0x45a134ec'
ITEM='$0xe30a73b2'
# Recorded membership, from saved observations and exact indexed IDs only.
GROUPS={
    'exhausted':('$0x7019b244','Exhausted interactions',{
        0x95d1720a:'LOSPL 07 garage purchase',0x9ba1aefe:'TW 324 garage purchase',
        0x9eb155fe:'Washington Beach garage purchase',0xb1d2df11:'SB 03 garage purchase',
        0xc00677c7:'TW 322 garage purchase',0x0f5c8469:'Starlet garage purchase',
        0x1a31c7f5:'Salton garage purchase',0x614fd9e8:'TW 426 garage purchase',
        0x9b43ef95:'Jason’s house repairs',0x9e9e6f79:'Hollow Earth sinkhole'}),
    'unlocked':('$0xe010903d','Unlocked interactions',{
        0x8fa049cc:'Jason’s mailbox',0x9b43ef95:'Jason’s house repairs',
        0x75e03757:'Bayside apartment',0xb7430edb:'Raul’s security gate'}),
    'discovered':('$0x5e202b2a','Discovered house tasks',{
        0x96bcdfdc:'Railing',0xb226d290:'Wall repairs',0xb418abcd:'Steps',
        0xce6d867a:'Punching bag',0xe03563a1:'Roof',0x3c7fa243:'Paint wall'}),
}
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


def _unique(pairs):
    result=dict(pairs)
    if len(result)!=len(pairs):raise fl.FeatureError("layout_changed")
    return result


def inspect(save):
    if sum(e[0]==SEC for e in save.ents)!=1:raise fl.FeatureError('layout_changed')
    text=save.text(SEC)
    json.loads(text,object_pairs_hook=_unique)
    outer,_=fl.walk(text,SCRIPT,fl.key(SEC),INNER)
    members=fl.members(text,outer)
    if len({k for k,_,_ in members})!=len(members):raise fl.FeatureError('layout_changed')
    arrays={}
    for key,(column,_,_) in GROUPS.items():
        start,end=fl.member(text,outer,column)
        records=[]
        for left,right in fl.elements(text,start):
            record=fl.members(text,left)
            if [name for name,_,_ in record]!=[ITEM]:raise fl.FeatureError('layout_changed')
            ident=heistprep._id(text,record[0][1])
            if not ident or any(ident==r[0] for r in records):raise fl.FeatureError('layout_changed')
            records.append((ident,text[left:right]))
        arrays[key]=(start,end,records)
    return text,arrays


def snapshot(save):
    try:
        text,arrays=inspect(save)
        revision=hashlib.sha256(text).hexdigest()
    except READ_ERRORS:
        return dict(groups=[],problem='The saved interaction lists could not be verified.')
    groups=[]
    for group,(_,title,names) in GROUPS.items():
        ids={ident for ident,_ in arrays[group][2]}
        rows=[]
        for ident,label in names.items():
            value=ident in ids
            row=dict(label=label,value=value)
            if value and len(ids)==1:
                row['reason']='Removing the last record would require an unverified empty-list layout.'
            else:
                row['control']=dict(mode=MODE,section=SECTION,path=PREFIX+group+'/'+fl.hexid(ident),
                                    value=value,expected=[revision,value],type='boolean',recordName=label,label=title)
            rows.append(row)
        groups.append(dict(key=group,title=title,rows=rows,recorded=len(ids),unknown=len(ids-set(names))))
    return dict(groups=groups)


def apply(stage,original,changes,error):
    try:
        old_text,_=inspect(fl.Save(original))
        raw=stage.working_path.read_bytes();saved=fl.Save(raw);text,arrays=inspect(saved)
        if text!=old_text:raise error('stale_field','Another pending edit changed the interaction lists. Review separately.')
        offered={r['control']['path']:r['control'] for g in snapshot(fl.Save(original))['groups'] for r in g['rows'] if 'control' in r}
        targets={group:{} for group in GROUPS}
        effects=[]
        for c in changes:
            control=offered.get(c['path'])
            if not control or c['section']!=SECTION or c['expected']!=control['expected'] or type(c['expected'][-1]) is not bool:
                raise error('stale_field','Reload the verified interaction flag.')
            group,key=c['path'].removeprefix(PREFIX).split('/');ident=int(key,16)
            if ident in targets[group] or type(c['value']) is not bool:
                raise error('bad_value','Choose one state per interaction record.')
            targets[group][ident]=c['value']
            if c['value']!=control['value']:
                effects.append(control['recordName']+' · '+control['label']+' · '+('Record added' if c['value'] else 'Record removed'))
        replacements=[];expected={}
        for group,(start,end,records) in arrays.items():
            chosen=targets[group];ids={ident for ident,_ in records}
            output=[r for r in records if chosen.get(r[0],True)]
            for ident,value in chosen.items():
                if value and ident not in ids:
                    output.append((ident,b'{"%s":{"$data":"0x%08x"}}'%(ITEM.encode(),ident)))
            expected[group]=output
            if output!=records:
                if not output:raise error('not_editable','Keep at least one entry in this interaction list. Empty-list encoding is unverified.')
                replacements.append((start,end,b'['+b','.join(token for _,token in output)+b']'))
        if not replacements:return []
        for start,end,replacement in sorted(replacements,reverse=True):text=fl.splice(text,start,end,replacement)
        saved.set_text(SEC,text);built=saved.build();parsed=fl.Save(built)
        checked,after=inspect(parsed)
        if checked!=text or any(records!=expected[group] for group,(_,_,records) in after.items()):raise fl.FeatureError('verify_failed')
        heistprep._others_unchanged(raw,built,SEC,text)
        stage._commit(built,SECTION,PREFIX,'World interaction records',None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','The saved interaction lists could not be verified. No changes applied.') from exc
