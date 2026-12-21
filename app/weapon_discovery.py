"""Use the compendium writer for verified weapon sightings."""

import re
from collections import Counter

import category_views as cv
import compendium as c
import featurelib as fl
import variant_fields


MODE = "weapon_discovery"
SECTION = "dbf71c51"
PATH = re.compile(r"/discover-weapon/([0-9a-f]{8})")
TOTAL = (c.STUDIED, c.C_WEAPONS)
STANDARD = (c.STUDIED, c.C_STANDARD)
PROGRESS = ("totalprogressmade", "weaponsdiscovered")
READ_ERRORS = (fl.money.SaveError, ValueError, TypeError, KeyError, IndexError, AttributeError)
# Each entry has one flag-1 sighting in the full reference SARC0001.
# Its 196 total and 66 standard match the canonical menu. The named extra
# melee records below have no counter contribution. Extras with conflicting
# engine counter roles stay locked.
OBSERVED = {
    0x619a96e0: ("weaponkit_autorifle_assault_shop_featured_01", ("weapons",)),
    0x62dd0d81: ("weaponkit_autorifle_carbine_excon_puzzbwsh_01", ("weapons",)),
    0x0dcc553c: ("weaponkit_heavy_gpmg_puzzscp3_01", ("weapons",)),
    0x6267136c: ("weaponkit_melee_bat_reward_candysuxx_01", ("weapons",)),
    0x6e8770ba: ("weaponkit_melee_knife_combat_excon_discohtot_01", ("weapons",)),
    0x02679e44: ("weaponkit_melee_knife_diver_discoapp2", ("weapons",)),
    0x8d73e454: ("weaponkit_melee_knife_diver_excon_discosc_01", ("weapons",)),
    0x50f88a6e: ("weaponkit_melee_knife_fixed_character_donnie_01", ("weapons",)),
    0xb8c92e0f: ("weaponkit_melee_knife_fixed_excon_secrelm3_01", ("weapons",)),
    0x83c4ecc5: ("weaponkit_melee_knife_fixed_ie_puzzthp_01", ("weapons",)),
    0xf71dd6de: ("weaponkit_pistol_civilian_character_lucia_prologue", ("weapons",)),
    0x4b76ed28: ("weaponkit_pistol_civilian_reward_3am_01", ("weapons",)),
    0x51d3a2e9: ("weaponkit_pistol_fiftycal_excon_discopt1_01", ("weapons",)),
    0x0eb9aede: ("weaponkit_pistol_polymer_auto_excon_discomdd_01", ("weapons",)),
    0x9e7557a0: ("weaponkit_pistol_polymer_auto_ie_dump_01", ("weapons",)),
    0x520e3438: ("weaponkit_pistol_polymer_character_dwnply_01", ("weapons",)),
    0xda248785: ("weaponkit_pistol_service_character_brian_01", ("weapons",)),
    0x70c4d65d: ("weaponkit_pistol_service_character_raul_01", ("weapons",)),
    0x5a297b68: ("weaponkit_pistol_service_excon_dtmku_01", ("weapons",)),
    0xe60b1c1f: ("weaponkit_pistol_service_excon_puzzbwpb_01", ("weapons",)),
    0xa8151ff9: ("weaponkit_pistol_service_excon_puzzmba2_01", ("weapons",)),
    0x95ce7b6c: ("weaponkit_pistol_service_excon_puzzmba2_02", ("weapons",)),
    0x017f9fed: ("weaponkit_pistol_service_excon_secreotrbf_01", ("weapons",)),
    0x24708d4a: ("weaponkit_revolver_civilian_excon_puzzscp1d_01", ("weapons",)),
    0xb45b016e: ("weaponkit_revolver_civilian_excon_secreotrcf_01", ("weapons",)),
    0xec552a26: ("weaponkit_shotgun_assault_mission_dtchdt_01", ("weapons",)),
    0x1eac0ce3: ("weaponkit_shotgun_pumpaction_short_reward_s4s_01", ("weapons",)),
    0x11a1b24a: ("weaponkit_shotgun_sbs_standard_excon_discomc_01", ("weapons",)),
    0xe0fb4976: ("weaponkit_smg_compact_ie_psmug_01", ("weapons",)),
    0xc40f3ec4: ("weaponkit_smg_heavy_excon_puzzys_01", ("weapons",)),
    0x555e2464: ("weaponkit_smg_micro_reward_excon_01", ("weapons",)),
    0x21c5830f: ("weaponkit_smg_tactical_shop_featured_01", ("weapons",)),
    0xf80bfc1e: ("weaponkit_sniper_hunter_adv_excon_secresdr3_01", ("weapons",)),
    0x73196453: ("weaponkit_sniper_hunter_excon_secresdr2_01", ("weapons",)),
    0x1d0118bb: ("weaponkit_sniper_hunter_shop_featured_01", ("weapons",)),
    0xe96513dc: ("weaponkit_sniper_service_excon_secresdr4_01", ("weapons",)),
    0x5e50e4e2: ("weaponkit_tacrifle_hunting_excon_puzzscp2_01", ("weapons",)),
    0xdbcadd80: ("weaponkit_tacrifle_sporting_excon_discotif_01", ("weapons",)),
    0xd39bacd9: ("weaponspec_melee_crowbar_01a", ()),
    0x673fe88a: ("weaponspec_melee_golfclub_default", ("weapons", "standard")),
    0xdfd9e0ba: ("weaponspec_melee_hammer_default", ("weapons", "standard")),
    0xe107d85a: ("weaponspec_melee_pipewrench_default", ("weapons", "standard")),
    0xfb1f3128: ("weaponspec_melee_shovel_01a", ()),
    0x57df654f: ("weaponspec_melee_shovel_02a", ()),
    0x027df103: ("weaponspec_melee_sledgehammer_01a", ()),
    0x44b3e022: ("weaponspec_melee_spade_01a", ()),
    0xcd41efd4: ("weaponspec_melee_spade_02a", ()),
    0xf575ff13: ("weaponspec_melee_switchblade_default", ("weapons", "standard")),
}


