"""Observed equipment item rows, separate from Progress flags and usage."""
from collections import defaultdict

import compendium
import featurelib as fl
import guns

# These identities are named in the item catalog and observed in the matching
# inventory list in the reference saves. They describe stored rows, not equip state.
ITEMS = {
    "binoculars": (3, {"weaponspec_tool_binoculars_hightech"}),
    "flashlight": (3, {"weaponspec_tool_flashlight_default"}),
    "prybar": (1, {"tool_crowbar"}),
    "slimjim": (1, {"tool_slim_jim"}),
    "snapgun": (1, {"tool_snap_gun"}),
    "cutofftool": (1, {"tool_cutoff_tool"}),
    "keycloner": (1, {"tool_key_cloner"}),
    "dyepackjammer": (1, {"tool_dyepack_jammer"}),
}
EXTRA_TOOLS = {"Screwdriver": 0xc7b2d735, "Police Scanner": 0xcbbc1170}
LURES = {
    "Small saltwater lure": "tool_lure_saltwater_small_001",
    "Medium saltwater lure": "tool_lure_saltwater_med_001",
    "Large saltwater lure": "tool_lure_saltwater_large_001",
    "Small freshwater lure": "tool_lure_freshwater_small_001",
    "Medium freshwater lure": "tool_lure_freshwater_med_001",
    "Special freshwater lure": "tool_lure_freshwater_special_001",
}
CATALOG_TOOLS = {"Relay Box": "tool_relay_box", "Parachute Backpack": "tool_parachute_backpack", **LURES}
OPTIONAL_TOOLS={
    'Bolt Cutters':('tool_bolt_cutters',0x291f11d3),
    'Cable Tie':('tool_cable_tie',0xad4c3faf),
    'Advanced Jammer':('tool_immobilizer_bypass',0x00829e1b),
    'Lockpick':('tool_lockpick',0x54e65fba),
    'Plate Changer':('tool_plate_changer',0x2dec0628),
    'Tracker Jammer':('tool_tracker_jammer',0x311b5b76),
    'Flash Drive':('tool_usb_drive',0xddfaae18),
}
assert all(fl.h(lookup)==key for lookup,key in OPTIONAL_TOOLS.values())
TOOL_SLOT = 0xc4de1c03
CARRIED_HOLDER = 0xadd53a2d
CARRIED_SLOT = 0x5e21b84f
LOOT_SLOT = 0xe2f17c38
READ_ERRORS = (fl.FeatureError, fl.money.SaveError, ValueError, KeyError, TypeError, IndexError)


def _inventories(save):
    if sum(entry[0]==guns.SEC for entry in save.ents)!=1:
        return
    try:
        _, inventories = guns._inventories(save.text(guns.SEC))
    except READ_ERRORS:
        return
    for who,index in guns.NTH.items():
        try:
            inventory = inventories[index]
            view = guns._view(inventory, who)
        except READ_ERRORS:
            continue
        yield who, inventory, view


def _tool_count(view, expected_list, keys):
    found = [row for row in view["rows"] if row["item"] in keys]
    if all((row["list"], row["parent_guid"], row["slot"]) == (expected_list, view["root"], TOOL_SLOT)
           for row in found):
        return len(found)
    return None


def inventory_counts(save):
    results = {name:dict.fromkeys(guns.NTH) for name in ITEMS}
    for who, _, view in _inventories(save):
        for name,(expected_list,internal) in ITEMS.items():
            results[name][who] = _tool_count(view, expected_list, {fl.h(v) for v in internal})
    return results


