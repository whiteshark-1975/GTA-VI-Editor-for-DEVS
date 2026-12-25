"""Guarded active bank heist preparation edits from existing saved records."""
import hashlib
from collections import Counter

import featurelib as fl
import heistprep as heist

MODE='heist_prep'
SECTION=fl.hexid(heist.SEC)
PREFIX='/heist_prep/'
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)
REASONS={
    'not_active':'The bank heist is not active in this save.',
    'heist_done':'The bank heist is already complete.',
    'no_towers':'Hidden Charges has no recorded tower yet.',
    'all_towers':'All three towers are already recorded.',
    'out_of_step':'The saved unlock records are inconsistent.',
    'has_intel':'Monty’s intel is already recorded.',
    'no_missing_link':'The Missing Link has not been recorded.',
    'ambiguous':'The heist records or active heist could not be verified.',
}


def inspect(save):
    if sum(e[0]==heist.SEC for e in save.ents)!=1:raise fl.FeatureError('layout_changed')
    text=save.text(heist.SEC)
    _,records,active=heist._records(text)
    pairs=[(h,u) for h,u,_,_ in records]
    if len(set(pairs))!=len(pairs) or len(set(active))!=len(active) or ((0,0) in pairs and len(pairs)!=1):
        raise fl.FeatureError('layout_changed')
    return text,pairs,active


def controls(save,report):
    result={}
    try:
        text,_,active=inspect(save)
        revision=hashlib.sha256(text).hexdigest()
    except READ_ERRORS:
        revision=None;active=[]
    for key,source,offer,field,kind,label in (
            ('towers',report['towers'],'canRaise','count','integer','Hidden Charges · Towers'),
            ('intel',report['intel'],'canAdd','have','boolean','Monty’s intel')):
        can=source[offer] and revision is not None and active==[heist.BANK]
        value=source[field]
        reason=REASONS.get(source.get('why'),REASONS['ambiguous']) if revision is not None and not source[offer] else REASONS['ambiguous']
        row=dict(value=value,reason=None if can else reason)
        if can:
            row['control']=dict(mode=MODE,section=SECTION,path=PREFIX+key,expected=revision,value=value,
                                type=kind,recordName='The Cartel Heist',label=label)
            if key=='towers':row['control']['options']={n:str(n)+' / 3 towers' for n in range(value,4)}
        result[key]=row
    return result


def apply(stage,original,changes,error):
    try:
        baseline=fl.Save(original);raw=stage.working_path.read_bytes();save=fl.Save(raw)
        old_text,_,_=inspect(baseline)
        text,pairs,active=inspect(save)
        if text!=old_text:raise error('stale_field','Another pending edit changed the heist board. Review separately.')
        offered=controls(baseline,heist.read(original))
        choice={}
        for c in changes:
            key=c['path'].removeprefix(PREFIX)
            row=offered.get(key)
            if not row or not row.get('control') or c['section']!=SECTION or c['path']!=PREFIX+key:
                raise error('not_editable',row['reason'] if row else 'Choose an eligible bank heist preparation edit.')
            if c['expected']!=row['control']['expected']:
                raise error('stale_field','The heist board changed. Reload Story Recap.')
            if key in choice:raise error('bad_request','Choose each bank preparation edit once.')
            value=c['value']
            if key=='towers':
                if type(value) not in (int,str) or str(value) not in ('2','3') or int(value)<=row['value']:
                    raise error('bad_value','Choose a higher recorded tower count, up to three.')
                choice[key]=int(value)
            elif value is True:choice[key]=True
            else:raise error('bad_value','Only record missing Monty’s intel.')
        built,log=heist.apply(raw,choice)
        parsed=fl.Save(built);after_text,after_pairs,after_active=inspect(parsed)
        report=heist.read(built)
        additions=[]
        if choice.get('intel'):additions.append((heist.BANK,heist.INTEL))
        if 'towers' in choice:
            have={u for h,u in pairs if h==heist.BANK and u in heist.TOWERS}
            adds=[u for u in heist.TOWERS if u not in have][:choice['towers']-offered['towers']['value']]
            additions.extend(p for u in adds for p in ((0,u),(heist.BANK,u)))
        if not log or Counter(after_pairs)!=Counter(pairs+additions) or after_active!=active or (
                'towers' in choice and report['towers']['count']!=choice['towers']) or (
                choice.get('intel') and not report['intel']['have']):raise fl.FeatureError('verify_failed')
        heist._others_unchanged(raw,built,heist.SEC,after_text)
        stage._commit(built,SECTION,PREFIX,'Bank heist preparation',
                      {key:offered[key]['value'] for key in choice},choice)
        effects=[]
        if 'towers' in choice:effects.append(f"Hidden Charges · {offered['towers']['value']} → {choice['towers']} rigged towers · paired records added")
        if choice.get('intel'):effects.append("Monty’s intel · Missing → Recorded")
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','The saved bank preparation records could not be verified. No changes applied.') from exc
