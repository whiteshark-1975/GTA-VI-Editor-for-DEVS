"""Per-record progress controls. Inventory and story flow stay independent."""
import json
import re

import challenges as ch
import collectibles2 as coll
import featurelib as fl
import items
import card_inventory
import weaponunlocks


EXPLORATION = {
    "Magazines, Books & Comics": coll.MAGAZINES,
    "Book Swaps": coll.BOOKSWAPS,
    "Cocaine Flamingos": coll.FLAMINGOS,
    "Luxury Watches": coll.WATCHES,
    "Magazine Styles": coll.MAGSTYLES,
}
UNIQUE = set(coll.AHOL) | set(coll.MURALS_1010) | set(coll.KENTON_ALL)
for pool in EXPLORATION.values():
    UNIQUE.update(pool.values())


def record_control(tables, key):
    family = "I" if key in coll.CARDS else "U"
    slots = tables[family]["pos"].get(key, [])
    if len(slots) != 1 or (family == "U" and key not in UNIQUE):
        return None
    entry = coll._entry(tables, family, slots[0])
    stamp, flags = entry[:2]
    choices = {0: "Not found", 5: "Found"}
    if family == "I" or key in coll.KENTON_ALL:
        choices[7] = "Sold"
    if flags not in choices or (flags == 0 and any(entry)):
        return None
    if key in coll.AHOL and flags and not 0 < stamp <= 253402300799:
        return None
    # Retain repeated pickups. A status switch cannot express their history.
    if family == "I" and entry[2:] != {0: (0, 0), 5: (1, 0), 7: (1, 1)}[flags]:
        return None
    return dict(section="e4fcc5fa", path=f"/collection/{key:08x}", label="Record status",
                type="integer", mode="collection", value=flags, options=choices,linkedLoot=key in coll.FLAMINGOS.values() or coll.CARD_TEAM.get(key)=="flamingos",
                expected=[str(stamp), *entry[1:]])


def change_record(data, key, value, expected, error):
    save = fl.Save(data)
    text = save.text(coll.SEC)
    tables = coll._tables(text)
    field = record_control(tables, key)
    if not field or expected != field["expected"]:
        raise error("stale_field", "Reload the collection record")
    if type(value) not in (str, int) or str(value) not in map(str, field["options"]):
        raise error("bad_value", "Unsupported collectible state")
    new = int(value)
    current = field["value"]
    if current == new:
        return data, current, new
    family = "I" if key in coll.CARDS else "U"
    index, = tables[family]["pos"][key]
    stamp = int(expected[0]) or coll._save_time(save)
    if key in coll.AHOL and new and not 0 < stamp <= 253402300799:
        raise error("not_editable", "The save time is unavailable for this pickup.")
    target = (stamp if new else 0, new)
    if family == "I":
        target += (int(bool(new)), int(new == 7))
    edits = {(family, col): {index: str(v).encode()} for col, v in zip(coll.COLS[family][1:], target, strict=True)}
    save.set_text(coll.SEC, coll._write(text, tables, edits))
    built = save.build()
    checked = coll._tables(fl.Save(built).text(coll.SEC))
    if checked[family]["pos"].get(key) != [index] or coll._entry(checked, family, index) != target:
        raise error("write_failed", "Collection verification failed")
    return built, current, new


CARD_TICKS = {"found": "Found", "sold": "Sold", "jason": "Inbox J", "lucia": "Inbox L"}


