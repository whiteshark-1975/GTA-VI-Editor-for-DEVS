"""Per-character wardrobe inventory and listed saved outfits."""
import hashlib
import json
from pathlib import Path
from collections import Counter
from functools import lru_cache

import equip
import charlooks
import featurelib
import garmentnames
import items
import weaponunlocks
import outfiteditor
import outfits
import removeclothes
import body_fields
import wardrobe_npc_references
import progression_catalog
import garment_catalogue_states
import item_swatches
import garment_shop_links
import wardrobe_ensembles

SECTION = "d3f59a5e"
PEOPLE = ("lucia", "jason")
CATALOG = {x["id"]: x for x in items.catalog()["items"] if x["l"] == 4}
try:
    DISPLAY_NAMES = json.loads(Path(__file__).with_name("clothing-display-names.json").read_bytes())
except (OSError,ValueError):
    DISPLAY_NAMES = {}
try:
    GARMENT_PRICES = json.loads(Path(__file__).with_name("garment-prices.json").read_bytes())
except (OSError,ValueError):
    GARMENT_PRICES = {}
GARMENT_PRICES = {key: value for key, value in GARMENT_PRICES.items()
                  if key in CATALOG and type(value) is int and 0 <= value <= 2**53-1}
try:
    conditional = json.loads(Path(__file__).with_name("garment-conditional.json").read_bytes())
except (OSError,ValueError):
    conditional = {}
GTA_PLUS_PRICES = {key: value for key, value in conditional.items()
                   if key in GARMENT_PRICES and type(value) is int and GARMENT_PRICES[key] == value}
GROUPS = {"tops": "Tops", "bottoms": "Bottoms", "shoes": "Shoes", "hats": "Headwear",
          "glasses": "Eyewear", "jewellery": "Jewellery",
          "piercings": "Piercings", "underwear": "Underwear", "other": "Other"}


def group(meta, label):
    # Left wrist includes both bracelets and watches. The watch tag only identifies
    # special rewards, so also use the verified model families and display names.
    slot = meta.get("s")
    if "watch" in meta["tg"] or "_watch" in meta.get("n", "") or (
            slot == "01add2ee" and ("Watch" in label or label.startswith(("Novak Laurent ", "B&G Ark Royal ", "Crowex ")))):
        return "Watches"
    if slot == "1078a25f":
        return "Headphones" if "Headphones" in label or "Earbuds" in label else "Other"
    if slot == "31ef8d0c":
        return "Masks & wraps"
    if slot == "54c8d2be":
        return "Helmets"
    if slot == "a037e99f":
        return "Hats"
    if slot == "f5da1b9e":
        return "Gloves"
    if slot == "74b680fb":
        return "Socks"
    if meta.get("cat") == "hats":
        return "Other"
    return GROUPS.get(meta.get("cat"), "Other")



def _piece_name(piece):
    ident = piece["id"]
    label = body_fields.piece_name(ident, piece.get("label") or garmentnames.label(ident))
    if label == "Unidentified piece" and piece.get("slotName", ""):
        slot = piece["slotName"].removeprefix("slotid_wardrobe_").replace("_", " ")
        if slot and not slot.startswith("slotid"):
            return f"Unidentified piece ({slot})"
    return label


def _state_name(state, fallback):
    word = equip.STATES.get(int(state, 16))
    if word is None:
        return fallback
    if word.startswith(("var_", "state_")):
        return f"{'Variant' if word.startswith('var_') else 'State'} {int(word.split('_')[1])}"
    return {"base": "Default", "hooddown": "Hood down", "hoodup": "Hood up", "up_helmet": "Helmet up",
            "hatcapbackwards": "Cap backwards", "gloves_alt": "Alternate gloves"}.get(word, word.replace("_", " ").capitalize())


def _catalogue_state(ident,state):
    row=garment_catalogue_states.STATES.get(int(ident,16),{}).get(int(state,16))
    if row is None:
        return None
    name,ordinal,observed=row
    fallback=name.replace("_"," ").capitalize() if name else f"Catalogue state {ordinal+1}"
    provenance="Game catalogue Â· outfit observed" if observed else "Exact game catalogue"
    return dict(value=state,label=_state_name(state,fallback),source=provenance)


