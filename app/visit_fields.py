"""Verified shopstovisit locations, sharing the existing shop and robbery stat identities."""
from functools import lru_cache
import json
from pathlib import Path
import re

import category_views
import featurelib as fl
import robbery_fields
import shop_records

READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)
STATS=f"{fl.STATS:08x}"


@lru_cache(maxsize=1)
def catalogue():
    raw=json.loads(Path(__file__).with_name('visit-locations.json').read_text(encoding='utf8'))
    categories={**shop_records.CATEGORY_BY_TYPE,'pawn':'Pawn shops','fastfooddrivethru':'Food & drink'}
    if len(raw)!=651 or any(not re.fullmatch(r'[0-9a-f]{8}',key) or kind not in categories for key,kind in raw.items()):
        raise fl.FeatureError('visit_catalogue')
    return {int(key,16):categories[kind] for key,kind in raw.items()}


def snapshot(editor):
    try:
        if sum(e[0]==fl.STATS for e in editor._save.ents)!=1:raise fl.FeatureError('stats_layout')
        fields=category_views.StatFields(editor);duplicates=category_views.duplicate_stat_keys(fields.stats)
        shop_catalog=shop_records.catalog();robberies={h:(tab,name) for h,tab,name,*_ in robbery_fields.r.LOCATIONS}
        robberies.update({h:(tab,name) for tab,(h,name) in robbery_fields.r.MONTAGE.items()})
        targets={};rows=[]
        for ident,category in catalogue().items():
            value=shop_records._control(fields,duplicates,ident,'numvisits')
            if ident in shop_catalog:
                name=shop_catalog[ident]['label'];field=value;route='Shops & venues'
            else:
                tab,name=robberies[ident];route=robbery_fields.PAGES[tab][0]
                name=' · '.join(filter(None,[name,robbery_fields.DETAILS.get(ident)]))
                path=f'/robbery/{tab}/{ident:08x}/visits'
                if tab not in targets:targets[tab]=robbery_fields.fields(editor._save,tab)[3]
                target=targets[tab].get(path)
                field=None
                if value and target and target[0]==('numvisits',ident) and target[1]==value['value']:
                    field=dict(label='Visits',type='integer',mode='robbery',section='940e954d',path=path,
                               sourcePath=value['path'],value=value['value'],expected=value['value'],gameType='u32')
            if field:field=dict(field,recordName=name)
            rows.append(dict(id=f'{ident:08x}',name=name,category=category,route=route,value=field['value'] if field else None,control=field))
        rows.sort(key=lambda r:(r['category'],r['name'].casefold(),r['id']))
        return dict(rows=rows)
    except READ_ERRORS:
        return dict(rows=[],problem='Saved visit locations could not be verified.')


def plan(editor,changes,error):
    # Most batches do not touch shops; avoid reading the catalogue unless a candidate edit is present.
    if not any(c.get('mode')=='shop_stat' or c.get('mode')=='robbery' and c['path'].endswith('/visits') for c in changes):
        return []
    data=snapshot(editor);fields={};source={}
    for r in data['rows']:
        f=r['control']
        if not f:continue
        source[(f['mode'],f['path'])]=f.get('sourcePath',f['path'])
        fields[(f['mode'],f['path'])]=(int(r['id'],16),f)
        ident=int(r['id'],16)
        # A few ordinary shop records also appear in Robberies' extra branches.
        if f['mode']=='shop_stat' and ident in robbery_fields.EXTRA_BRANCH_KEYS:
            path=f'/robbery/{robbery_fields.DETAIL_HOME}/{ident:08x}/visits'
            alias=dict(f,path=path,sourcePath=f['path'],mode='robbery',section='940e954d',expected=f['value'])
            source[('robbery',path)]=f['path'];fields[('robbery',path)]=(ident,alias)
    selected=[];canonical=set()
    for c in changes:
        key=(c['mode'],c['path']);match=fields.get(key)
        if not match:continue
        ident,f=match;raw_path=source[key]
        if c.get('section')!=f['section'] or c['expected']!=f['expected'] or type(c['value']) not in (int,str):
            raise error('stale_field','Review the saved visit counter again.')
        value=editor._coerce(c['value'],f['value'])
        if not 0<=value<=fl.M32:
            raise error('out_of_range','Enter a visit count between 0 and 4,294,967,295.')
        if c.get('robberyBulk') is True and value<f['value']:
            raise error('bad_value','Enter a visit count within the saved unsigned range.')
        if raw_path in canonical:raise error('bad_request','Choose one edit for each saved visit counter.')
        canonical.add(raw_path);selected.append((key,ident,f,value))
    selected_keys={key for key,_,_,_ in selected}
    for c in changes:
        if (c['mode'],c['path']) in selected_keys:continue
        raw_path='/'.join(str(int(x)) if re.fullmatch(r'[0-9]{1,14}',x) else x for x in c['path'].split('/'))
        if c.get('section','').lower().removeprefix('0x')==STATS and raw_path in canonical:
            raise error('bad_request','Choose either the visit planner or the raw visit counter for each location.')
    return selected


def stage(editor,selected,error):
    if not selected:return []
    try:
        raw=editor.working_path.read_bytes();save=fl.Save(raw);stats=fl.Stats(save.text(fl.STATS));duplicates=category_views.duplicate_stat_keys(stats)
        writes={};before={};after={}
        for _,ident,f,value in selected:
            key=(fl.h('numvisits'),ident,fl.h(fl.STORY))
            record=stats.row(*key)
            if key in duplicates or not record or record['type']!='u32' or record['value']!=f['value']:
                raise error('stale_field','Another edit changed a selected visit counter.')
            if value==f['value']:continue
            if not stats.set('numvisits',ident,value,'Visit · '+f['recordName']):raise fl.FeatureError('verify_failed')
            writes[ident]=value;before[ident]=f['value'];after[ident]=value
        if not writes:return []
        updated,_=stats.apply();save.set_text(fl.STATS,updated);built=save.build();verified=fl.Save(built)
        if verified.text(fl.STATS)!=updated or any(a!=b for entry,a,b in zip(fl.Save(raw).ents,fl.Save(raw).secs,verified.secs,strict=True) if entry[0]!=fl.STATS):
            raise fl.FeatureError('verify_failed')
        new_stats=fl.Stats(updated)
        for group,old_group in stats.groups.items():
            new_group=new_stats.groups[group]
            wanted=list(old_group['value'])
            for i,(base,qual,owner) in enumerate(zip(old_group['base'],old_group['qual'],old_group['owner'],strict=True)):
                if stats.tables['base'][base]==fl.h('numvisits') and stats.tables['owner'][owner]==fl.h(fl.STORY):
                    wanted[i]=writes.get(stats.tables['qual'][qual],wanted[i])
            if new_group!=dict(old_group,value=wanted):raise fl.FeatureError('verify_failed')
        if any(new_stats.value('numvisits',ident)!=value for ident,value in writes.items()):raise fl.FeatureError('verify_failed')
        # Preserve the exact source path and values for Compare's single-edit replay check.
        if len(selected)==1 and selected[0][0][0]=='robbery':
            (_,path),ident,_,_=selected[0]
            editor._commit(built,'940e954d',path,'Visits',before[ident],after[ident])
        else:
            editor._commit(built,STATS,'/visit_locations','Saved shop visits',len(before),len(after))
        newly=sum(before[ident]==0 and value>0 for ident,value in after.items())
        return [f'Shop visits · {len(writes)} exact counters edited · {newly} previously unvisited locations credited.']
    except READ_ERRORS as exc:
        raise error('not_editable','Saved visit counters could not be verified. Nothing applied.') from exc