def _candidate_map():
    entries = c.CANDIDATES[c.T_WEAPONS]
    counts = Counter(entry["hash"] for entry in entries)
    candidates = {}
    for entry in entries:
        key, name = entry["hash"], entry["name"]
        if counts[key] != 1 or not name or not name.startswith(("weaponkit_", "weaponspec_")):
            continue
        if fl.h(name) != key:
            continue
        if key in OBSERVED:
            if OBSERVED[key] != (name, entry["counts"]):
                continue
        elif entry["grade"] != "seen":
            continue
        if label := variant_fields.base_name(entry):
            candidates[key] = dict(entry, label=label)
    return candidates


def _state(save):
    if any(sum(entry[0] == section for entry in save.ents) != 1 for section in (c.SEC, fl.STATS)):
        raise fl.FeatureError("protected", "Weapon discovery needs unique memory and Stats sections.")
    text = save.text(c.SEC)
    types = [entry[c.K_TYPE] for entry in fl.payload(text, c.SEC)[c.K_LIST]]
    if any(type(kind) is not int for kind in types) or len(set(types)) != len(types) or c.T_WEAPONS not in types:
        raise fl.FeatureError("protected", "Weapon discovery records are missing or ambiguous.")
    lists = c._lists(text)
    weapons = lists[c.T_WEAPONS]
    if any(type(flag) is not int or flag != 1 for _, flag in weapons) or len(dict(weapons)) != len(weapons):
        raise fl.FeatureError("protected", "Weapon discovery flags are ambiguous.")
    stats = fl.Stats(save.text(fl.STATS))
    repeated = cv.duplicate_stat_keys(stats)
    for (base, qualifier), kind in ((TOTAL, "int32"), (STANDARD, "int32"), (PROGRESS, "float")):
        key = (fl.h(base), fl.h(qualifier), fl.h(fl.STORY))
        record = stats.row(*key)
        if not record or record["type"] != kind or key in repeated:
            raise fl.FeatureError("protected", "A related weapon counter could not be verified.")
        if kind == "int32" and (type(record["value"]) is not int or not 0 <= record["value"] < 2**31):
            raise fl.FeatureError("protected", "A weapon counter is outside its saved bounds.")
    progress = stats.value(*PROGRESS)
    if type(progress) is not float or not fl.savedit._same("float", progress, fl.pct32(stats.value(*STANDARD), 50)):
        raise fl.FeatureError("protected", "Standard weapon progress does not match its saved counter.")
    return lists, stats


