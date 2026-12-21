"""Named story and character combat counters outside specialized record tables."""
import category_views
import featurelib as fl
import stats_records
import travel_history


OWNERS = {fl.h(fl.STORY): "Total", fl.h("charjason"): "Jason", fl.h("charlucia"): "Lucia"}
METRICS = {
    "kills": "Kills", "shots": "Shots", "hits": "Hits", "headshots": "Headshots",
    "knockouts": "Knockouts", "incapacitations": "Incapacitations", "killsorknockouts": "Kills or knockouts",
    "killsknockoutsorincapacitations": "Kills, knockouts or incapacitations", "deaths": "Deaths",
    "hitsreceived": "Hits received", "explosivedamageshots": "Explosive damage shots",
    "explosivedamagehits": "Explosive damage hits", "streakbest": "Best streak", "hitsmission": "Mission hits",
    "hitspeds": "Hits on characters", "hitspedsvehicles": "Hits on characters and vehicles",
    "meleecounters": "Melee counters", "litonfire": "Targets set on fire", "killspree": "Kill spree",
    "tirespoppedbygunshot": "Tires shot out", "furthestkill": "Farthest kill · raw",
    "selfdamagereceived": "Self-damage received", "damagereceived": "Damage received", "damagedealt": "Damage dealt",
    "timeaimingdownsights": "Time aiming down sights · raw", "timeincombat": "Time in combat · raw",
    "weaponaccuracy": "Weapon accuracy", "weaponswitches": "Weapon switches",
    "purchased": "Purchases", "kitscollected": "Kits collected", "nummods": "Modifications",
}
BASES = {fl.h(base): base for base in METRICS}
TARGETS = {
    0xf7bed7e4: "All targets (people and animals)", 0x064dadad: "Hostile people", 0x95e9da40: "Unidentified kill type",
    "allcriminals": "All criminals", "animal": "Animals", "bird": "Birds", "civilian": "Civilians", "cop": "Police officers",
    "enemy": "Enemies", "fish": "Fish", "flyingbird": "Flying birds", "human": "People", "law": "Law enforcement",
    "military": "Military", "nonenemy": "Non-enemies", "swat": "NOOSE agents", "wildanimal": "Wild animals",
}
METHODS = {
    "armed": "With weapons", "closerange": "Close range", "combatfocus": "Combat Focus", "cover": "In cover",
    "driveby": "Drive-by", "dualwield": "Dual wield", "execution": "Executions", "explosion": "Explosions", "fall": "Falls",
    "fire": "Fire", "freeaim": "Free aim", "frombehind": "From behind", "fromhip": "From the hip",
    "fromrecentpickup": "With a recently picked-up weapon", "gun": "With a gun", "knife": "With a knife",
    "longrange": "Long range", "mediumrange": "Medium range", "melee": "Melee", "mountedped": "Mounted target",
    "nodamagereceived": "Without taking damage", "oneshot": "One shot", "passvehdb": "Drive-by as passenger",
    "runover": "Run over", "shooting": "Shooting", "stealth": "Stealth", "stealthmelee": "Stealth melee",
    "stealthmeleeortakedown": "Stealth melee or takedown", "takedown": "Takedowns", "throwing": "Throwing",
    "train": "Train", "unaware": "Unaware target", "uniqueweapon": "Unique weapon", "vehdb": "Drive-by as driver",
    "vehicleweapon": "Vehicle weapon", "whiledrunk": "While drunk", "withscope": "With a scope",
}
BODY = {"chest": "Chest", "groin": "Groin", "gut": "Gut", "heart": "Heart", "throat": "Throat"}
DEATHS = {
    0: "Total", "animal": "Animals", "combat": "Combat", "drown": "Drowning", "explosion": "Explosions", "fall": "Falling",
    "fire": "Fire", "law": "Law enforcement", "passvehdb": "Drive-by as passenger", "runover": "Traffic",
    "vehdb": "Drive-by as driver", "whilewanted": "While wanted",
}
CLASS = {
    "group_heavy": "Heavy weapons", "group_launcher": "Launchers", "group_melee": "Melee weapons", "group_pistol": "Pistols",
    "group_revolver": "Revolvers", "group_rifle": "Rifles", "group_shotgun": "Shotguns", "group_smg": "Submachine guns",
    "group_sniper": "Sniper rifles", "group_sports": "Sports gear", "group_stungun": "Stun guns", "group_thrown": "Thrown weapons",
    "weaponslot_longarm": "Long arms slot", "weaponslot_melee": "Melee slot", "weaponslot_shortarm": "Sidearms slot",
    "weaponslot_thrown": "Thrown weapons slot", "weaponslot_unarmed": "Unarmed slot",
}
AMMO = {
    "launched_grenade": "Launched grenades", "launched_grenade_smoke": "Launched smoke grenades",
    "launched_homing": "Homing launcher ammo", "launched_rpg": "RPG ammo", "launched_spear": "Launched spears",
    "launched_vehicle_homing": "Vehicle homing ammo", "launched_vehicle_rocket": "Vehicle rockets",
    "launched_vehicle_tank_shell": "Tank shells", "marksman": "Marksman ammo", "mg": "Machine-gun ammo",
    "minigun": "Minigun ammo", "molotov": "Molotovs", "pistol": "Pistol ammo", "pistol_rubber": "Rubber pistol ammo",
    "proximity_mine": "Proximity mines", "revolver": "Revolver ammo", "rifle": "Rifle ammo", "rifle_rubber": "Rubber rifle ammo",
    "shotgun": "Shotgun ammo", "shotgun_bag": "Shotgun bag rounds", "smg": "SMG ammo", "sniper": "Sniper ammo",
    "sniper_non_lethal": "Non-lethal sniper ammo", "special_flare": "Flares", "special_stun": "Stun ammo",
    "sporting": "Sporting ammo", "thrown_bomb": "Thrown bombs", "thrown_flashbang": "Thrown flashbangs",
    "thrown_grenade": "Thrown grenades", "turret": "Turret ammo",
}
GROUPS = ("Overview", "Deaths", "Targets", "Combat methods", "Weapon classes", "Ammunition",
          "Damage", "Streaks", "Combat time", "Weapon totals")
