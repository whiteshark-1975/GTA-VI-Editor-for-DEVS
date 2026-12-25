"""Missing-only physical tool grants with the observed list 1 root tool layout."""
from collections import defaultdict

import equipment_inventory as equipment
import featurelib as fl
import guns
import items
import heistprep

MODE='equipment_tool_grant'
SECTION=fl.hexid(guns.SEC)
PREFIX='/equipment_tool_grant/'
SPECIAL='Special freshwater lure'
PHYSICAL={'Pry Bar':'prybar','Slim Jim':'slimjim','Snap Gun':'snapgun','Cut-Off Tool':'cutofftool','Key Cloner':'keycloner','Dye Pack Jammer':'dyepackjammer'}
READ_ERRORS=equipment.READ_ERRORS


def keys():
    import progression_catalog
    names=progression_catalog.catalog()['unlockNames']
    result=equipment.EXTRA_TOOLS.copy()
    result.update({label:fl.h(next(iter(equipment.ITEMS[key][1]))) for label,key in PHYSICAL.items()})
    result.update({label:fl.h(internal) for label,internal in equipment.CATALOG_TOOLS.items()
                   if names.get(fl.hexid(fl.h(internal)))==internal})
    return result


def _controls(view,who,known):
    root=f"{view['root'] & 0xffffffffffffffff:016x}"
    return {name:dict(section=SECTION,mode=MODE,path=PREFIX+who+'/'+fl.hexid(ident),
                      label='Add '+name,recordName=name,owner=who,type='boolean',value=False,expected=[0,root],catalogueOnly=name==SPECIAL,objectiveTool=name in PHYSICAL)
            for name,ident in known.items() if not any(r['item']==ident for r in view['rows'])}


def physical_counts(save):
    counts=equipment.inventory_counts(save)
    return {who:{label:counts[key][who] for label,key in PHYSICAL.items()} for who in guns.NTH}


def snapshot(save):
    known=keys();result={who:{} for who in guns.NTH}
    for who,_,view in equipment._inventories(save):result[who]=_controls(view,who,known)
    return result


class ToolRows:
    def __init__(self,view,ids):
        self.rows=[dict(list=1,item=ident,slot=equipment.TOOL_SLOT,parent=('old',view['root']),qty=1,eq=False,extra={}) for ident in ids]


def add(raw,who,ids):
    """Append exact verified root tools with existing GUID allocation and column verification."""
    save=fl.Save(raw)
    if sum(e[0]==guns.SEC for e in save.ents)!=1:raise fl.FeatureError('items_layout')
    text=save.text(guns.SEC);top,invs=guns._inventories(text);nth=guns.NTH[who];view=guns._view(invs[nth],who)
    if not ids or len(ids)!=len(set(ids)) or not set(ids)<=set(keys().values()) or any(r['item'] in ids for r in view['rows']):
        raise fl.FeatureError('not_offered')
    if items.item_over(len(view['items']),len(ids),who):raise items.item_limit(who,len(view['items']),len(ids))
    high,used,low=items._console(invs)
    def next_guid():
        nonlocal low
        while True:
            low+=1
            if low>fl.M32:raise fl.FeatureError('guid_overflow')
            guid=(high<<32)|low
            if guid not in used:used.add(guid);return items._signed(guid)
    values,parents,entries,_=items._layout(ToolRows(view,ids),invs[nth],next_guid)
    updated=items._edit(text,nth,invs[nth],values,parents,entries,[])
    after_top,after_invs=guns._inventories(updated)
    if len(invs)!=len(after_invs) or {k:v for k,v in top.items() if k!=guns.K_INVS}!={k:v for k,v in after_top.items() if k!=guns.K_INVS}:
        raise fl.FeatureError('verify_failed')
    for index,(old,new) in enumerate(zip(invs,after_invs,strict=True)):
        if index==nth:items._verify(old,new,who,values,parents,entries,[],None)
        elif old!=new:raise fl.FeatureError('verify_failed')
    save.set_text(guns.SEC,updated);built=save.build()
    heistprep._others_unchanged(raw,built,guns.SEC,updated)
    return built


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();old=snapshot(fl.Save(original));current=snapshot(fl.Save(raw))
        offered={c['path']:c for owner in old.values() for c in owner.values()}
        ready={c['path']:c for owner in current.values() for c in owner.values()}
        chosen=defaultdict(list);names=[];seen=set()
        for c in changes:
            path=c['path'];control=offered.get(path)
            if not control or c['section']!=SECTION or c['expected']!=control['expected'] or type(c['expected'][0]) is not int or control!=ready.get(path):
                raise error('stale_field','Review the missing physical tool again. Another edit may have changed it.')
            if c['value'] is not True or path in seen:raise error('bad_value','Choose each missing physical tool once.')
            seen.add(path);who=control['owner'];ident=int(path.rsplit('/',1)[1],16)
            chosen[who].append(ident);names.append(who.title()+' · '+control['recordName']+' · Add unequipped tool'+(' · Catalogue-based, in-game unverified' if control['catalogueOnly'] else ''))
        built=raw
        for who,ids in chosen.items():built=add(built,who,ids)
        if not chosen:return []
        stage._commit(built,SECTION,PREFIX,'Physical tools and lures',None,names)
        return names
    except READ_ERRORS as exc:
        raise error('not_editable','The missing physical tool rows could not be verified. No changes applied.') from exc