def _slot_details(data, who, source, protected, seen, story, owned):
    kits = source["kits"]
    details = [dict(id=piece["id"], name=_piece_name(piece), state=piece["state"],
                    stateLabel=_state_name(piece["state"], "Saved state"), stateOptions=[]) for piece in kits]
    if protected or owned is None:
        return details
    if any(piece["catalog"] == "mine" and piece["id"] not in owned and int(piece["id"], 16) not in items.OWNER_ONLY
           for piece in kits):
        return details
    pairs = [[piece["id"], piece["state"]] for piece in kits]
    slot = source["slot"]
    for index, detail in enumerate(details):
        ident = detail["id"]
        catalogue = {f"{state:08x}" for state in garment_catalogue_states.STATES.get(int(ident,16),{})} if ident in owned and kits[index]["catalog"]=="mine" else set()
        exact = set(seen.get(ident, ())) | story.get(ident, set()) | catalogue
        verified = []
        for candidate in sorted(exact - {detail["state"]}):
            target = dict(kits=[*pairs[:index], [ident, candidate], *pairs[index + 1:]],
                          label=source["label"], flag=source["flag"])
            try:
                if outfiteditor.check(data, {who: {"slots": {slot: target}}})[who][slot]:
                    continue
            except (featurelib.money.SaveError, featurelib.FeatureError):
                continue
            verified.append(candidate)
        unnamed = [state for state in verified if int(state, 16) not in equip.STATES]
        for candidate in verified:
            fallback = f"Observed variant {unnamed.index(candidate) + 1}" if len(unnamed) > 1 and candidate in unnamed else "Observed variant"
            detail["stateOptions"].append(_catalogue_state(ident,candidate) if candidate in catalogue else dict(value=candidate, label=_state_name(candidate, fallback),source="Observed outfit"))
    return details

