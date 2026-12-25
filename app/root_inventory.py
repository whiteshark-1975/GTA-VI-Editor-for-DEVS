"""Append verified unequipped list-1 items using exact inventory helpers."""
import featurelib as fl
import guns
import items
import heistprep

class ItemRows:
    def __init__(self,parent,ids,slot):
        self.rows=[dict(list=1,item=ident,slot=slot,parent=('old',parent),qty=1,eq=False,extra={}) for ident in ids]


def append(raw,who,ids,slot,allowed,*,parent=None,parent_scoped=False):
    """Append exact verified items under the root or a caller-verified existing parent."""
    save=fl.Save(raw)
    if sum(e[0]==guns.SEC for e in save.ents)!=1:raise fl.FeatureError('items_layout')
    text=save.text(guns.SEC);top,invs=guns._inventories(text);nth=guns.NTH[who];view=guns._view(invs[nth],who)
    parent=view['root'] if parent is None else parent
    if parent not in view['by_guid']:raise fl.FeatureError('items_layout')
    if not ids or len(ids)!=len(set(ids)) or not set(ids)<=set(allowed) or any(r['item'] in ids and (not parent_scoped or r['parent_guid']==parent) for r in view['rows']):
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
    values,parents,entries,_=items._layout(ItemRows(parent,ids,slot),invs[nth],next_guid)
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

