"""Verified, additive base-weapon grants. Discovery is a separate edit."""
import hashlib
import re
from collections import Counter

import featurelib as fl
import guns
import items

MODE = "base_weapon_grant"
SECTION = f"{guns.SEC:08x}"
BATCH = "/base_weapon_grant/batch"
PATH = re.compile(r"/base_weapon_grant/(jason|lucia)/([0-9a-f]{8})")
READ_ERRORS = (fl.FeatureError, fl.money.SaveError, KeyError, TypeError, ValueError, IndexError)
EXPERIMENTAL_GRANTS = {
    0xcecd88ab: "weaponspec_special_flaregun_default",
    0xed6e6008: "weaponspec_melee_machete_default",
}


OPTIONAL_MELEE = {
    0x1d1eabbb: ("Golf Club · Putter", "Golf clubs"),
    0x2b14d923: ("Golf Club · Iron", "Golf clubs"),
    0x1f1a340c: ("Fillet Knife", "Knives"),
    0x8a545ec9: ("Vegetable Knife", "Knives"),
    0x98e79c22: ("Chef's Knife", "Knives"),
    0x3bb4edf6: ("Claw Hammer", "Tools"),
    0x535741a4: ("Wrench", "Tools"),
}


def optional_state(state, key):
    """Accept only existing list-3 leaves under the weapon container."""
    rows=[r for r in state.view['rows'] if r['item']==key]
    if any(r['list']!=3 or r['parent_guid']!=state.view['container'] or r['slot'] not in (guns.OWNED_SLOT,guns.UNOWNED_SLOT)
           or state.kids.get(r['guid']) for r in rows):
        return None
    return len(rows)


def optional_snapshot(save):
    states={};revision=None
    try:
        if sum(e[0]==guns.SEC for e in save.ents)!=1:raise fl.FeatureError('inventory_damaged')
        text,invs=inventory(save);revision=hashlib.sha256(text).hexdigest()
        for who,n in guns.NTH.items():
            try:states[who]=items._State(invs[n],who)
            except READ_ERRORS:continue
    except READ_ERRORS:pass
    result=[]
    for key,(label,group) in OPTIONAL_MELEE.items():
        row=dict(label=label,group=group,owners={})
        for who in guns.NTH:
            state=states.get(who);count=optional_state(state,key) if state else None
            field=offer(who,key,revision,state,count)
            owned=sum(r['item']==key and r['slot']==guns.OWNED_SLOT for r in state.view['rows']) if count is not None else None
            unowned=count-owned if count is not None else None
            row['owners'][who]=dict(count=owned,unowned=unowned,control=field if 'path' in field else None,reason=field.get('reason'))
        result.append(row)
    return result


def inventory(save):
    text = save.text(guns.SEC)
    _, inventories = guns._inventories(text)
    return text, inventories


def offer(who, key, revision, state, count):
    if count is None or state is None:
        return {"reason":"Inventory could not be verified"}
    if key in OPTIONAL_MELEE:
        if optional_state(state,key)!=count:
            return {"reason":"Inventory could not be verified"}
        if count and not any(r['item']==key and r['slot']==guns.OWNED_SLOT for r in state.view['rows']):
            return {"reason":"Present unowned · Ownership conversion unavailable"}
    if count:
        return {"reason":"Already owned"}
    spec = EXPERIMENTAL_GRANTS.get(key)
    if spec is not None:
        if spec not in guns.EXPERIMENTAL[who] or guns.J(spec) != key:
            return {"reason":"No verified inventory recipe"}
    else:
        recipe = items.GUNS.get(key)
        if recipe is None or items.ITEMS.get(key,{}).get("k") != "weapon":
            return {"reason":"No verified inventory recipe"}
        if recipe.get("u") and recipe.get("ammo") and items._h(recipe["ammo"][0]) in state.ammo:
            return {"reason":"Ammo already stored without a weapon row"}
    return dict(mode=MODE,section=SECTION,path=f"/base_weapon_grant/{who}/{key:08x}",expected=revision,
                label=who.title(),value=False,type="boolean")