DEATH_TITLES = {"Total": "Total deaths", "While wanted": "Deaths while wanted"}

# Each new entry binds an exact base, qualifier, storage type and supported owner set.
# The unidentified streak records remain separate by their stable saved qualifiers.
_ALL = tuple(OWNERS)
_TOTAL = _ALL[:1]
EXTRA = {(base, 0): (group, "Overall", kind, _ALL) for group, kind, bases in (
    ("Overview", "u32", ("hitsreceived", "hitsmission", "hitspeds", "hitspedsvehicles")),
    ("Overview", "int32", ("explosivedamageshots", "meleecounters")),
    ("Damage", "float", ("furthestkill", "selfdamagereceived")),
    ("Combat time", "int64", ("timeaimingdownsights", "timeincombat")),
) for base in bases}
EXTRA.update({(base, 0): (group, "Overall", kind, _TOTAL) for base, group, kind in (
    ("explosivedamagehits", "Overview", "u32"), ("tirespoppedbygunshot", "Combat methods", "int32"),
    ("damagereceived", "Damage", "float"), ("damagedealt", "Damage", "float"),
)})
EXTRA.update({("hitsreceived", fl.h(q)): ("Weapon classes", label, "u32", _TOTAL)
              for q, label in CLASS.items() if q.startswith("group_")})
EXTRA.update({("explosivedamageshots", fl.h(q)): ("Weapon classes", label, "int32", _TOTAL)
              for q, label in CLASS.items() if q.startswith("weaponslot_")})
EXTRA.update({(base, fl.h(q)): ("Combat methods", METHODS[q], "int32", _TOTAL)
              for base in ("hitspeds", "hitspedsvehicles") for q in ("vehdb", "passvehdb")})
EXTRA.update({("litonfire", fl.h(q)): ("Targets", TARGETS[q], "int32", _TOTAL)
              for q in ("animal", "human", "enemy")})
EXTRA.update({("damagedealt", fl.h(q)): ("Damage", label, "float", _TOTAL)
              for q, label in (("poison", "Poison"), ("bleed", "Bleeding"))})
EXTRA.update({("streakbest", fl.h(q)): ("Streaks", label, "int32", _TOTAL) for q, label in (
    ("hit", "Hits"), ("sameweaponkill", "Kills with the same weapon"), ("headshot", "Headshots"), ("kills", "Kills"),
    ("oneshotkills", "One-shot kills"), (0x835ab535, "Unidentified streak 1"), (0xb224946f, "Unidentified streak 2"),
)})
EXTRA.update({("killspree", fl.h(q)): ("Streaks", label, "int32", _TOTAL)
              for q, label in (("ped", "Characters"), ("player", "Player"), ("cop", "Police officers"))})
EXTRA["explosivedamagehits", fl.h("enemy")] = ("Targets", TARGETS["enemy"], "u32", _TOTAL)
EXTRA["weaponaccuracy", 0] = ("Weapon totals", "Overall", "float", _ALL)
EXTRA["weaponswitches", 0] = ("Weapon totals", "Overall", "u32", _TOTAL)
EXTRA["kitscollected", fl.h("weapon")] = ("Weapon totals", "Weapons", "u8", _TOTAL)
EXTRA["nummods", fl.h("weapon")] = ("Weapon totals", "Weapons", "int32", _TOTAL)
EXTRA.update({("purchased", fl.h(q)): ("Weapon totals", label, "u8", _TOTAL)
              for q, label in CLASS.items() if q.startswith("weaponslot_")})