def _carried_bag(inventory, view):
    """Observed holder and documented bag structure, without writes or inferred possession."""
    unknown = {"status": "Unknown"}
    rows = view["rows"]
    holders = [row for row in rows if row["item"] == CARRIED_HOLDER
               or (row["parent_guid"] == view["root"] and row["slot"] == CARRIED_SLOT)]
    if len(holders) != 1:
        return unknown
    holder, = holders
    if (holder["item"], holder["list"], holder["parent_guid"], holder["slot"]) != (
            CARRIED_HOLDER, 1, view["root"], CARRIED_SLOT):
        return unknown
    children = defaultdict(list)
    for row in rows:
        children[row["parent_guid"]].append(row)
    bags = children[holder["guid"]]
    if not bags:
        return {"status": "No bag carried"}
    if len(bags) != 1 or bags[0]["list"] != 1:
        return unknown
    bag, = bags
    from garage_studio_engine import TRUNK_BAGS, TRUNK_COMMODITIES
    name = next((entry["label"] for entry in TRUNK_BAGS if int(entry["id"], 16) == bag["item"]), None)
    if name is None:
        return unknown
    loot = children[bag["guid"]]
    if any(row["list"] != 1 or row["slot"] != LOOT_SLOT or children[row["guid"]] for row in loot):
        return {"status": name, "contents": None}
    try:
        quantity = guns._column(inventory[fl.money.K_MAIN][fl.money.K_QTY], False)
        if any(quantity[row["pos"]] <= 0 for row in loot):
            return {"status": name, "contents": None}
        names = {int(entry["id"], 16): entry["label"] for entry in TRUNK_COMMODITIES}
        contents = [dict(name=names.get(row["item"], "Unidentified item"), quantity=quantity[row["pos"]])
                    for row in loot]
    except READ_ERRORS:
        return {"status": name, "contents": None}
    return {"status": name, "contents": contents}


def extra_inventory(save):
    import progression_catalog

    names = progression_catalog.catalog()["unlockNames"]
    catalog_keys = {label: fl.h(internal) if names.get(f"{fl.h(internal):08x}") == internal else None
                    for label, internal in CATALOG_TOOLS.items()}
    tools = EXTRA_TOOLS | catalog_keys
    result = {who: {"tools": dict.fromkeys(tools), "carried": {"status": "Unknown"}}
              for who in guns.NTH}
    for who, inventory, view in _inventories(save):
        result[who] = {"tools": {name: _tool_count(view, 1, {key}) if key is not None else None
                                 for name, key in tools.items()},
                       "carried": _carried_bag(inventory, view)}
    return result


def optional_keys():
    import progression_catalog
    names=progression_catalog.catalog()['unlockNames']
    return {label:key for label,(lookup,key) in OPTIONAL_TOOLS.items() if names.get(fl.hexid(key))==lookup}


def optional_inventory(save):
    """One verified unequipped tool row per character, observed in additional saves."""
    keys=optional_keys();result={who:dict.fromkeys(OPTIONAL_TOOLS) for who in guns.NTH}
    for who,inventory,view in _inventories(save):
        try:
            quantity=guns._column(inventory[fl.money.K_MAIN][fl.money.K_QTY],False)
            flags=guns._column(inventory[fl.money.K_MAIN][fl.money.K_FLAG],True)
            for label,key in keys.items():
                matches=[r for r in view['rows'] if r['item']==key]
                if not matches:result[who][label]=0
                elif len(matches)==1:
                    r=matches[0];pos=r['pos']
                    if (r['list']==1 and r['slot']==TOOL_SLOT and r['parent_guid']==view['root'] and quantity[pos]==1 and flags[pos] is False
                            and not any(child['parent_guid']==r['guid'] for child in view['rows'])):
                        result[who][label]=1
        except READ_ERRORS:pass
    return result


def metal_detector_discovery(save):
    if sum(entry[0]==compendium.SEC for entry in save.ents)!=1:
        return None
    try:
        text=save.text(compendium.SEC)
        groups=fl.payload(text,compendium.SEC)[compendium.K_LIST]
        if sum(group[compendium.K_TYPE]==compendium.T_EQUIPMENT for group in groups)!=1:
            return None
        key=fl.h("weaponspec_tool_detector_default")
        flags=[flag for item,flag in compendium._lists(text).get(compendium.T_EQUIPMENT,[]) if item==key]
        return False if not flags else True if flags==[1] else None
    except READ_ERRORS:
        return None