def snapshot(data, who):
    who = who or PEOPLE[0]
    if who not in PEOPLE:
        raise ValueError("Invalid character")
    result = dict(label=who.title()+" wardrobe", sectionName="Wardrobe", values=[],
                  expected=hashlib.sha256(data).hexdigest(), who=who, clothes=[], slots=[], looks={},
                  presets=[], layers=[], current=[], wornSlot=None, costumes=[])
    inv = next(c for c in items.read(data)["characters"] if c["key"] == who)
    if inv["problem"]:
        result.update(problem="Inventory unavailable", values=[dict(label="Inventory", value="Unknown")])
        return result
    save = featurelib.Save(data)
    try:
        unlocks, _ = weaponunlocks._lists(save)
    except (featurelib.FeatureError, featurelib.money.SaveError):
        unlocks = None
    award_items = progression_catalog.catalog().get("garmentAwards", {})
    result["rewardSets"] = reward_sets()
    result["bulkRoom"] = items.money.item_cap(inv["items"],items.ITEM_MAX,items.ITEM_HEADROOM,who)-inv["items"]
    result["bulkVerifiedRoom"] = max(0,items.ITEM_MAX-inv["items"])
    have = set(inv["have"])
    removal = removeclothes.status(data).get(who) or {}
    removable = set(removal.get("items", []))
    outfit = next(c for c in outfiteditor.read(data)["characters"] if c["key"] == who)
    saved = next(c for c in outfits.read(data)["characters"] if c["key"] == who)
    current = outfit.get("current") or {}
    wearing = [p["id"] for p in current.get("kits", [])] + current.get("wornElsewhere", [])
    worn = set(wearing)
    labels = {p["id"]: p["label"] for p in current.get("kits", [])}
    result["current"] = [body_fields.piece_name(k,labels.get(k) or garmentnames.label(k)) for k in wearing]
    if outfit["problem"] or saved["problem"]:
        result["warning"] = "Outfit data unavailable. Clothing edits are disabled."
    else:
        records = {slot["slot"]: slot for slot in outfit["slots"]}
        appearance = save.text(equip.LOOKS)
        rowmap = equip._row_slots(equip._wardrobes(save.text(items.SEC))[who][1])
        story = {}
        for record in outfiteditor.STORY[who]:
            for kit, state in record["kits"]:
                story.setdefault(kit, set()).add(state)
        owned = set(outfit["owned"]) if outfit.get("owned") is not None else None
        evidence=outfiteditor._Evidence(appearance,save.text(items.SEC),who)
        # A name reserves the slot even when the outfit contains no pieces.
        used = sum(not slot["empty"] or slot["label"] not in (None, "00000000")
                   for slot in saved["outfitSlots"])
        free = sum(slot["listed"] and slot["empty"] and slot["label"] in (None, "00000000")
                   for slot in saved["outfitSlots"])
        result.update(inUse=used, limit=outfits.LIMIT, free=max(0, min(free, outfits.LIMIT-used)))
        for s in saved["outfitSlots"]:
            if not s["listed"]:
                continue
            empty = s["empty"] and s["label"] in (None, "00000000")
            if s["worn"]:
                result["wornSlot"] = s["number"]
            protected = s["worn"] or s["unknown"]
            source = records.get(s["slot"])
            details = _slot_details(data, who, source, protected, outfit["shown"], story, owned) if source else []
            result["slots"].append(dict(id=s["slot"], number=s["number"], empty=empty,
                name="Empty" if empty else s["labelName"] or "Custom outfit",
                worn=s["worn"], protected=protected, look=s["has"], kitDetails=details,
                kits=[[kit["id"], kit["state"]] for kit in details], pieces=[kit["name"] for kit in details]))
        for look in saved["outfits"]:
            label = look.get("title") or look["name"] or "Custom outfit"
            if look["variant"]:
                label += " Â· " + look["variant"].replace("_", " ")
            label += f" Â· #{look['number']}"
            reason = ("Saved" if look["state"] == "has" else "Requires missing gear" if look["leftOut"]
                      else "Acquire special items first" if any(g["owned"] is not True and
                      set(CATALOG.get(g["id"], {}).get("tg", [])) & {"story","watch"} for g in look["garments"]) else "")
            category = ("NPC" if look["name"] == "Nudist" else "Story" if look.get("story")
                        else "Modded" if look["src"] == "modded" else "Outfits")
            result["presets"].append(dict(id=look["id"], name=label, category=category, reason=reason,
                pieces=[garmentnames.label(g["id"]) or "Unidentified piece" for g in look["garments"]]))
            if not reason:
                result["looks"][look["id"]] = category + " Â· " + label
        costume = {}
        for look in saved["outfits"]:
            for g in look["garments"]:
                if not g["catalog"]:
                    costume.setdefault((g["id"],g["state"]), look.get("title") or look["name"] or "Custom")
        for k, info in items.TRY_ON.items():
            if info["who"] == who:
                costume.setdefault((k, f"{equip.BASE:08x}"), "NPC Â· "+info["cat"])
        for (k, st), source in costume.items():
            blocked = k in outfit["noShow"]
            model_context = wardrobe_npc_references.get(who, k, st) if not blocked else {}
            result["costumes"].append(dict(id=k, state=st, name=garmentnames.label(k) or "Unidentified piece",
                                           source=source, blocked=blocked, **model_context))
    ids,extra = clothing_menu_ids(who)
    names = Counter(garmentnames.label(k) for k in ids + extra)
    layers = {}
    for k in ids + extra:
        meta = CATALOG[k]
        tags = meta["tg"]
        owned = k in have
        label = garmentnames.label(k) or "Unidentified garment"
        category = group(meta, label)
        reason = ""
        if "warning" in result:
            reason = "Unverified"
        elif k in worn:
            reason = "Wearing"
        elif "story" in tags or removeclothes.story_kept(int(k, 16)):
            reason = "Story item"
        elif owned and k not in removable:
            reason = "Outfit linked" if any(k == g["id"] for s in outfit["slots"] for g in s["kits"]) else "Special item"
        elif names[label] > 1:
            reason = "Matching names"
        slot = meta.get("s")
        can_wear = False
        state = None
        if slot and not result.get("warning") and int(k,16) not in equip.HIDES.get(who, {}):
            h = int(k,16)
            resolved = equip.resolve(h)
            if resolved["known"] and who in resolved["who"] and resolved["slot"] == slot:
                layer = layers.setdefault(slot, dict(id=slot, name=(resolved["slotName"] or category)
                    .removeprefix("slotid_wardrobe_").replace("_"," ").title(), worn=[]))
                if k in worn:
                    layer["worn"].append(k)
                st, _ = equip.state_for(appearance, who, h, int(slot,16), rowmap)
                can_wear = st is not None
                shown = outfit["shown"].get(k, [])
                state = (shown[0] if len(shown)==1 else outfit["modelStates"].get(k)
                         or (f"{st:08x}" if st is not None else None))
        result["clothes"].append(dict(id=k, name=label, group=category, owned=owned, reason=reason,
            layer=slot, canWear=can_wear, kitState=state,
            aliases=garmentnames.ALSO.get(k, []), luxury="watch" in tags,
            story="story" in tags, missionSensitive="story" in tags or removeclothes.story_kept(int(k,16)),
            extra="itemdb" in tags, experimental=bool({"gamedata","edited","itemdb"}.intersection(tags))))
        saved = unlocks.get(int(k, 16)) if unlocks is not None else None
        result["clothes"][-1].update(
            unlockRow=None if unlocks is None else saved is not None,
            unlockState=saved[2] if saved is not None else None,
            awardItem=k in award_items, cataloguePrice=GARMENT_PRICES.get(k),
            gtaPlusEligible=k in GTA_PLUS_PRICES,shopSwatch=item_swatches.get(k),shopLabel=garment_shop_links.label(k))
        if owned and state and "warning" not in result and int(k,16) in evidence.owned:
            options=[_catalogue_state(k,f"{candidate:08x}") for candidate in evidence.catalogue_states(int(k,16))
                     if not evidence.garment(int(k,16),candidate)]
            if options:
                result["clothes"][-1]["exactStates"]=options
        display=DISPLAY_NAMES.get(k)
        if display and (label==display["label"] or label.startswith(display["label"]+", ")):
            result["clothes"][-1].update(displayName=display["label"],styleFamily=display["family"])
    result["clothes"].sort(key=lambda row: row["name"].casefold())
    result["shopLabels"]=garment_shop_links.labels()
    result["ensembles"] = wardrobe_ensembles.snapshot(data,who,result["slots"],evidence,result.get("free",0)) if not result.get("warning") else []
    result["costumePacks"] = costume_packs(who)
    empty = next((slot for slot in result["slots"] if slot["empty"] and not slot["protected"]), None)
    if empty and result.get("free") and "warning" not in result:
        clothes = {row["id"]: row for row in result["clothes"]}
        for pack in result["costumePacks"]:
            if pack["armorExcluded"] or not all(clothes[k]["owned"] and clothes[k]["kitState"] for k in pack["items"]):
                continue
            draft = [[k, clothes[k]["kitState"]] for k in pack["items"]]
            try:
                if not outfiteditor.check(data, {who: {"slots": {empty["id"]: {"kits": draft, "label": f"{outfiteditor.GENERIC:08x}", "flag": 0}}}})[who][empty["id"]]:
                    pack["draft"] = draft
            except (featurelib.FeatureError, featurelib.money.SaveError):
                pass
    result["layers"] = sorted(layers.values(), key=lambda x:x["name"])
    result["values"] = [dict(label="Owned", value=len(have.intersection(ids)), readOnly=True),
                        dict(label="Catalogue", value=len(ids), readOnly=True)]
    return result