EXTRA_BASES = {base for base, _ in EXTRA}


def _named(mapping):
    return {fl.h(key): label for key, label in mapping.items()}


QUALIFIERS = {}
for _group, _labels in (("Targets", TARGETS), ("Combat methods", METHODS), ("Combat methods", BODY),
                        ("Weapon classes", CLASS), ("Ammunition", {f"ammo_{key}": label for key, label in AMMO.items()})):
    QUALIFIERS.update({key: (_group, value) for key, value in _named(_labels).items()})
DEATH_BY_HASH = _named(DEATHS)
BODY_HITS = {0, *map(fl.h, BODY)}


def _record(base, qualifier):
    if base in EXTRA_BASES:
        entry = EXTRA.get((base, qualifier))
        return entry[:2] if entry else None
    if base == "deaths":
        return ("Deaths", DEATH_BY_HASH[qualifier]) if qualifier in DEATH_BY_HASH else None
    if qualifier == 0:
        return "Overview", "Overall"
    return QUALIFIERS.get(qualifier)


def _label(base, category):
    if base == "deaths":
        return DEATH_TITLES.get(category, f"Deaths by {category.lower()}")
    return f"{METRICS[base]} · {category}"


def _cell(fields, duplicates, base, qualifier, owner, record):
    group, category = record
    extra = EXTRA.get((base, qualifier))
    if extra:
        _, _, kind, owners = extra
        if owner not in owners:
            return None
    else:
        kind = "u32" if base == "hits" and qualifier in BODY_HITS else "int32"
    cell = category_views.game_stat(fields, owner, duplicates, OWNERS[owner], base, kind, qualifier)
    value = cell["value"]
    maximum = 255 if kind == "u8" else fl.savedit.TYPE_RANGE[kind][1]
    if type(value) is not (float if kind == "float" else int) or not 0 <= value <= maximum:
        return None
    if kind == "float":
        text = travel_history.distance_text(value)
        if float(text) != value:
            return None
        cell["value"] = text
    elif kind == "int64":
        cell.update(value=str(value), hint="Raw saved time. Its unit has not been verified.")
    if base == "deaths" and qualifier == 0:
        cell["deathTotal"] = True
    return dict(cell, mode="combat_stat", combatGroup=group, recordName=_label(base, category))


def rows(editor, include_death_history=False):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = category_views.StatFields(editor)
    duplicates = category_views.duplicate_stat_keys(fields.stats)
    found = []
    for base_hash, qualifier in {(b, q) for b, q, o in fields.stats.where if b in BASES and o in OWNERS}:
        base = BASES[base_hash]
        record = _record(base, qualifier)
        if record is None:
            continue
        values = [cell for owner in OWNERS if (cell := _cell(fields, duplicates, base, qualifier, owner, record)) is not None]
        if values:
            group, category = record
            row = dict(label=_label(base, category), description="", sectionName="Combat",
                       editGroup=group, tab="combat", values=values)
            if base == "deaths":
                row["searchAliases"] = f"Deaths · {category} {category} deaths"
                row["deathTotal"] = qualifier == 0
            found.append(row)
    if include_death_history:
        related = stats_records.rows(fields.stats, duplicates, fields.root, fields.path, fl.h, set(),
                                     specs=stats_records.DEATH_RECORDS)
        for row in related:
            row.update(editGroup="Deaths", tab="combat", sectionName="Combat", searchAliases="deaths")
        found.extend(related)
    return sorted(found, key=lambda row: (GROUPS.index(row["editGroup"]), not row.get("deathTotal"), row["label"].casefold()))


def control(editor, path):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return None
    fields = category_views.StatFields(editor)
    parts = path.split("/")
    if len(parts) not in (6, 7) or not parts[-1].isdigit():
        return None
    group = fields.stats.groups.get(parts[3])
    index = int(parts[-1])
    if group is None or index >= len(group["value"]):
        return None
    base = BASES.get(fields.stats.tables["base"][group["base"][index]])
    qualifier = fields.stats.tables["qual"][group["qual"][index]]
    owner = fields.stats.tables["owner"][group["owner"][index]]
    if not base or owner not in OWNERS or (record := _record(base, qualifier)) is None:
        return None
    cell = _cell(fields, category_views.duplicate_stat_keys(fields.stats), base, qualifier, owner, record)
    return cell if cell and cell.get("path") == path else None