def eligible(save):
    try:
        lists, stats = _state(save)
        present = dict(lists[c.T_WEAPONS])
        return {key for key, entry in _candidate_map().items() if key not in present
                and ("weapons" not in entry["counts"] or stats.value(*TOTAL) < 2**31 - 1)
                and ("standard" not in entry["counts"] or stats.value(*STANDARD) < 2**31 - 1)}
    except READ_ERRORS:
        return set()


def apply(editor, changes, error):
    raw = editor.working_path.read_bytes()
    save = fl.Save(raw)
    lists, stats = _state(save)
    present, requested, candidates = dict(lists[c.T_WEAPONS]), set(), _candidate_map()
    for edit in changes:
        match = PATH.fullmatch(edit["path"])
        if edit["section"] != SECTION or not match or edit["value"] is not True:
            raise error("bad_value", "Use the weapon discovery checkbox.")
        key = int(match[1],16)
        if edit["expected"] is not False or key in present:
            raise error("stale_field", "Reload the weapon before checking discovery.")
        if key not in candidates or key in requested:
            raise error("not_editable", "This weapon discovery could not be verified.")
        requested.add(key)
    if not requested:
        raise error("bad_value","Choose a missing weapon discovery.")
    keys = [key for key in candidates if key in requested]
    deltas = {stat:sum(role in candidates[key]["counts"] for key in keys)
              for stat,role in ((TOTAL,"weapons"),(STANDARD,"standard"))}
    old = {stat:stats.value(*stat) for stat in deltas}
    amounts = {stat:old[stat]+delta for stat,delta in deltas.items()}
    if any(n >= 2**31 for n in amounts.values()):
        raise error("not_editable","A linked weapon counter would exceed its saved range.")
    if deltas[STANDARD]:
        amounts[PROGRESS] = fl.pct32(amounts[STANDARD], 50)
    label = candidates[keys[0]]["label"] + " · Discovered" if len(keys)==1 else f"Weapon discoveries · {len(keys)}"
    for stat, amount in amounts.items():
        stats.set(*stat, amount, label)
    expected_stats, _ = stats.apply()
    expected_memory = c._append(save.text(c.SEC), c.T_WEAPONS, keys, 1)
    built, _ = c.apply(raw, {"groups": ["weapons"], "ids": keys, "flag": 1,
                             "unverified_ok": any(key in OBSERVED for key in keys)})
    checked = fl.Save(built)
    sections = list(save.secs)
    sections[save.index(c.SEC)] = expected_memory
    sections[save.index(fl.STATS)] = expected_stats
    if [entry[0] for entry in checked.ents] != [entry[0] for entry in save.ents]:
        raise error("write_failed", "Weapon discovery changed the save layout.")
    if checked.secs != sections or c._lists(checked.text(c.SEC))[c.T_WEAPONS] != lists[c.T_WEAPONS] + [(key,1) for key in keys]:
        raise error("write_failed", "Weapon discovery changed unexpected data.")
    editor._commit(built, SECTION, changes[0]["path"] if len(keys)==1 else "/discover-weapons",label,False,True)
    return [f"Weapons studied · {old[TOTAL]} → {amounts[TOTAL]}",
            f"Standard issue weapons · {old[STANDARD]} → {amounts[STANDARD]}. Inventory stays unchanged."]


def update(editor, section, path, value, expected, error):
    apply(editor,[dict(section=section,path=path,value=value,expected=expected)],error)
    return {"changed": True, "value": True, "history": editor._history[-1]}


def check_batch(editor, changes, error):
    edits = [edit for edit in changes if edit.get("mode") == MODE]
    if not edits or len(changes) == len(edits):
        return
    candidates = _candidate_map()
    roles = set()
    for edit in edits:
        match = PATH.fullmatch(edit["path"])
        if match and (key := int(match[1], 16)) in candidates:
            roles.update(candidates[key]["counts"])
    specs = []
    if "weapons" in roles:
        specs.append(TOTAL)
    if "standard" in roles:
        specs.extend((STANDARD, PROGRESS))
    stats = cv.StatFields(editor)
    linked = {field["path"] for spec in specs if (field := stats.get("", *spec))}
    for edit in changes:
        if edit.get("mode") == MODE or not edit.get("section"):
            continue
        prefix, _, index = edit["path"].rpartition("/")
        if not index.isdecimal():
            continue
        try:
            if int(edit["section"],16) & fl.M32 == fl.STATS and f"{prefix}/{int(index)}" in linked:
                raise error("bad_request", "Apply the discovery separately from the weapon counter it updates.")
        except ValueError:
            continue