def clothing_menu_ids(who):
    ids = items.clothing_ids(who)
    extra = [k for k, m in CATALOG.items() if "itemdb" in m["tg"] and items.WHO_CODE[who] in m["c"]
             and int(k, 16) not in items.VEST_GARMENTS]
    return ids,extra


def reward_sets():
    menu_ids = {key for who in PEOPLE for part in clothing_menu_ids(who) for key in part}
    return [reward for reward in progression_catalog.catalog().get("garmentAwardSets", [])
            if set(reward["items"]) <= menu_ids]


@lru_cache(maxsize=1)
def _costume_packs():
    rows = json.loads(Path(__file__).with_name("costume-packs.json").read_bytes())
    menus = {who: set().union(*clothing_menu_ids(who)) for who in PEOPLE}
    awards = {frozenset(row["items"]) for row in reward_sets()}
    seen = set()
    result = []
    for row in rows:
        keys = frozenset(row["items"])
        if featurelib.h(row["lookup"]) != int(row["id"], 16) or keys in awards:
            continue
        armor = {key for key in keys if int(key, 16) in items.VEST_GARMENTS}
        eligible = keys - armor
        owners = [who for who, menu in menus.items() if eligible and eligible <= menu]
        if len(owners) != 1 or row["wearer"] not in (None, owners[0]):
            continue
        who = owners[0]
        identity = who, eligible
        if identity in seen:
            continue
        seen.add(identity)
        result.append(dict(key=row["id"], who=who, items=sorted(eligible), armorExcluded=bool(armor)))
    return result


def costume_packs(who):
    return [dict(row) for row in _costume_packs() if row["who"] == who]


