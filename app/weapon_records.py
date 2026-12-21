"""Saved weapon history keyed by exact specs, independently of possession."""
import featurelib as fl

SCHEMA = (
    ("Combat","Combat shots","shotscombat","int32"),
    ("Combat","Accuracy","accuracy","float"),
    ("Combat","Headshots","headshots","int32"),
    ("Combat","Incapacitations","incapacitations","int32"),
    ("Combat","Deaths","deaths","int32"),
    ("Combat","Farthest kill · raw","furthestkill","float"),
    ("Damage","Dealt","damagedealt","float"),
    ("Damage","Received","damagereceived","float"),
    ("History","Owned now flag","ownednow","bool"),
    ("History","Purchased count","numownedpurchased","u8"),
    ("History","Pickups","pickedup","u32"),
    ("History","Repeat pickups","repickedup","int32"),
    ("History","Loadout time","loadoutduration","int64"),
    ("Spending and mods","Weapon spending","spendweapons","int64"),
    ("Spending and mods","Mod spending","spendweaponmods","int64"),
    ("Spending and mods","Modifications","nummods","u32"),
    ("Spending and mods","Kits collected","kitscollected","u8"),
)


GEAR = {fl.h("weaponspec_sports_"+key):label for key,label in (
    ("basketball_default","Basketball"), ("american_football_default","American football"),
    ("american_football_mini","Mini football"), ("american_football_egg","Football · Egg"),
    ("flying_disc_default","Flying disc"), ("tennis_racket_default","Tennis racket"),
    ("volleyball_default","Volleyball"))}


# Exact saved qualifier names, verified against hashes-and-pairings.tsv.
# These specs are history rows outside the game's selectable weapon menu.
EXTRA = {fl.h(name): (label, area, tab, group) for name, label, area, tab, group in (
    ("vehicle_weaponspec_player_buzzard_default", "Buzzard mounted weapon", "weapons", "guns", "Mounted weapons"),
    ("weaponspec_thrown_item_default", "Thrown item", "weapons", "explosives", "Throwables"),
    ("weaponspec_proximity_mine_default", "Proximity Mine", "weapons", "explosives", "Throwables"),
    ("weaponspec_pistol_fiftycal_arcade_topdown", "Arcade · Pistol", "activities", "games", "Arcade weapons"),
    ("weaponspec_autorifle_special_arcade_topdown", "Arcade · Assault Rifle", "activities", "games", "Arcade weapons"),
    ("weaponspec_shotgun_assault_arcade_topdown", "Arcade · Shotgun", "activities", "games", "Arcade weapons"),
)}
EXTRA_ROUTES = frozenset((area, tab) for _, area, tab, _ in EXTRA.values())
PRIMARY = ("Kills", "Held time", "Shots", "Hits")
COSMETICS = fl.h("cosmetics")
COSMETIC_SLOTS = {fl.h(f"weaponslot_{slot}"): label for slot, label in (
    ("unarmed", "Unarmed"), ("melee", "Melee"), ("thrown", "Thrown"),
    ("longarm", "Longarm"), ("shortarm", "Shortarm"),
)}


def extra_rows(editor):
    import category_views as cv

    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = cv.StatFields(editor)
    duplicates = cv.duplicate_stat_keys(fields.stats)
    rows = []
    for q, (label, area, tab, group) in EXTRA.items():
        usage = list(extra(fields, duplicates, q))
        if usage:
            rows.append(dict(label=label, description="Saved weapon history", sectionName="Weapon history",
                             editGroup=group, area=area, tab=tab, weaponExtra=True,
                             values=[value for name in PRIMARY for value in usage if value["label"] == name],
                             weaponHistory=[value for value in usage if value["label"] not in PRIMARY]))
    return rows


def _cosmetic_field(fields, duplicates, qualifier):
    from category_views import game_stat

    item = game_stat(fields, fl.STORY, duplicates, "Saved byte", COSMETICS, "u8", qualifier)
    value = item["value"]
    if type(value) is int and 0 <= value <= 255:
        return dict(item, mode="weapon_stat", weaponCosmetic=True, recordName=COSMETIC_SLOTS[qualifier],
                    sourcePath=item["path"], minimum=0, maximum=255)
    return None


def cosmetic_rows(editor):
    """Show the saved weapon-slot bytes without interpreting them."""
    import category_views as cv

    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = cv.StatFields(editor)
    duplicates = cv.duplicate_stat_keys(fields.stats)
    rows = []
    for qualifier, label in COSMETIC_SLOTS.items():
        field = _cosmetic_field(fields, duplicates, qualifier)
        if field:
            rows.append(dict(label=label, description="", sectionName="Weapon-slot cosmetics", values=[field]))
    return rows


def gear_rows(fields,repeated):
    for q,label in GEAR.items():
        entries=list(extra(fields,repeated,q))
        if not entries:
            continue
        top=("Pickups","Repeat pickups","Loadout time","Held time")
        yield dict(label=label,description="Stats only",editGroup="Sports gear",gear=True,
                   values=[v for name in top for v in entries if v["label"]==name],
                   weaponHistory=[v for v in entries if v["label"] not in top])


