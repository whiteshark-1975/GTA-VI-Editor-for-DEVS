"""Additive hunting sale history using exact verified commodity prices."""
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import featurelib as fl
import category_views

MODE="hunting_sale"
SECTION=f"{fl.STATS:08x}"
PREFIX="/hunting_sale/"
SOLD="huntinganimalssold"
CASH="huntingcashcollected"
UNIQUE="uniquehuntinganimalssold"
LEGENDARY="uniquehuntinglegendaryanimalssold"
MOST_SOLD="huntingmostsoldanimalspecies"
MOST_CASH="huntingmostprofitableanimalspecies"
ANIMAL=fl.h("animal")
BRET=fl.h("cs_bret_vogel")
OWNER=fl.h(fl.STORY)
KINDS={SOLD:"u32",CASH:"int64",UNIQUE:"u32",LEGENDARY:"u32",MOST_SOLD:"u32",MOST_CASH:"u32"}
TOTALS=[(b,q) for b in (SOLD,CASH) for q in (ANIMAL,BRET)]+[(b,ANIMAL) for b in (UNIQUE,LEGENDARY,MOST_SOLD,MOST_CASH)]
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


@lru_cache(maxsize=1)
def catalogue():
    raw=json.loads(Path(__file__).with_name('hunting-prices.json').read_text(encoding='utf8'))
    if len(raw)!=69 or any(type(price) is not int or price<=0 for row in raw.values() for _,price in row['prices'].values()):
        raise fl.FeatureError('hunting_catalogue')
    return {int(key,16):row for key,row in raw.items()}


def inspect(save):
    if sum(e[0]==fl.STATS for e in save.ents)!=1:raise fl.FeatureError('stats_layout')
    text=save.text(fl.STATS);stats=fl.Stats(text);duplicates=category_views.duplicate_stat_keys(stats)
    root=fl.payload(text,fl.STATS)
    from editor import SaveEditor
    species={base:{key[1] for key in stats.where if key[0]==fl.h(base) and key[2]==OWNER and key[1] not in (ANIMAL,BRET)} for base in (SOLD,CASH)}
    if species[SOLD]!=species[CASH] or not set(catalogue())<=species[SOLD]:raise fl.FeatureError('hunting_layout')
    values={};paths={}
    for key in [*TOTALS,*((base,q) for base in (SOLD,CASH) for q in sorted(species[base]))]:
        base,qual=key;identity=(fl.h(base),qual,OWNER);record=stats.row(*identity)
        if identity in duplicates or not record or record['type']!=KINDS[base] or type(record['value']) is not int or not 0<=record['value']<=fl.savedit.TYPE_RANGE[KINDS[base]][1]:
            raise fl.FeatureError('hunting_layout')
        values[key]=record['value'];paths[key]=SaveEditor._stat_value_path(root,record['group'],record['row'])
    signature=hashlib.sha256(json.dumps([(b,q,paths[b,q],v) for (b,q),v in values.items()],separators=(',',':')).encode()).hexdigest()
    return stats,values,paths,signature,species[SOLD]


def default_offer(row):
    goods=[(key,name,price) for key,(name,price) in row['prices'].items() if name.endswith(' (Good)')]
    ordinary=[offer for offer in goods if offer[1]==row['name']+' (Good)']
    return min(ordinary or goods,key=lambda x:(x[2],x[1],x[0]))[0] if goods else None


def snapshot(save):
    try:
        _,values,paths,signature,species=inspect(save);cat=catalogue()
        rows=[]
        for ident,row in sorted(cat.items(),key=lambda x:x[1]['name'].casefold()):
            offers=[dict(id=k,name=n,price=price) for k,(n,price) in sorted(row['prices'].items(),key=lambda x:(x[1][1],x[1][0],x[0]))]
            rows.append(dict(id=f'{ident:08x}',name=row['name'],legendary=row['legendary'],sold=values[SOLD,ident],cash=str(values[CASH,ident]),offers=offers,default=default_offer(row)))
        def name(ident):return cat.get(ident,{}).get('name') or ('No species recorded' if ident==0 else 'Other saved species')
        totals=dict(sold=values[SOLD,ANIMAL],cash=str(values[CASH,ANIMAL]),bretSold=values[SOLD,BRET],bretCash=str(values[CASH,BRET]),
                    unique=values[UNIQUE,ANIMAL],legendary=values[LEGENDARY,ANIMAL],mostSold=name(values[MOST_SOLD,ANIMAL]),mostCash=name(values[MOST_CASH,ANIMAL]),
                    speciesSold=sum(values[SOLD,i] for i in species),speciesCash=str(sum(values[CASH,i] for i in species)))
        return dict(rows=rows,totals=totals,expected=signature,sourcePaths=list(paths.values()))
    except READ_ERRORS:
        return dict(problem='Saved hunting history and linked counters could not be verified.',rows=[])