def card_controls(tables, pockets, key, flags, holders=None):
    rows = pockets.get(coll.CARD_ITEM[key], [])
    owners = sorted(who for who, ok in rows if ok)
    record = record_control(tables, key)
    safe = record and flags in (0,5,7) and len(owners) == len(rows) and len(owners) <= 1
    unknown=False
    count=0
    if holders is not None and (rows or coll.CARD_ITEM[key] in holders):
        holder=holders.get(coll.CARD_ITEM[key])
        unknown=holder is None
        owners=[] if unknown else [holder[0]]
        if owners==["both"]:
            owners=["jason","lucia"]
        count=0 if unknown else holder[1]
        safe=safe and count==1
    ticks = dict(found=flags in (5, 7), sold=flags == 7, jason="jason" in owners, lucia="lucia" in owners)
    fields = []
    for role, label in CARD_TICKS.items():
        field = dict(label=label, type="boolean", value=ticks[role], role=role)
        if role in ("found","sold") and (flags not in (0,5,7) or len(tables["I"]["pos"].get(key,()))!=1):
            field.update(type="string",value="Unknown",readOnly=True)
            if role=="found":
                # Preserve the raw integer text even if it exceeds JS safe precision.
                field["rawFlags"]=[str(coll._entry(tables,"I",i)[1])
                                   for i in tables["I"]["pos"].get(key,())]
        elif role in ("jason","lucia") and unknown:
            field.update(type="string",value="Unverified",readOnly=True)
        elif role in owners and count>1:
            hint="× 1 each · Both owners" if len(owners)==2 else f"× {count} · Stack, read only"
            field.update(readOnly=True,stack=True,hint=hint)
        elif safe:
            field.update(mode="card",linkedLoot=coll.CARD_TEAM.get(key)=="flamingos", section="e4fcc5fa", path=f"/card/{key:08x}",
                         expected=[*record["expected"], *owners])
        else:
            field.update(readOnly=True, hint="Unsupported card history or inventory layout")
        fields.append(field)
    return fields


def change_card(data, key, target, expected, error):
    if key not in coll.CARDS or type(target) is not dict or target.keys() != CARD_TICKS.keys() or any(
            type(v) is not bool for v in target.values()):
        raise error("bad_value", "Invalid card selection")
    item = coll.CARD_ITEM[key]
    def read(blob):
        tables = coll._tables(fl.Save(blob).text(coll.SEC))
        record = record_control(tables, key)
        if not record:
            raise error("not_editable", "Unsupported card history")
        try:
            pockets,owners=card_inventory.read(blob)
        except card_inventory.READ_ERRORS as exc:
            raise error("not_editable","Card inventory unavailable") from exc
        fields = card_controls(tables,pockets,key,record["value"],owners)
        if fields[0].get("readOnly"):
            raise error("not_editable", "Multiple or unsupported card items")
        return {v["role"]: v["value"] for v in fields}, fields[0]["expected"]
    old, snapshot = read(data)
    if snapshot != expected:
        raise error("stale_field", "Reload the card and check its owner")
    if target == old:
        return data, old, target
    holders = [who for who in ("jason", "lucia") if target[who]]
    if len(holders) > 1 or (holders and target["sold"]) or (not target["found"] and (holders or target["sold"])):
        raise error("bad_value", "Choose one owner for a found, unsold card")
    flags = 7 if target["sold"] else 5 if target["found"] else 0
    built, _, _ = change_record(data, key, flags, snapshot[:4], error)
    if holders != snapshot[4:]:
        if snapshot[4:]:
            built, removed = items.drop_pocket_rows(built, [item])
            if removed != {snapshot[4]: [item]}:
                raise error("write_failed", "Card removal verification failed")
        if holders:
            built, added = items.add_pocket_rows(built, holders[0], [item])
            if added != 1:
                raise error("write_failed", "Card delivery verification failed")
    if read(built)[0] != target:
        raise error("write_failed", "Card verification failed")
    return built, old, target


def toggle(label, mode, item, value):
    return dict(label=label, mode=mode, path=f"/{mode}/{item['id']}", section="3000010d",
                type="boolean", value=value)


# A saved unlocked value must survive without conversion to the repair target.
REWARD_LOCKED = 13
REWARD_TARGET = {"coal_roll":14, "red_headlights":15}
REWARD_UNLOCKED = {"coal_roll":(14,), "red_headlights":(14,15)}