def _reorder_saved_kits(data, plan, error):
    """Use the verified outfit section writer without reconciling inventory."""
    save = featurelib.Save(data)
    if sum(entry[0] == outfits.SEC for entry in save.ents) != 1:
        raise error("not_editable", "Saved outfit layout is ambiguous.")
    if any(problems for slots in outfiteditor.check(data, plan).values() for problems in slots.values()):
        raise error("not_editable", "This saved outfit cannot be safely reordered.")
    text = save.text(outfits.SEC)
    positions = outfits._layout(text)
    writes, replacements = {}, []
    for who, change in plan.items():
        for key, target in change["slots"].items():
            current = outfiteditor.export(data, who, key)
            if (current["label"] != target["label"] or current["flag"] != target["flag"]
                    or Counter(map(tuple, current["kits"])) != Counter(map(tuple, target["kits"]))):
                raise error("stale_field", "Reload the saved outfit before changing its order.")
            if current["kits"] == target["kits"]:
                continue
            slot, label, flag = int(key, 16), int(current["label"], 16), current["flag"]
            first, last = positions[who][slot]
            old_kits = [(int(piece, 16), int(state, 16)) for piece, state in current["kits"]]
            if text[first:last] != outfits.record_text(slot, old_kits, label, flag):
                raise error("not_editable", "The saved outfit record format could not be verified.")
            kits = [(int(piece, 16), int(state, 16)) for piece, state in target["kits"]]
            record = outfits.record_text(slot, kits, label, flag)
            writes.setdefault(who, {})[slot] = record
            replacements.append((first, last, record))
    if not replacements:
        return data

    updated = text
    for first, last, record in sorted(replacements, reverse=True):
        updated = featurelib.splice(updated, first, last, record)
    outfits._verify(text, updated, writes)
    save.set_text(outfits.SEC, updated)
    built = save.build()
    if featurelib.Save(built).secs != save.secs:
        raise error("write_failed", "The outfit order did not verify. No edits saved.")
    return built


def _bulk_add(data, requests, error):
    """Keep the verified inventory and unlock only the garments in this grant."""
    save = featurelib.Save(data)
    if sum(entry[0]==items.SEC for entry in save.ents)!=1:
        raise error("not_editable","The wardrobe inventory is ambiguous.")
    built, _ = items.apply(data,{"add":requests},worn_guard=True)
    edited = featurelib.Save(built)
    before, lists = weaponunlocks._lists(save)
    after, _ = weaponunlocks._lists(edited)
    touched = set()
    chosen = {int(row["item"],16) for row in requests}
    for ident in chosen & weaponunlocks.GARMENTS:
        if ident not in before or before[ident][2]!=0:
            continue
        n,pos,_ = before[ident]
        if save.ents[n][0]==items.SEC or after.get(ident) != (n,pos,weaponunlocks.OWNED):
            raise error("write_failed","The new garment unlock did not verify.")
        lists[n][1][pos] = str(weaponunlocks.OWNED).encode()
        touched.add(n)
    save.set_text(items.SEC,edited.text(items.SEC))
    for n in touched:
        span,tokens = lists[n]
        save.secs[n] = featurelib.splice(save.secs[n],*span,b",".join(tokens))
    result = save.build()
    if featurelib.Save(result).secs != save.secs:
        raise error("write_failed","The wardrobe bulk grant did not survive the save rebuild.")
    return result


def _verify_untouched_outfits(before, after, targets, wearers, error, body_targets=()):
    """Check all saved-outfit candidates, including hidden slots, after the whole edit."""
    def appearance(data):
        save = featurelib.Save(data)
        return tuple(text for entry, text in zip(save.ents, save.secs, strict=True)
                     if entry[0] == outfits.SEC)

    original, updated = appearance(before), appearance(after)
    if original == updated:
        return
    try:
        old, = original
        new, = updated
        old_layout, new_layout = outfits._layout(old), outfits._layout(new)
        for who in PEOPLE:
            if who in body_targets:
                # Full appearance restoration explicitly replaces this character's outfits and pointers.
                continue
            active_pointer = charlooks.worn_state(old, who)["ptr"].get(equip.K_ACTIVE)
            active = int(active_pointer[1], 16) if active_pointer else None
            new_pointer = charlooks.worn_state(new, who)["ptr"].get(equip.K_ACTIVE)
            if active in old_layout[who] and (not new_pointer or new_pointer[1] != active_pointer[1]):
                raise ValueError("Active outfit changed")
            allowed = targets.get(who, set())
            if who in wearers and active in outfits.OUTFIT_SLOTS:
                slot = slice(*old_layout[who][active])
                worn = slice(*new_layout[who][active])
                old_name, old_flag, _ = outfits._what(old[slot])
                new_name, new_flag, _ = outfits._what(new[worn])
                if (old_name, old_flag) != (new_name, new_flag):
                    raise ValueError("Worn outfit metadata changed")
                allowed = allowed | {active}
            if any(old[slice(*old_layout[who][slot])] != new[slice(*new_layout[who][slot])]
                   for slot in outfits.OUTFIT_SLOTS - allowed):
                raise ValueError("Untouched outfit changed")
    except (featurelib.FeatureError, ValueError, KeyError, TypeError, IndexError):
        raise error("write_failed", "An untouched saved outfit or active slot changed. No edits saved.") from None


