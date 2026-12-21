"""Append verified standout Progress flags without changing their counters or inventory."""
import re

import category_views
import compendium
import featurelib as fl

MODE = "standout_discovery"


def apply(editor, changes, error):
    presets = category_views.catalog("ref-unique-vehicles")["items"]
    models, _, names = category_views.base_catalog()
    verified = {}
    for preset in presets:
        key = int(preset["hash"],16)
        name = names.get(key) or category_views.STANDOUTS.get(preset["hash"],{}).get("name")
        if name and key not in models and category_views.verified_standout_key(preset,name):
            verified[key] = name
    requested = {}
    for change in changes:
        path = change.get("path","")
        match = re.fullmatch(r"/discover(-driven)?-standout/([0-9a-f]{8})",path)
        if not match or change.get("section") != "dbf71c51" or change.get("expected") is not False or change.get("value") is not True:
            raise error("bad_value","Choose a verified missing standout.")
        key = int(match[2],16)
        if key not in verified or key in requested:
            raise error("not_editable","Cannot verify a unique requested standout.")
        requested[key] = 3 if match[1] else 1
    raw = editor.working_path.read_bytes()
    save = fl.Save(raw)
    original = list(save.secs)
    sections = [section[0] for section in save.ents]
    kind = compendium.T_VEHICLES
    try:
        before = category_views.vehicle_memory_lists(save)
        if requested.keys() & dict(before[kind]).keys():
            raise error("stale_field","A requested standout already has a saved record.")
        text = save.text(compendium.SEC)
        expected = list(before[kind])
        for flag in (1,3):
            keys = sorted(key for key,value in requested.items() if value == flag)
            if keys:
                text = compendium._append(text,kind,keys,flag)
                expected.extend((key,flag) for key in keys)
        save.set_text(compendium.SEC,text)
        built = save.build()
        observed = fl.Save(built)
        if (sections != [section[0] for section in observed.ents]
            or any(a != b for section,a,b in zip(sections,original,observed.secs,strict=True) if section != compendium.SEC)
            or category_views.vehicle_memory_lists(observed) != {**before,kind:expected}):
            raise error("write_failed","Standout flags did not verify.")
    except (fl.money.SaveError, KeyError, TypeError, ValueError, IndexError) as exc:
        raise error("not_editable","The saved standout compendium could not be verified.") from exc
    editor._commit(built,"dbf71c51","/discover-standouts","Discovered standouts",[],
                   [verified[key] for key in requested])
    return [f"Discovered standouts · {len(requested)}. Saved counters and garage inventory stay unchanged."]