def reward_choices(mode, state):
    enabled=state if state in REWARD_UNLOCKED[mode] else REWARD_TARGET[mode]
    return {REWARD_LOCKED:"Locked", enabled:"Unlocked"}


RACE_REWARDS = {
    "coal_roll": (fl.joaat("vehiclemod_cmn_exhaust_vfx_coal_roll"), "7f587594",
                  "Coal Roll", "Mud Club", 6, reward_choices("coal_roll",None)),
    "red_headlights": (fl.joaat("vehiclemod_cmn_lightmod_c_headlights_ind_h_l_red"), "6df5d2cf",
                       "Red Headlights", "Outside Mud Club", 7, reward_choices("red_headlights",None)),
}


VINYLS = {
    0x3c01fc05: ("7f587594", 13, "Off-road Tread", "Possible Dirt Track colour"),
    0x1d860200: ("6df5d2cf", 13, "Fracture Camo", "Common livery"),
    0x01588dbd: ("7f587594", 9, "Carbon RS", "Construction puzzle"),
    0x645305ce: ("6df5d2cf", 9, "Youga XL", "Death Metal"),
    0xadbd45ed: ("6df5d2cf", 9, "Manchez", "Bridge jump"),
    0xf043d880: ("7f587594", 9, "Deviant", "Capri"),
}


def vinyl_rows(save):
    found = weaponunlocks._lists(save)[0]
    rows = []
    for key, (section, source, name, desc) in VINYLS.items():
        entry = found.get(key)
        state = entry[2] if entry and save.ents[entry[0]][0] == int(section, 16) else None
        supported = state in (source, 14, 15)
        values = [dict(label="Actual in save", value=f"State {state}" if state is not None else "Unavailable",
                       type="string", readOnly=True)]
        if supported:
            values.append(dict(label="Unlock flag", type="boolean", mode="vinyl", value=state in (14, 15),
                               section=section, path=f"/vinyl/{key:08x}", expected=state,
                               hint="Experimental. Check the vehicle shop after loading."))
        rows.append(dict(label=name, description=desc, sectionName="Vinyls", values=values))
    return rows


def reward_state(save, mode):
    key, section, *_ = RACE_REWARDS[mode]
    entry = weaponunlocks._lists(save)[0].get(key)
    if entry and save.ents[entry[0]][0] == int(section, 16):
        return entry[2]


def reward_row(save, mode, gold):
    key, section, name, group, total, _ = RACE_REWARDS[mode]
    state = reward_state(save, mode)
    choices = reward_choices(mode, state)
    status = choices.get(state, "Unverified")
    values = [dict(label="Gold medals", value=f"{gold} / {total}" if gold is not None else "Unknown", type="string", readOnly=True),
              dict(label="Actual in save", value=status, type="string", readOnly=True)]
    if state in choices:
        values.append(dict(label="Reward", mode=mode, section=section,
                           path=f"/{mode}/{key:08x}", type="integer", value=state,
                           expected=state, options=choices))
    return dict(label=name, description=group, sectionName="Race Challenges", values=values)


def arcade_access_fields(save):
    """Match only the four named cabinet unlocks in their observed lists."""
    import activities2 as a
    try:
        entries=weaponunlocks._lists(save)[0]
    except fl.FeatureError:
        return {}
    result={}
    for token in a.ARCADE_UNLOCKS:
        owner="arcadegame"+token.replace("_","")
        name="unlock_arcade_"+token+"_unlocked"
        key=fl.h(name)
        entry=entries.get(key)
        section="7f587594" if token=="time_jackers_rewind" else "6df5d2cf"
        if (owner not in dict(a.ARCADE) or (name,"videogames") not in a.UNLOCKS or not entry
                or type(entry[2]) is not int or entry[2] not in (0,2)
                or fl.hexid(save.ents[entry[0]][0])!=section):
            continue
        result[owner]=dict(mode="arcade_access",section=section,path=f"/arcade_access/{key:08x}",
                           label="Unlocked",type="boolean",value=entry[2]==2)
    return result