def update(editor, section, path, value, expected, error):
    if section != SECTION or path != "/wardrobe/batch" or not isinstance(value, dict) or not value:
        raise error("bad_value", "Invalid wardrobe request")
    data = editor.working_path.read_bytes()
    if expected != hashlib.sha256(data).hexdigest():
        raise error("stale_field", "The save changed. Discard wardrobe edits and reload.")
    if any("/body/" in field for field in value):
        built, before = body_fields.apply(data, editor.original_path.read_bytes(), value, error)
        _verify_untouched_outfits(data, built, {}, set(), error,
                                 {field.split("/")[0] for field in value})
        editor._commit(built, section, path, "Body", before, value)
        return dict(changed=True, value=value, history=editor._history[-1])
    additions, removals, plans, before, take_off = [], {}, {}, {}, {}
    bulk = []
    extras = 0
    pages, wear, custom, state_only, reorders, strict, encoded = {}, {}, {}, {}, {}, {}, {}
    targets = {}
    slot_kinds = ("slot", "catalogue", "pieces", "copy")
    for field, target in value.items():
        parts = field.split("/")
        if len(parts) != 3 or parts[0] not in PEOPLE:
            raise error("bad_value", "Invalid wardrobe selection")
        who, kind, key = parts
        if who not in pages:
            page = snapshot(data, who)
            pages[who] = ({r["id"]: r for r in page["clothes"]}, {r["id"]: r for r in page["slots"]}, page)
        clothes, slots, page = pages[who]
        looks = page["looks"]
        if kind in slot_kinds and key in slots:
            if sum(f"{who}/{other}/{key}" in value for other in slot_kinds) > 1:
                raise error("bad_value", "Choose one change per saved outfit slot.")
            targets.setdefault(who, set()).add(int(key, 16))
        if kind == "wear":
            layer = next((x for x in page["layers"] if x["id"] == key), None)
            if not layer or len(layer["worn"]) > 1 or not isinstance(target,str):
                raise error("bad_value","Choose a valid clothing layer.")
            old = next(iter(layer["worn"]), "")
            before[field] = old
            if target == old:
                raise error("bad_value","This layer is unchanged.")
            if target:
                row = clothes.get(target)
                if not row or not row["canWear"] or row["layer"] != key or value.get(who+"/item/"+target) is False:
                    raise error("bad_value","This item cannot be worn on the selected layer.")
                wear.setdefault(who, []).append(target)
            else:
                take_off.setdefault(who, []).append(old)
        elif kind == "catalogue" and key in slots and not slots[key]["protected"]:
            import outfit_browser
            if slots[key]["empty"] and not page["free"]:
                raise error("bad_value","No free saved outfit slots.")
            entry = outfit_browser.selection(who,target)
            if any(value.get(who+"/item/"+kit) is False for kit,_ in entry["kits"]):
                raise error("bad_value","A selected piece is marked for removal.")
            before[field] = slots[key]["name"]
            custom.setdefault(who,dict(slots={}))["slots"][key] = entry
        elif kind == "copy" and key in slots and not slots[key]["protected"]:
            source = slots.get(target) if isinstance(target, str) else None
            if not source or source["empty"] or source["protected"] or target == key:
                raise error("bad_value", "Choose another saved outfit from this character.")
            if any(f"{who}/{other}/{target}" in value for other in slot_kinds):
                raise error("bad_value", "Copy from a saved outfit without pending slot edits.")
            if slots[key]["empty"] and not page["free"]:
                raise error("bad_value", "No free saved outfit slots.")
            record = outfiteditor.export(data, who, target)
            if any(value.get(f"{who}/item/{piece}") is False for piece, _ in record["kits"]):
                raise error("bad_value", "A selected piece is marked for removal.")
            before[field] = slots[key]["name"]
            strict.setdefault(who, dict(slots={}))["slots"][key] = {
                name: record[name] for name in ("kits", "label", "flag")}
        elif kind == "pieces" and key in slots and not slots[key]["protected"]:
            slot = slots[key]
            if not isinstance(target,list) or not target:
                raise error("bad_value","Choose a preset or edit pieces. Use Clear slot to remove an entire outfit.")
            if any(not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(part, str) for part in pair)
                   for pair in target) or len({piece for piece, _ in target}) != len(target):
                raise error("bad_value", "Choose compatible pieces for this character.")
            exact_group = next((g for g in page.get("ensembles",[]) if g["drafts"].get(key)==target),None)
            if exact_group:
                if any(value.get(f"{who}/item/{piece}") is False for piece,_ in target):
                    raise error("bad_value","A selected piece is marked for removal.")
                record=outfiteditor.export(data,who,key)
                before[field]=record["kits"]
                encoded.setdefault(who,dict(slots={},acknowledgeUnverified=True))["slots"][key]=dict(kits=target,
                    label=record["label"] if not slot["empty"] else f"{outfiteditor.GENERIC:08x}",flag=record["flag"] if not slot["empty"] else 0)
                continue
            saved_states = dict(slot["kits"])
            alternates = {(detail["id"], choice["value"]) for detail in slot["kitDetails"] for choice in detail["stateOptions"]}
            allowed = {(r["id"], r["kitState"]) for r in clothes.values() if r["kitState"]}
            allowed.update((r["id"], r["state"]) for r in page["costumes"] if not r["blocked"])
            allowed.update(saved_states.items())
            allowed.update(alternates)
            allowed.update((r["id"],option["value"]) for r in clothes.values() if r["id"] not in saved_states and r["owned"] for option in r.get("exactStates",[]))
            changed_state = {(piece, state) for piece, state in target if piece in saved_states and saved_states[piece] != state}
            needs_evidence = (set(map(tuple, target)) - allowed) | (changed_state - alternates)
            observed = {tuple(pair) for source in slots.values() if not source["empty"] and not source["protected"]
                        for pair in source["kits"]} if needs_evidence else set()
            if needs_evidence - observed or any(value.get(f"{who}/item/{piece}") is False for piece, _ in target):
                raise error("bad_value", "Choose compatible pieces and verified alternate states for this slot.")
            record = outfiteditor.export(data, who, key)
            before[field] = record["kits"]
            only_order = Counter(map(tuple, target)) == Counter(map(tuple, record["kits"]))
            only_states = bool(changed_state) and [piece for piece, _ in target] == list(saved_states)
            destination = reorders if only_order else strict if needs_evidence else state_only if only_states else custom
            destination.setdefault(who, dict(slots={}))["slots"][key] = dict(kits=target, allowUnwritten=destination is custom,
                label=record["label"] if only_order or not slot["empty"] else f"{outfiteditor.GENERIC:08x}",
                flag=record["flag"] if only_order or not slot["empty"] else 0)
        elif kind in ("item","bulkItem") and key in clothes:
            row = clothes[key]
            if type(target) is not bool or row["reason"] == "Unverified" or target == row["owned"]:
                raise error("bad_value", "This clothing change is unavailable")
            before[field] = row["owned"]
            if kind=="bulkItem":
                if target is not True or row["reason"]=="Wearing" or who+"/item/"+key in value:
                    raise error("bad_value","Bulk grants require a missing garment with no other clothing edit.")
                extras+=row["extra"]
                if extras>1:
                    raise error("bad_value","Stage experimental item database garments individually.")
                bulk.append(dict(owner=who,item=key))
            elif target:
                additions.append(dict(owner=who, item=key))
            else:
                removals.setdefault(who, set()).add(int(key, 16))
                if row["reason"] == "Wearing":
                    take_off.setdefault(who, []).append(key)
        elif kind == "slot" and key in slots and not slots[key]["protected"]:
            slot = slots[key]
            plan = plans.setdefault(who, dict(clear=[], add=[], place={}))
            if not isinstance(target, str) or target in plan["add"] or not (
                    target in looks or target == "clear" and not slot["empty"]):
                raise error("bad_value", "Choose a different outfit for each slot")
            before[field] = slot["name"]
            if not slot["empty"]:
                plan["clear"].append(key)
            if target != "clear":
                plan["add"].append(target)
                plan["place"][target] = key
        else:
            raise error("bad_value", "Unknown or protected wardrobe entry")
    if strict and any(problems for slots in outfiteditor.check(data, strict).values() for problems in slots.values()):
        raise error("not_editable", "The saved outfit could not be verified for this slot.")
    built = data
    if take_off:
        built, _ = equip.apply(built, {w: dict(unequip=sorted(set(keys)), takeOffKept=True, acknowledgeUnverified=True)
                                       for w, keys in take_off.items()})
    if removals:
        save = featurelib.Save(built)
        inventory, _ = items.remove_garments(save.text(items.SEC), removals)
        save.set_text(items.SEC, inventory)
        built = save.build()
    if additions:
        built, _ = items.apply(built, {"add": additions})
    if bulk:
        built = _bulk_add(built,bulk,error)
    if wear:
        built, _ = equip.apply(built, {w: dict(equip=keys, addIfMissing=True, acknowledgeUnverified=True)
                                     for w, keys in wear.items()}, evidence=data)
    if plans:
        built, _ = outfits.apply(built, plans)
    if state_only:
        original = featurelib.Save(built)
        built, _ = outfiteditor.apply(built, state_only)
        verified = featurelib.Save(built)
        if any(before_bytes != after_bytes for entry, before_bytes, after_bytes in
               zip(original.ents, original.secs, verified.secs, strict=True) if entry[0] != outfiteditor.SEC):
            raise error("write_failed", "A saved piece state edit affected another save section. No edits saved.")
    if custom:
        built, _ = outfiteditor.apply(built, custom)
    if strict:
        original = featurelib.Save(built)
        if any(problems for slots in outfiteditor.check(built, strict).values() for problems in slots.values()):
            raise error("not_editable", "The saved outfit no longer verifies with the other changes.")
        built, _ = outfiteditor.apply(built, strict)
        verified = featurelib.Save(built)
        if any(a != b for entry, a, b in zip(original.ents, original.secs, verified.secs, strict=True)
               if entry[0] != outfiteditor.SEC):
            raise error("write_failed", "The saved outfit edit affected another save section. No edits saved.")
    if encoded:
        if any(set(problems)-{"unknown_state"} for slots in outfiteditor.check(built,encoded).values() for problems in slots.values()):
            raise error("not_editable","The encoded clothing combination no longer verifies.")
        built, _ = outfiteditor.apply(built, encoded)
    if reorders:
        built = _reorder_saved_kits(built, reorders, error)
    _verify_untouched_outfits(data, built, targets, set(wear) | set(take_off), error)
    after = {who: snapshot(built, who) for who in pages}
    final_clothes = {who: {row["id"]:row for row in page["clothes"]} for who,page in after.items()}
    for field, target in value.items():
        who, kind, key = field.split("/")
        if kind == "wear":
            layer = next((x for x in after[who]["layers"] if x["id"]==key), None)
            if not layer or layer["worn"] != ([target] if target else []) or (
                    target and equip.inspect(built,who,target)["status"] != "worn"):
                raise error("write_failed","Worn clothing did not verify. No edits saved.")
            continue
        if kind == "catalogue":
            saved = outfiteditor.export(built,who,key)
            if any(saved[k]!=custom[who]["slots"][key][k] for k in ("kits","label","flag")):
                raise error("write_failed","The outfit did not verify. No edits saved.")
            continue
        if kind in ("pieces", "copy"):
            record = outfiteditor.export(built, who, key)
            planned = next(plan[who]["slots"][key] for plan in (reorders, state_only, custom, strict, encoded)
                           if key in plan.get(who, {}).get("slots", {}))
            if any(record[k] != planned[k] for k in ("kits", "label", "flag")):
                raise error("write_failed", "Outfit did not verify. No edits saved.")
            continue
        row = (final_clothes[who].get(key) if kind in ("item","bulkItem") else
               next((r for r in after[who]["slots"] if r["id"] == key), None))
        if not row or not (row["owned"] == target if kind in ("item","bulkItem") else
                           row["empty"] if target == "clear" else row["look"] == target):
            raise error("write_failed", "Wardrobe verification failed. Check outfit conflicts or space. No edits saved.")
    if (reorders or strict) and built == data:
        return dict(changed=False, value=value)
    editor._commit(built, section, path, "Wardrobe", before, value)
    return dict(changed=True, value=value, history=editor._history[-1])
