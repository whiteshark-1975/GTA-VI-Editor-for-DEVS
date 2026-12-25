"""Per-character read flags for existing delivered social feed posts."""
import json
from collections import Counter

import featurelib as fl
import heistprep
import socialposts as social
import textlabels
from feed_captions import CAPTIONS

MODE='social_feed'
SECTION=fl.hexid(social.SEC)
PREFIX='/social_feed/'
OWNERS={'lucia':(1,2),'jason':(1<<16,2<<16)}
# Dedicated event announcements, completion clues, and post evidence used by event readers.
EXCLUDED={e[k] for e in social.EVENTS for k in ('post','donePost') if e.get(k)} | {
    ident for event in social.MISSABLES for kind,ident in event.get('done',[]) if kind=='post'
} | {0x162fd921,0xe44a767b,0x60116e03,0x3cfda7dc,0x87cfbd83}
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


def _unique(pairs):
    value=dict(pairs)
    if len(value)!=len(pairs):raise fl.FeatureError('layout_changed')
    return value


def inspect(save):
    if sum(e[0]==social.SEC for e in save.ents)!=1:raise fl.FeatureError('layout_changed')
    text=save.text(social.SEC)
    doc=json.loads(text,object_pairs_hook=_unique)[social.SCRIPT][fl.key(social.SEC)][social.INNER][social.K_POSTS]
    _,slots=social._posts(text)
    if len(slots)!=2176 or len(doc)!=len(slots):raise fl.FeatureError('layout_changed')
    records=[]
    for index,span in enumerate(slots):
        if set(doc[index])!={social.K_POSTID,social.K_PFLAGS}:raise fl.FeatureError('layout_changed')
        ident=social._post_id(text,span);start,end=social._flags_span(text,span)
        flags=doc[index][social.K_PFLAGS]
        if type(flags) is not int or not 0<=flags<=fl.M32 or int(text[start:end])!=flags or (not ident and flags):
            raise fl.FeatureError('layout_changed')
        records.append((ident,flags,(start,end)))
    if any(n>1 for ident,n in Counter(r[0] for r in records if r[0]).items()):raise fl.FeatureError('layout_changed')
    return text,records


def title(ident,index):
    kind,text=textlabels.SUFFIX_TEXT.get(ident,(None,None))
    if kind=='post' and text:return text,True
    if ident in CAPTIONS:return CAPTIONS[ident],True
    return f'Delivered post {index+1}',False


def snapshot(save):
    try:
        _,records=inspect(save)
    except READ_ERRORS:
        return dict(rows=[],problem='The saved social feed could not be verified.')
    rows=[];excluded=0
    for index,(ident,flags,_) in enumerate(records):
        if not ident or not any(flags&delivery for _,delivery in OWNERS.values()):continue
        if ident in EXCLUDED:
            excluded+=1;continue
        name,known=title(ident,index)
        row=dict(name=name,known=known,owners={})
        for who,(read,delivery) in OWNERS.items():
            row['owners'][who]=dict(section=SECTION,mode=MODE,path=f'{PREFIX}{who}/{ident:08x}',
                type='boolean',value=bool(flags&read),expected=[index,flags],recordName=name,label=who.title()+' · Read') if flags&delivery else None
        rows.append(row)
    totals={who:dict(delivered=sum(r['owners'][who] is not None for r in rows),
                     unread=sum(r['owners'][who] is not None and not r['owners'][who]['value'] for r in rows)) for who in OWNERS}
    return dict(rows=rows,registered=sum(bool(i) for i,_,_ in records),excluded=excluded,totals=totals)


def apply(stage,original,changes,error):
    try:
        old_text,_=inspect(fl.Save(original));raw=stage.working_path.read_bytes();save=fl.Save(raw)
        text,records=inspect(save)
        if text!=old_text:raise error('stale_field','Another pending edit changed the social feed. Review separately.')
        offered={c['path']:c for row in snapshot(save)['rows'] for c in row['owners'].values() if c is not None}
        seen=set();desired={};counts={who:[0,0] for who in OWNERS}
        names=[]
        for change in changes:
            path=change['path'];control=offered.get(path)
            if not control or change['section']!=SECTION or change['expected']!=control['expected'] or any(type(x) is not int for x in change['expected']):
                raise error('stale_field','This delivered post or owner could not be verified. Reload the social feed.')
            if path in seen or type(change['value']) is not bool:raise error('bad_value','Choose each owner’s post state once.')
            seen.add(path);who=path.removeprefix(PREFIX).split('/')[0]
            index,flags=control['expected'];read,delivery=OWNERS[who]
            if not flags&delivery:raise error('not_editable','The post has not been delivered to this character.')
            if change['value']==control['value']:continue
            old=desired.get(index,flags);desired[index]=(old|read) if change['value'] else (old&~read)
            counts[who][0 if change['value'] else 1]+=1
            names.append(control['recordName']+' · '+who.title()+' · '+('Read' if change['value'] else 'Unread'))
        if not desired:return []
        edits=[]
        for index,value in desired.items():
            ident,flags,(start,end)=records[index]
            if ident in EXCLUDED or (value^flags)&~social.SEEN:raise fl.FeatureError('verify_failed')
            edits.append((start,end,str(value).encode('ascii')))
        for start,end,replacement in sorted(edits,reverse=True):text=fl.splice(text,start,end,replacement)
        save.set_text(social.SEC,text);built=save.build();parsed=fl.Save(built)
        checked,after=inspect(parsed)
        if checked!=text or [(i,f) for i,f,_ in after]!=[(i,desired.get(n,f)) for n,(i,f,_) in enumerate(records)]:
            raise fl.FeatureError('verify_failed')
        heistprep._others_unchanged(raw,built,social.SEC,text)
        stage._commit(built,SECTION,PREFIX,'Social feed read flags',None,names)
        return [f'{who.title()} · {read} marked read · {unread} marked unread' for who,(read,unread) in counts.items() if read or unread]
    except READ_ERRORS as exc:
        raise error('not_editable','The saved social feed could not be verified. No changes applied.') from exc