def drone_fee_fields(save):
    """Match the named payment flag to its venue, independently of flight history."""
    import activities2 as a
    try:
        entries=weaponunlocks._lists(save)[0]
    except fl.FeatureError:
        return {}
    second={"balsero","capri","port_gellhorn","vice_beach","waning_sands"}
    result={}
    for token in a.DRONE_FEES:
        venue="moreausawmill" if token=="moreau" else token.replace("_","")
        name="unlock_story000_drone_racing_payment_"+token+"_paid"
        key=fl.h(name)
        entry=entries.get(key)
        section="7f587594" if token in second else "6df5d2cf"
        if (venue not in a.DRONE_VENUES or (name,"drones") not in a.UNLOCKS or not entry
                or entry[2] not in (0,2) or fl.hexid(save.ents[entry[0]][0])!=section):
            continue
        result[venue]=dict(mode="drone_fee",section=section,path=f"/drone_fee/{key:08x}",
                           label="Fee paid",type="boolean",value=entry[2]==2)
    return result


def set_unlock(data, key, enabled, variant=False, reward=None, vinyl=False, activity_flag=False):
    # Only the named unlock bit changes. Tracker history and shared state bits survive.
    save = fl.Save(data)
    found, lists = weaponunlocks._lists(save) if variant or reward or vinyl or activity_flag else ch._unlock_lists(save)
    n, pos, old = found[key]
    span, tokens = lists[n]
    text = save.secs[n]
    doc = json.loads(text)
    states = doc[fl.CODE][fl.key(save.ents[n][0])][ch.K_UNLOCK_STATES]["$data"]
    if states[pos] != old or tokens[pos] != str(old).encode():
        raise fl.FeatureError("verify_failed")
    bit = 1 if variant else ch.UNLOCKED
    if vinyl:
        section, source, *_ = VINYLS[key]
        if save.ents[n][0] != int(section, 16) or old not in (source, 14, 15) or type(enabled) is not bool:
            raise fl.FeatureError("verify_failed")
        states[pos] = (old if old in (14, 15) else 15) if enabled else source
    elif reward:
        allowed_key = RACE_REWARDS[reward][0]
        choices = reward_choices(reward, old)
        if key != allowed_key or old not in choices or type(enabled) is not int or enabled not in choices:
            raise fl.FeatureError("verify_failed")
        states[pos] = enabled
    else:
        states[pos] = old | bit if enabled else old & ~bit
    updated = list(tokens)
    updated[pos] = str(states[pos]).encode()
    save.secs[n] = fl.splice(text, *span, b",".join(updated))
    built = save.build()
    ch._verify(data, built, {n: doc})
    return built


