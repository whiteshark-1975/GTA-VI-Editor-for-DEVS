"""Exact partial kit groups. Match owner, layers and states before drafting."""
import json
from functools import lru_cache
from pathlib import Path

import equip
import featurelib as fl
import garment_catalogue_states
import items
import outfiteditor


@lru_cache(maxsize=1)
def catalog():
    rows = json.loads(Path(__file__).with_name("additional-wardrobe-ensembles.json").read_text(encoding="utf8"))
    for row in rows:
        who=row["owner"]
        if who not in ("jason","lucia"):
            raise ValueError("Invalid combination owner")
        layers=[]
        for kit in row["kits"]:
            g,st=int(kit["id"],16),int(kit["state"],16)
            item=items.ITEMS[g];resolved=equip.resolve(g)
            if items.WHO_CODE[who] not in item["c"] or not resolved["known"] or who not in resolved["who"] or resolved["slot"] != item["s"]:
                raise ValueError("Invalid combination layer")
            if st != equip.BASE and st not in garment_catalogue_states.STATES.get(g,{}):
                raise ValueError("Unknown combination state")
            layers.append(item["s"])
        if len(set(layers)) != len(layers):
            raise ValueError("Duplicate combination layer")
    return rows


def merge(kits, group, rowmap):
    source=[[k["id"],k["state"]] for k in group["kits"]]
    layers={equip._kit_slot(int(k[0],16),rowmap) for k in source}
    if None in layers or len(layers)!=len(source):
        return None
    retained=[];position=None
    for pair in kits:
        layer=equip._kit_slot(int(pair[0],16),rowmap)
        if layer in layers:
            if position is None:position=len(retained)
        else:retained.append(pair)
    if position is None:position=len(retained)
    return retained[:position]+source+retained[position:]


def snapshot(data,who,slots,evidence,free):
    result=[]
    for row in catalog():
        if who != row["owner"]:continue
        group=dict(row,drafts={})
        for slot in slots:
            if slot["protected"] or slot["empty"] and not free:continue
            draft=merge(slot["kits"],row,evidence.rowmap)
            if not draft or draft==slot["kits"]:continue
            try:
                old=outfiteditor.export(data,who,slot["id"])
                target=dict(kits=draft,label=old["label"] if not slot["empty"] else f"{outfiteditor.GENERIC:08x}",flag=old["flag"] if not slot["empty"] else 0)
                problems=outfiteditor.check(data,{who:{"slots":{slot["id"]:target}}})[who][slot["id"]]
                if set(problems)<= {"unknown_state"}:
                    group["drafts"][slot["id"]]=draft
            except (fl.FeatureError,fl.money.SaveError):
                continue
        result.append(group)
    return result