def update(editor, section, path, value, expected, error, covered=()):
    if path != BATCH:
        value, expected = {path:value}, {path:expected}
    if section != SECTION or not isinstance(value,dict) or not value or not isinstance(expected,dict) or expected.keys()!=value.keys():
        raise error("bad_value","Choose a character and verified base weapon.")
    raw = editor.working_path.read_bytes()
    save = fl.Save(raw)
    if sum(entry[0]==guns.SEC for entry in save.ents)!=1:
        raise error("not_editable","The weapon inventory is ambiguous.")
    text, inventories = inventory(save)
    revision = hashlib.sha256(text).hexdigest()
    states, counts, targets, experimental, labels = {}, {}, [], {}, []
    for key, wanted in value.items():
        match = PATH.fullmatch(key)
        if not match or wanted is not True:
            raise error("bad_value","Base weapon grants only add verified inventory items.")
        if expected[key]!=revision:
            raise error("stale_field","The weapon inventory changed. Reload the list.")
        who, ident = match.groups()
        item = int(ident,16)
        if who not in states:
            states[who] = items._State(inventories[guns.NTH[who]],who)
            counts[who] = Counter(row["item"] for row in states[who].view["rows"] if row["list"]==3)
        proposed = offer(who,item,revision,states[who],counts[who][item])
        if "reason" in proposed:
            raise error("not_editable",proposed["reason"])
        if key in covered:
            continue
        if item in EXPERIMENTAL_GRANTS:
            experimental.setdefault(who, []).append(ident)
        else:
            targets.append(dict(owner=who,item=ident))
        counts[who][item] += 1
        labels.append(who.title()+" · "+(OPTIONAL_MELEE[item][0] if item in OPTIONAL_MELEE else items._gun_name(item)))
    if not labels:
        return {"changed":False}
    # Keep only inventory between engine calls, since each also updates discovery and unlocks.
    changed = raw
    if experimental:
        result, _ = guns.apply(raw, {"experimental":experimental})
        save.set_text(guns.SEC,fl.Save(result).text(guns.SEC))
        changed = save.build()
    if targets:
        changed, _ = items.apply(changed,{"add":targets})
    new_text, new_inv = inventory(fl.Save(changed))
    for who, desired in counts.items():
        rows = guns._view(new_inv[guns.NTH[who]],who)["rows"]
        optional={int(target["item"],16) for target in targets if target["owner"]==who}&OPTIONAL_MELEE.keys()
        if optional:
            state=items._State(new_inv[guns.NTH[who]],who)
            if any(optional_state(state,ident)!=1 or not any(r["item"]==ident and r["slot"]==guns.OWNED_SLOT for r in rows) for ident in optional):
                raise error("write_failed","The optional melee weapon did not verify.")
        if Counter(row["item"] for row in rows if row["list"]==3) != desired:
            raise error("write_failed","The requested weapons did not all appear in inventory.")
    save.set_text(guns.SEC,new_text)
    built = save.build()
    if built==raw or fl.Save(built).secs != save.secs:
        raise error("write_failed","The base weapon inventory edit did not verify.")
    editor._commit(built,section,path,f"Base weapon grants · {len(labels)}",[],labels)
    return {"changed":True,"history":editor._history[-1]}


def verify_requested(raw, paths, error):
    _, inventories = inventory(fl.Save(raw))
    for who in guns.NTH:
        needed = {int(match[2],16) for path in paths if (match:=PATH.fullmatch(path)) and match[1]==who}
        if needed:
            rows = guns._view(inventories[guns.NTH[who]],who)["rows"]
            if not needed <= {row["item"] for row in rows if row["list"]==3}:
                raise error("write_failed","A requested base weapon did not survive the combined inventory change.")
            optional=needed&OPTIONAL_MELEE.keys()
            if optional:
                state=items._State(inventories[guns.NTH[who]],who)
                if any(optional_state(state,ident)!=1 or not any(r["item"]==ident and r["slot"]==guns.OWNED_SLOT for r in rows) for ident in optional):
                    raise error("write_failed","A requested optional melee weapon did not survive the combined inventory change.")