def update(editor, section, path, value, expected, mode, error):
    data = editor.working_path.read_bytes()
    if not re.fullmatch(f"/{mode}/[0-9a-f]{{8}}", path):
        raise error("bad_value", "Invalid progress record")
    ident = path[-8:]
    if mode in ("drone_fee","arcade_access"):
        arcade=mode=="arcade_access"
        reader=arcade_access_fields if arcade else drone_fee_fields
        entries=reader(fl.Save(data))
        matches=[(v,f) for v,f in entries.items() if f["path"]==path and f["section"]==section]
        if len(matches)!=1 or type(value) is not bool:
            raise error("not_editable","Unknown game access" if arcade else "Unknown drone fee")
        venue,control=matches[0]
        old=control["value"]
        if old is not expected:
            raise error("stale_field","Reload game access" if arcade else "Reload the venue fees")
        if old is value:
            return {"changed":False,"value":value}
        import category_views
        if arcade:
            label=dict(category_views.activities2.ARCADE)[venue]+" · Unlocked"
        else:
            label=next((v for v in category_views.DRONE_VENUES if v.lower().replace(" ","")==venue),"Drone venue")+" · Fee paid"
        built=set_unlock(data,int(ident,16),value,activity_flag=True)
        if reader(fl.Save(built)).get(venue,{}).get("value") is not value:
            raise error("write_failed","Game access verification failed" if arcade else "Drone fee verification failed")
    elif mode == "vinyl":
        key = int(ident, 16)
        if key not in VINYLS or section != VINYLS[key][0] or type(value) is not bool:
            raise error("bad_value", "Unsupported vinyl")
        entry = weaponunlocks._lists(fl.Save(data))[0].get(key)
        if not entry or entry[2] != expected or expected not in (VINYLS[key][1], 14, 15):
            raise error("stale_field", "Reload the vinyl list")
        old, label = expected in (14, 15), VINYLS[key][2]
        built = set_unlock(data, key, value, vinyl=True)
        if (weaponunlocks._lists(fl.Save(built))[0][key][2] in (14, 15)) != value:
            raise error("write_failed", "Vinyl verification failed")
    elif mode in RACE_REWARDS:
        key, required, label, *_ = RACE_REWARDS[mode]
        if section != required or int(ident, 16) != key:
            raise error("bad_value", "Invalid reward record")
        old = reward_state(fl.Save(data), mode)
        choices = reward_choices(mode, old)
        if old not in choices or old != expected:
            raise error("stale_field", "Reload the race reward")
        if str(value) not in map(str, choices):
            raise error("bad_value", "Choose a supported reward state")
        value = int(value)
        built = set_unlock(data, key, value, reward=mode)
        if reward_state(fl.Save(built), mode) != value:
            raise error("write_failed", "Reward verification failed")
    elif mode == "card" and section == "e4fcc5fa":
        built, old, value = change_card(data, int(ident, 16), value, expected, error)
        label = coll.CARD_LABEL[int(ident, 16)]
    elif mode == "collection" and section == "e4fcc5fa" and int(ident, 16) not in coll.CARDS:
        built, old, value = change_record(data, int(ident, 16), value, expected, error)
        label = "Collection record"
    elif mode == "variant_new" and section == "d3f59a5e" and type(value) is bool:
        key = int(ident, 16)
        current = weaponunlocks._lists(fl.Save(data))[0].get(key)
        if key not in weaponunlocks.VARIANT_KITS or not current or current[2] not in (14, 15) or current[2] != expected:
            raise error("stale_field", "Reload the variant entry")
        old, label = current[2] == 15, "Variant marked new"
        built = set_unlock(data, key, value, variant=True)
    elif section == "3000010d" and type(value) is bool and type(expected) is bool:
        if mode == "challenge":
            def lookup(blob):
                return {c["id"]: (c["title"], c["done"]) for g in ch.read(blob)["categories"] for c in g["challenges"]}
        elif mode == "cheat":
            def lookup(blob):
                return {c["id"]: (c["name"], c["unlocked"]) for c in ch.read_cheats(blob)["cheats"] if c["name"] != "Super Jump"}
        else:
            raise error("bad_value", "Invalid progress type")
        label, old = lookup(data).get(ident, (None, None))
        if old is not expected:
            raise error("stale_field", "Reload the progress table")
        if old == value:
            return {"changed": False, "value": value}
        if mode == "challenge":
            if not value:
                raise error("not_editable", "Completed challenge history cannot be reconstructed")
            built, _ = ch.apply(data, {"challenges": [ident]})
        else:
            built = set_unlock(data, int(ident, 16), value)
        if lookup(built)[ident][1] is not value:
            raise error("write_failed", "Progress verification failed")
    else:
        raise error("bad_value", "Invalid progress edit")
    if old == value:
        return {"changed": False, "value": value}
    editor._commit(built, section, path, label, old, value)
    return {"changed": True, "value": value, "history": editor._history[-1]}
