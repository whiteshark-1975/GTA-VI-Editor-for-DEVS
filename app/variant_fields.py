"""Individual variant ownership. Use inventory recipes, never the discovery flag."""
from collections import Counter, defaultdict
from hashlib import sha256

import featurelib as fl
import gamelabels
import gungear
import guns
import items
import weaponawards
import weaponunlocks

SECTION = f"{guns.SEC:08x}"
CATALOG = {int(e["id"], 16): (int(e["g"][0], 16), int(e["s"], 16))
           for e in items.VARIANTS if len(e["g"]) == 1 and e["c"] == "LJ"
           and int(e["id"], 16) in weaponunlocks.VARIANT_KITS}
# Directly observed in the session inventories, outside items.VARIANTS.
CATALOG[0x6267136C] = (0x29E48687, 0x89CBC678)
ALTERNATE = {0x65761B58: (0x29E48687, 0x89CBC678)}
# Shooting range history is independent of the kit recipe in weaponawards.
RANGE_HISTORY = {0x21c5830f: 0x0bf0ba90, 0x619a96e0: 0xea4df887}


def _require(ok):
    if not ok:
        raise fl.FeatureError("verify_failed")


def _award(key):
    record = weaponawards.AWARDS.get(key)
    if record:
        _require(tuple(record[1:]) == CATALOG[key])
        return record[0]


def base_counts(inv, who):
    """Count inventory records only. A throwable's ammunition is stored separately."""
    rows = guns._view(inv, who)["rows"]
    return Counter(row["item"] for row in rows if row["list"] == 3)


def weapon_tab(name):
    if name.startswith("weaponkit_"):
        return "variants"
    return {"melee": "melee", "thrown": "explosives"}.get(name.split("_")[1], "guns")


def base_name(entry):
    return entry["label"] or {
        "weaponspec_melee_golfclub_default": "Golf Club",
        "weaponspec_melee_hammer_default": "Hammer",
        "weaponspec_melee_pipewrench_default": "Pipe Wrench",
        "weaponspec_melee_switchblade_default": "Switchblade",
    }.get(entry["name"])


def base_detail(name):
    return {
        "weaponspec_launched_rpg_default": "Standard",
        "weaponspec_launched_rpg_homing": "Homing",
        "weaponspec_melee_shovel_01a": "Shovel 1",
        "weaponspec_melee_shovel_02a": "Shovel 2",
        "weaponspec_melee_spade_02a": "Spade",
    }.get(name)


def ownership(field):
    """Return a verified inventory result independently of editability and UI copy."""
    if field and field.get("verified") is True and type(field.get("value")) is bool:
        return field["value"]
    return None


