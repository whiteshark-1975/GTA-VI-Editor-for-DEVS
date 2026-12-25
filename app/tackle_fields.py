"""Missing-only physical tool grants with the observed list 1 root tool layout."""
from collections import defaultdict

import equipment_inventory as equipment
import featurelib as fl
import guns
import items
import root_inventory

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
    result.update(equipment.optional_keys())
    return result


def _controls(view,who,known):
    root=f"{view['root'] & 0xffffffffffffffff:016x}"
    return {name:dict(section=SECTION,mode=MODE,path=PREFIX+who+'/'+fl.hexid(ident),
                      label='Add '+name,recordName=name,owner=who,type='boolean',value=False,expected=[0,root],catalogueOnly=name==SPECIAL or name in equipment.OPTIONAL_TOOLS,optionalTool=name in equipment.OPTIONAL_TOOLS,objectiveTool=name in PHYSICAL)
            for name,ident in known.items() if not any(r['item']==ident for r in view['rows'])}


def physical_counts(save):
    counts=equipment.inventory_counts(save)
    return {who:{label:counts[key][who] for label,key in PHYSICAL.items()} for who in guns.NTH}


def snapshot(save):
    known=keys();result={who:{} for who in guns.NTH}
    for who,_,view in equipment._inventories(save):result[who]=_controls(view,who,known)
    return result


def add(raw,who,ids):
    return root_inventory.append(raw,who,ids,equipment.TOOL_SLOT,keys().values())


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
            chosen[who].append(ident);names.append(who.title()+' · '+control['recordName']+' · Add unequipped tool'+(' · Additional save example, in-game unverified' if control['catalogueOnly'] else ''))
        built=raw
        for who,ids in chosen.items():built=add(built,who,ids)
        if not chosen:return []
        stage._commit(built,SECTION,PREFIX,'Physical tools and lures',None,names)
        return names
    except READ_ERRORS as exc:
        raise error('not_editable','The missing physical tool rows could not be verified. No changes applied.') from exc
