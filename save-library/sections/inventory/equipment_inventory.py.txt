"""Observed equipment item rows, separate from Progress flags and usage."""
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
READ_ERRORS = (fl.FeatureError, fl.money.SaveError, ValueError, KeyError, TypeError, IndexError)


def inventory_counts(save):
    results = {name:dict.fromkeys(guns.NTH) for name in ITEMS}
    if sum(entry[0]==guns.SEC for entry in save.ents)!=1:
        return results
    try:
        _, inventories = guns._inventories(save.text(guns.SEC))
    except READ_ERRORS:
        return results
    for who,index in guns.NTH.items():
        try:
            rows = guns._view(inventories[index],who)["rows"]
        except READ_ERRORS:
            continue
        for name,(expected_list,internal) in ITEMS.items():
            keys = {fl.h(v) for v in internal}
            found = [row for row in rows if row["item"] in keys]
            if all(row["list"] == expected_list for row in found):
                results[name][who] = len(found)
    return results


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