def fields(data):
    save = fl.Save(data)
    text = save.text(guns.SEC)
    revision = sha256(text).hexdigest()
    _, invs = guns._inventories(text)
    gear = gungear.read(data)
    result = {}
    for who, nth in guns.NTH.items():
        if "problem" in gear[who]:
            continue
        records = gear[who]["guns"]
        by_item = defaultdict(list)
        for name, row in records.items():
            for kit in row["kits"]:
                by_item[int(kit["item"], 16)].append((name, kit))
        inv = invs[nth]
        view = guns._view(inv, who)
        weapons = view["weapons"]
        rows = {r["guid"]: r for r in view["rows"]}
        base_rows, children = defaultdict(list), defaultdict(list)
        for r in rows.values():
            children[r["parent_guid"]].append(r)
            if r["list"] == 3 and r["parent_guid"] == view["container"] and r["slot"] == guns.OWNED_SLOT:
                base_rows[r["item"]].append(r)
        links = defaultdict(list)
        for r in rows.values():
            if r["item"] in CATALOG:
                parent = rows.get(r["parent_guid"], {})
                links[r["item"]].append((parent.get("item"), r["slot"]))
        awards = guns._award_ids(inv, missing_ok=True)
        ids, counts = awards or ([], [])
        for key, (base, slot) in CATALOG.items():
            present = bool(links[key])
            matches = by_item[key]
            award = _award(key)
            linked = award in ids
            note = ""
            reason = ""
            verified = True
            parents = []
            if present:
                for name, _ in matches:
                    row = records[name]
                    weapon = items._gun_name(int(row["weapon"], 16))
                    if sum(other["weapon"] == row["weapon"] for other in records.values()) > 1:
                        weapon += f" #{row['row'] + 1}"
                    parents.append(weapon)
                blocked = [parent for parent, (name, kit) in zip(parents, matches)
                           if kit["remove"] not in (None, "award", "no_standard_kit")
                           or len(records[name]["kits"]) == 1]
                if len(matches) != len(links[key]) or any(
                        link not in (CATALOG[key], ALTERNATE.get(key)) for link in links[key]):
                    reason = "Inventory link needs verification"
                    verified = False
                elif len(set(parents)) != len(parents):
                    reason = "Multiple copies on the same weapon · " + ", ".join(dict.fromkeys(parents))
                elif blocked:
                    reason = "Required or last remaining variant on " + ", ".join(blocked)
                elif linked and (ids.count(award) != 1 or counts[ids.index(award)] != 1):
                    reason = "Award count needs verification"
                    verified = False
                else:
                    notes = []
                    if linked:
                        notes.append("Linked award")
                    if any(k["equipped"] for _, k in matches):
                        notes.append("Active")
                    if any(k["parts"] for _, k in matches):
                        notes.append("Includes customizations")
                    if len(matches) > 1:
                        notes.append(f"{len(matches)} copies · " + " and ".join(parents))
                    note = " · ".join(notes)
            elif base not in weapons:
                if base not in items.GUNS:
                    reason = "Missing base item recipe"
                else:
                    note = "Includes " + items._gun_name(base)
            elif f"{base:08x}" not in records:
                reason = "Base inventory needs verification"
                matches_base=[r for r in view["rows"] if r["item"]==base]
                if len(matches_base)==1 and not children.get(matches_base[0]["guid"]):
                    reason=items._gun_name(base)+" has no attached kit. Ownership unverified."
                verified = False
            elif not base_rows[base]:
                reason=items._gun_name(base)+" has no supported owned inventory slot for this variant."
            elif len(base_rows[base]) != 1 or any(r["list"]!=1 or r["slot"]!=slot
                                                 for r in children[base_rows[base][0]["guid"]]):
                reason=items._gun_name(base)+" has an ambiguous kit layout."
            path = f"/variant_owner/{who}/{key:08x}"
            result[path] = dict(label=who.title(), type="boolean", mode="variant_owner",
                                path=path, section=SECTION, value=present, expected=revision,
                                readOnly=bool(reason), verified=verified, hint=reason or note,
                                linkedAward=linked, hasAwardRecipe=award is not None)
            if verified and len(parents) > 1:
                result[path]["copyParents"] = parents
            if key in RANGE_HISTORY:
                result[path]["rangeAwardRecorded"] = RANGE_HISTORY[key] in ids if awards is not None else None
    return result


def _remove(data, picks):
    save = fl.Save(data)
    text = save.text(guns.SEC)
    original, invs = guns._inventories(text)
    gear = gungear.read(data)
    remove, switch = [], []
    for who, keys in picks.items():
        nth = guns.NTH[who]
        inv = invs[nth]
        awards = set()
        for name, row in gear[who]["guns"].items():
            kept = [k for k in row["kits"] if int(k["item"], 16) not in keys]
            if not kept:
                raise fl.FeatureError("keep_one_variant")
            if not any(k["standard"] or k["equipped"] for k in kept) and len(kept) < len(row["kits"]):
                switch.append(dict(owner=who, gun=name, item=kept[0]["item"]))
        for key in keys:
            for name, row in gear[who]["guns"].items():
                if any(k["item"] == f"{key:08x}" for k in row["kits"]):
                    remove.append(dict(owner=who, gun=name, item=f"{key:08x}"))
            if _award(key) is not None:
                awards.add(_award(key))
        # A recorded reward must lose its matching single award too, or the
        # game may refuse to grant it again. Keep both typed columns aligned.
        ids, counts = guns._award_ids(inv, missing_ok=True) or ([], [])
        drop = {i for i, award in enumerate(ids) if award in awards}
        if not drop:
            continue
        _require(all(counts[i] == 1 and ids.count(ids[i]) == 1 for i in drop))
        for column in (guns.K_AWARD_IDS, guns.K_AWARD_COUNTS):
            pos = guns._award_obj(text, nth, column)
            tokens = items._array_tokens(text, pos)
            _require(len(tokens) == len(ids))
            text = items._rewrite_array(text, pos, [t for i, t in enumerate(tokens) if i not in drop])
            values = inv[guns.K_AWARDS][column]["$data"]
            values[:] = [v for i, v in enumerate(values) if i not in drop]
    _require(guns._inventories(text) == (original, invs))
    save.set_text(guns.SEC, text)
    data = save.build()
    if switch:
        data = gungear.apply(data, {"use": switch})[0]
    return gungear.apply(data, {"remove": remove})[0]