def extra(fields, repeated, q):
    import category_views as cv
    specs = [(group,label,base,kind,fl.STORY) for group,label,base,kind in SCHEMA]
    if q in GEAR or q in EXTRA:
        specs.extend(("Combat",label,base,kind,fl.STORY) for label,base,kind in (
            ("Kills","kills","int32"),("Held time","heldduration","int64"),
            ("Shots","shots","int32"),("Hits","hitspeds","int32")))
    for who,owner in (("Lucia",0xb3634b85),("Jason",0x25350e5c)):
        specs.extend([(who,who+" kills","kills","int32",owner),
                      (who,who+" held time","heldduration","int64",owner)])
    for group,label,base,kind,owner in specs:
        if not fields.stats.row(base,q,owner):
            continue
        field = cv.game_stat(fields,owner,repeated,label,base,kind,q)
        if field.get("mode")=="game_stat":
            field["mode"]="weapon_stat"
            if base in ("heldduration","loadoutduration"):
                field.update(unit="ms",trialTime=True)
            if base=="accuracy":
                field["unit"]="percent"
        field["historyGroup"]=group
        if q in EXTRA:
            record, area, tab, _ = EXTRA[q]
            field.update(weaponExtra=True, recordName=record, weaponExtraArea=area, weaponExtraTab=tab)
            if field.get("mode") == "weapon_stat" and kind == "int64":
                field["value"] = str(field["value"])
            if base == "ownednow":
                field["label"] = "Recorded possession flag"
        if q in GEAR:
            field["gear"]=True
            if base=="ownednow":
                field["label"]="Recorded possession flag"
        yield field


def control(editor,path):
    import category_views as cv
    import variant_fields
    fields=cv.StatFields(editor)
    parts=path.split("/")
    if len(parts) not in (6,7) or not parts[-1].isdigit():
        return None
    group=fields.stats.groups.get(parts[3])
    index=int(parts[-1])
    if not group or index>=len(group["qual"]):
        return None
    q=fields.stats.tables["qual"][group["qual"][index]]
    base=fields.stats.tables["base"][group["base"][index]]
    if base == COSMETICS and q in COSMETIC_SLOTS:
        if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
            return None
        cosmetic = _cosmetic_field(fields, cv.duplicate_stat_keys(fields.stats), q)
        return cosmetic if cosmetic and cosmetic["path"] == path else None
    if q in EXTRA:
        if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
            return None
    elif q not in GEAR:
        if editor._weapon_data_cache is None:
            editor._weapon_fields("guns")
        if not any(int(v["id"],16)==q and (v["name"] or "").startswith("weaponspec_")
                   and variant_fields.base_name(v) for v in editor._weapon_data_cache["entries"]):
            return None
    return next((v for v in extra(fields,cv.duplicate_stat_keys(fields.stats),q)
                 if v.get("path")==path and v.get("mode")=="weapon_stat"),None)


def linked_totals(editor, edited, identities, explicit, error):
    """Resolve both characters together using the engine's original sum test."""
    import category_views as cv
    from consumption_records import HISTORY_LINKS
    import mission_totals
    fields=cv.StatFields(editor)
    duplicates=cv.duplicate_stat_keys(fields.stats)
    current=fl.Stats(edited)
    result=[]
    for base,q,owner,kind,_ in identities:
        if owner not in (0x25350e5c,0xb3634b85):
            continue
        mission_count = base == mission_totals.BASE and q in mission_totals.SHARED and kind == "int32"
        if (base not in (fl.h("kills"),fl.h("heldduration"),fl.h("numconsumed"))
                and (base, kind) not in HISTORY_LINKS and (base, kind) != (fl.h("numpurchased"), "u32")
                and not mission_count):
            continue
        owners=(fl.h(fl.STORY),0xb3634b85,0x25350e5c)
        if any((base,q,o) in duplicates for o in owners):
            raise error("not_editable","Ambiguous shared totals. Nothing applied.")
        group=[fields.stats.row(base,q,o) for o in owners]
        if not all(r and r["type"]==kind for r in group):
            continue
        if [r["owner"] for r in group]!=[0,1,2]:
            raise error("not_editable","Unknown stat owner layout.")
        total=group[0]
        path=fields.path(fields.root,total["group"],total["row"])
        if path in explicit:
            continue
        fields.stats.set(base,q,current.value(base,q,owner),"Weapon history",owner)
    try:
        _,log=fields.stats.apply()
    except Exception as exc:
        raise error("out_of_range","Check the combined total against the saved limit.") from exc
    for entry in log:
        if entry["what"]=="stat_total":
            path=fields.path(fields.root,entry["group"],entry["row"])
            # The engine logs the same total once per edited owner.
            link=(path,entry["from"],entry["to"])
            if link not in result:
                result.append(link)
    return result