def check_batch(save,changes,error):
    if not any(c.get('mode')==MODE for c in changes):return
    try:_,_,paths,_,_=inspect(save)
    except READ_ERRORS as exc:raise error('not_editable','Saved hunting history could not be verified.') from exc
    def parts(path):return tuple((t.lstrip('0') or '0') if t.isascii() and t.isdecimal() else t for t in path.split('/'))
    protected=[parts(path) for path in paths.values()]
    for c in changes:
        if c.get('mode')==MODE or str(c.get('section','')).lower().removeprefix('0x')!=SECTION:continue
        target=parts(c['path'])
        if any(target==p[:len(target)] or p==target[:len(p)] for p in protected):
            raise error('bad_request','Apply manual hunting history edits separately from sale history.')


def leader(values,base,species):
    maximum=max((values[base,q] for q in species),default=0)
    if not maximum:return None
    high=[q for q in species if values[base,q]==maximum]
    return high[0] if len(high)==1 else None


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();save=fl.Save(raw);stats,before,_,signature,species=inspect(save)
        _,_,_,old_signature,_=inspect(fl.Save(original));cat=catalogue();selected={}
        if signature!=old_signature:raise error('stale_field','Another edit changed the hunting history. Apply these separately.')
        for c in changes:
            ident=int(c['path'].removeprefix(PREFIX),16);value=c['value']
            if c['path']!=PREFIX+f'{ident:08x}' or c['section']!=SECTION or ident not in cat or ident in selected or c['expected']!=signature:
                raise error('stale_field','Review the saved hunting history again.')
            if type(value) is not dict or set(value)!= {'commodity','quantity'} or type(value['quantity']) is not int or not 1<=value['quantity']<=fl.M32 or value['commodity'] not in cat[ident]['prices']:
                raise error('bad_value','Choose a verified commodity and positive whole sale quantity.')
            name,price=cat[ident]['prices'][value['commodity']];selected[ident]=(value['quantity'],name,price)
        after=dict(before);count=income=unique=legendary=0
        for ident,(quantity,_,price) in selected.items():
            after[SOLD,ident]+=quantity;after[CASH,ident]+=quantity*price
            count+=quantity;income+=quantity*price
            if before[SOLD,ident]==0:
                unique+=1;legendary+=int(cat[ident]['legendary'])
        for qual in (ANIMAL,BRET):after[SOLD,qual]+=count;after[CASH,qual]+=income
        after[UNIQUE,ANIMAL]+=unique;after[LEGENDARY,ANIMAL]+=legendary
        effects=[f'Hunting sale history · {count} sales · ${income:,} recorded proceeds · {unique} first-sale species · {legendary} first-sale legendary species.']
        for base,ref,label in ((SOLD,MOST_SOLD,'Most sold'),(CASH,MOST_CASH,'Most profitable')):
            prior=leader(before,base,species);new=leader(after,base,species)
            if new is not None and new!=prior and new in selected:
                after[ref,ANIMAL]=new;effects.append(f'{label} species · {cat[new]["name"]}.')
        for ident,(quantity,name,price) in selected.items():effects.append(f'{name} · {quantity} × ${price:,} = ${quantity*price:,}.')
        for (base,qual),value in after.items():
            if not 0<=value<=fl.savedit.TYPE_RANGE[KINDS[base]][1]:raise error('bad_value','Sale history would exceed a saved counter’s storage limit.')
            if value!=before[base,qual] and not stats.set(base,qual,value,'Hunting sale history'):
                raise fl.FeatureError('verify_failed')
        text,_=stats.apply();save.set_text(fl.STATS,text);built=save.build();checked=fl.Save(built)
        _,final,_,_,_=inspect(checked)
        if final!=after or checked.text(fl.STATS)!=text or any(a!=b for entry,a,b in zip(fl.Save(raw).ents,fl.Save(raw).secs,checked.secs,strict=True) if entry[0]!=fl.STATS):
            raise fl.FeatureError('verify_failed')
        stage._commit(built,SECTION,PREFIX,'Hunting sale history',None,count)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','Saved hunting history could not be verified. Nothing applied.') from exc