def _give(data, picks):
    _, invs = guns._inventories(fl.Save(data).text(guns.SEC))
    bases = []
    for who, keys in picks.items():
        missing = {CATALOG[k][0] for k in keys} - guns._view(invs[guns.NTH[who]], who)["weapons"]
        bases.extend(dict(owner=who, item=f"{base:08x}") for base in sorted(missing))
    if bases:
        data = items.apply(data, {"add": bases})[0]
    save = fl.Save(data)
    text = save.text(guns.SEC)
    _, invs = guns._inventories(text)
    views, plans = {}, {}
    for who, keys in picks.items():
        inv = invs[guns.NTH[who]]
        view = views[who] = guns._view(inv, who)
        ids = guns._award_ids(inv, missing_ok=True)
        plan = plans[who] = dict(rows=[], off=[], awards=[])
        for key in sorted(keys, key=lambda k: (CATALOG[k][0], k)):
            base, slot = CATALOG[key]
            parent = next((r["guid"] for r in view["rows"] if r["list"] == 3 and
                           r["item"] == base and r["parent_guid"] == view["container"]
                           and r["slot"] == guns.OWNED_SLOT), None)
            _require(parent is not None)
            children = [r for r in view["rows"] if r["parent_guid"] == parent]
            _require(all(r["list"] == 1 and r["slot"] == slot for r in children))
            first = not children and not any(r[0] == parent for r in plan["rows"])
            plan["rows"].append((parent, key, slot, first))
            award = _award(key)
            if award is not None and ids and award not in ids[0]:
                plan["awards"].append(award)
    text, _ = guns._write_kits(text, invs, views, plans)
    save.set_text(guns.SEC, text)
    return save.build()


def _finish(original, edited, added, removed):
    # The engine's broad repair passes may clean unrelated unlocks. Keep only
    # the verified inventory and recompute unlocks for the requested IDs.
    save = fl.Save(original)
    save.set_text(guns.SEC, fl.Save(edited).text(guns.SEC))
    owners = weaponunlocks.owned(save)
    found, lists = weaponunlocks._lists(save)
    stale = weaponunlocks._stale(found, save, owners)
    changes = {}
    for key in added | removed:
        if key not in found:
            continue
        n, pos, old = found[key]
        if key in added:
            new = old | weaponunlocks.OWNED
        elif key in stale:
            new = stale[key][3]
        else:
            continue
        if new != old:
            changes[key] = new
            lists[n][1][pos] = str(new).encode()
    for n in {found[k][0] for k in changes}:
        span, tokens = lists[n]
        save.secs[n] = fl.splice(save.secs[n], *span, b",".join(tokens))
    built = save.build()
    parsed = fl.Save(built)
    _require(parsed.secs == save.secs)
    final = weaponunlocks._lists(parsed)[0]
    _require(all(final[k][2] == v for k, v in changes.items()))
    return built


def update(editor, section, path, value, expected, error):
    if path != "/variant_owner/batch":
        value, expected = {path: value}, {path: expected}
    if (section != SECTION or not isinstance(value, dict) or not value or
            not isinstance(expected, dict) or value.keys() != expected.keys()):
        raise error("bad_value", "Invalid ownership request")
    data = editor.working_path.read_bytes()
    options = fields(data)
    give, take = defaultdict(set), defaultdict(set)
    before, after = {}, {}
    for name, wanted in value.items():
        field = options.get(name)
        if not field or type(wanted) is not bool:
            raise error("bad_value", "Choose a mapped character variant")
        if field["expected"] != expected[name]:
            raise error("stale_field", "Inventory changed. Reload the variants list.")
        # A false placeholder on an unverified kit cannot authorize a no-op.
        if ownership(field) is None:
            raise error("not_editable", field["hint"] or "Variant ownership is unverified.")
        if wanted == field["value"]:
            continue
        if field["readOnly"]:
            raise error("not_editable", field["hint"])
        _, _, who, ident = name.split("/")
        key = int(ident, 16)
        (give if wanted else take)[who].add(key)
        label = who.title() + " · " + gamelabels.QUALIFIER_LABELS.get(key, "Variant")
        before[label], after[label] = not wanted, wanted
    if not before:
        return {"changed": False}
    edited = _remove(data, take) if take else data
    if give:
        edited = _give(edited, give)
    built = _finish(data, edited, set().union(*give.values()), set().union(*take.values()))
    actual = fields(built)
    _require(all(actual[k]["value"] == value.get(k, f["value"]) for k, f in options.items()))
    if editor.working_path.read_bytes() != data:
        raise error("stale_field", "Inventory changed. Reload the variants list.")
    label = next(iter(before)) if len(before) == 1 else f"Variant ownership · {len(before)} changes"
    editor._commit(built, section, path, label, before, after)
    return {"changed": True, "history": editor._history[-1]}

