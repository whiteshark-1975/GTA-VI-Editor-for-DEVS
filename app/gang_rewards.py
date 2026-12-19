"""Offer only verified rewards for newly taken hideout loot on the staged copy."""
import re
import featurelib as fl
import category_views
import compendium
import gang_fields
import guns
import items
import variant_fields as variants


def pickups(old,new,changes):
    sites=dict.fromkeys(c["path"].split("/")[2] for c in changes if c.get("mode")=="gang" and
           re.fullmatch(r"/gang/[a-f0-9]{8}/(?:hideout|loot)",c.get("path","")))
    if not sites:
        return
    before,after=(fl.Stats(s.text(fl.STATS)) for s in (old,new))
    for site in sites:
        prior=gang_fields.slots(before,int(site,16))
        now=gang_fields.slots(after,int(site,16))
        gang_fields.decorate_loot(site,now,[])
        for slot in now:
            matches=[p for p in prior if p["slot"]==slot["slot"] and p["key"]==slot["key"]]
            if len(matches)==1 and matches[0]["taken"] is False and slot["taken"] is True:
                yield site,slot


def kit(name):
    if name=="Kingfishers Laird 350 Sniper Rifle":
        name="Kingfishers Laird 350 Sniper"
    matches=[v["id"] for v in items.VARIANTS if name in (v.get("t"),v.get("ww"))
             and int(v["id"],16) in variants.CATALOG and "edition" not in v["tg"]]
    return matches[0] if len(matches)==1 else None


# Hideout and loot key together identify the pickup. These keys refer only
# to the named Progress entries, never a garage preset or a base model.
DISCOVERIES={
    ("3953cce8",110651669):"60193dde", ("d07a0139",110651669):"c36803f9",
    ("56e1500e",558855415):"9ddd0a6e", ("8e304ce4",110651669):"5e8ef6cd",
    ("2c2805fa",544931828):"32237d9f", ("70e97b95",110651669):"13bbf564",
    ("43cbea22",4189703348):"82641850", ("06f093e8",110651669):"f631d500",
    ("9571600d",3715237224):"9ba7d70c", ("ae66d898",110651669):"a3c0b63c",
    ("67370147",110651669):"6229af54", ("0199cf00",110651669):"b7f4eb23",
    ("f7cab3c1",110651669):"a2af9359", ("2163727e",110651669):"05cec17e",
    ("4b3cabc3",110651669):"2c01994c", ("28173bc2",110651669):"4c1ed648",
    ("5fe3c3ea",967424744):"8367f319", ("c41c3def",110651669):"6ee4bce0",
    ("4058221e",930107296):"4e34a0d5",
}


def discovery(site,slot):
    key=DISCOVERIES.get((site,int(slot["key"]) & fl.M32))
    label=category_views.STANDOUTS.get(key,{}).get("name")
    if not label or not slot["name"].endswith(" "+label):
        return None
    matches=[p for p in category_views.catalog("ref-unique-vehicles")["items"] if p["hash"]==key]
    if len(matches)==1 and category_views.standout_source(matches[0],label):
        return key


def offers(old,stage,changes,notes):
    result=[]
    records=list(pickups(old,stage._save,changes))
    if not records:
        return result
    raw=stage.working_path.read_bytes()
    gear=None
    cars=None
    for site,slot in records:
        name=slot["name"]
        kind=slot.get("kind")
        if kind not in ("Weapon","Vehicle"):
            continue
        if slot["inferred"] or site==gang_fields.BONUS:
            notes.append(name+" · inventory pairing unverified")
            continue
        if kind=="Weapon":
            key=kit(name)
            if not key:
                notes.append(name+" · weapon kit unverified")
                continue
            if gear is None:
                gear=variants.fields(raw)
                try:
                    active=guns._active_character(raw)
                except fl.FeatureError:
                    active=None
            paths=[f"/variant_owner/{who}/{key}" for who in ("jason","lucia")]
            if any(gear.get(p,{}).get("value") is True for p in paths):
                notes.append(name+" · already owned")
                continue
            path=f"/variant_owner/{active}/{key}"
            if (not active or path not in gear or gear[path]["readOnly"] or
                    any(c.get("mode")=="variant_owner" and isinstance(c.get("value"),dict)
                        and set(c["value"]).intersection(paths) for c in changes)):
                notes.append(name+" · check character inventory separately")
                continue
            result.append(dict(mode="kit_"+key,action="Grant",name=name,variant=path,
                               detail=active.title()+" · add the variant and base weapon if needed"))
        else:
            key=discovery(site,slot)
            if not key:
                notes.append(name+" · discovery pairing unverified")
                continue
            if cars is None:
                cars=compendium._lists(stage._save.text(compendium.SEC)).get(compendium.T_VEHICLES)
            flags=[v for k,v in cars or [] if k==int(key,16)]
            if cars is None or flags:
                known=flags in ([1],[3])
                notes.append(name+(" · already discovered" if known else " · discovery state unverified"))
                continue
            result.append(dict(mode="standout_"+key,action="Discover",name=name,discovery=key,
                               detail="Progress only · Driven, garage, registration and standout counter stay unchanged"))
    return result


def grant(stage,offer,error):
    raw=stage.working_path.read_bytes()
    if "variant" in offer:
        path=offer["variant"]
        record=variants.fields(raw).get(path)
        if not record or record["value"] or record["readOnly"]:
            raise error("protected","Recheck the weapon inventory.")
        stage.update(variants.SECTION,path,True,record["expected"],"variant_owner")
        return


def discover(stage,offers,error):
    """Append only missing compendium keys. Preserve all unrelated sections."""
    if not offers:
        return
    keys=[o["discovery"] for o in offers]
    if len(set(keys))!=len(keys) or not set(keys)<=set(DISCOVERIES.values()):
        raise error("protected","Recheck standout selections.")
    save=fl.Save(stage.working_path.read_bytes())
    original=list(save.secs)
    section_ids=[entry[0] for entry in save.ents]
    if section_ids.count(compendium.SEC)!=1:
        raise error("protected","Ambiguous compendium.")
    text=save.text(compendium.SEC)
    before=compendium._lists(text)
    kind=compendium.T_VEHICLES
    ids=[int(k,16) for k in keys]
    if kind not in before or any(k in ids for k,_ in before[kind]):
        raise error("protected","Recheck standout discovery.")
    save.set_text(compendium.SEC,compendium._append(text,kind,ids,1))
    out=save.build()
    checked=fl.Save(out)
    expected={**before,kind:before[kind]+[(ident,1) for ident in ids]}
    if (section_ids!=[entry[0] for entry in checked.ents] or
            any(a!=b for sec,a,b in zip(section_ids,original,checked.secs,strict=True) if sec!=compendium.SEC)
            or compendium._lists(checked.text(compendium.SEC))!=expected):
        raise error("write_failed","Standout discovery changed unexpected records.")
    stage._commit(out,"standout","/standout/discovery","Discover "+", ".join(o["name"] for o in offers),[],keys)
