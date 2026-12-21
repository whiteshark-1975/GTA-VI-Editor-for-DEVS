"""Independent saved records shown in Stats > All Stats."""

MODE = "stats_record"
OWNERS = (("Total", "story000"), ("Lucia", "charlucia"), ("Jason", "charjason"))

# Names and qualifiers are from the parsed Stats name tables. The save must
# also contain exactly one row of the given storage type for that identity.
RECORDS = (
    ("Session", "Manual saves", "manualsaved", 0, "int32", "count"),
    ("Session", "Autosaves", "autosaved", 0, "int32", "count"),
    ("Session", "Times reloaded", "timesreloaded", 0, "u32", "count"),
    ("Session", "Longest play time", "longestplayingtimems", 0, "int64", "ms"),
    ("Session", "First-person camera time", "firstpersoncamtimems", 0, "int64", "ms"),
    ("Session", "Third-person camera time", "thirdpersoncamtimems", 0, "int64", "ms"),
    ("Session", "Recorded in-game time (seconds)", "totalplayinggametimesec", 0, "int64", "s"),
    ("Recovery", "Cash recovered from stash bags", "lifetimemoneyrecovered", "stashbag", "int64", "money"),
    ("Recovery", "Stash-bag items recovered", "numitemsrecovered", "stashbag", "u32", "count"),
    ("Recovery", "Stash-bag items lost", "numitemslost", "stashbag", "u32", "count"),
    ("Recovery", "Stash-bag items impounded", "numitemsimpounded", "stashbag", "u32", "count"),
    ("Other activity", "Time holding hands with partner", "totalplayingtimems", "partnerhandholding", "int64", "ms"),
    ("Other activity", "Positive temperament events", "numpositivetemperamentevents", 0, "u32", "count"),
    ("Other activity", "Negative temperament events", "numnegativetemperamentevents", 0, "u32", "count"),
    ("Other activity", "Rampages", "numrampages", 0, "u32", "count"),
    ("Other activity", "Plane landings", "planelandings", 0, "int32", "count"),
    ("Other activity", "Near misses", "nearmisses", 0, "int32", "count"),
    ("Other activity", "Large accidents", "largeaccidents", 0, "int32", "count"),
    ("Other activity", "Free falls survived", "survivedfreefalls", 0, "int32", "count"),
    ("Other activity", "Special ability activations", "specialabilityactivenum", 0, "int32", "count"),
    ("Other activity", "Special ability deactivations", "specialabilitydeactivenum", 0, "int32", "count"),
    *(("Pickups", label, "numpickedup", qualifier, "int32", "count") for qualifier, label in (
        ("ammo", "Ammo pickups"), ("money", "Cash pickups"), ("specialability", "Special ability pickups"),
        ("health", "Health pickups"), ("weapon", "Weapon pickups"), ("armour", "Armour pickups"),
        ("robbed_satchel_item", "Stolen satchel item pickups"),
    )),
    *(("Looting", label, "looted", qualifier, "int32", "count") for qualifier, label in (
        ("humans", "People looted"), ("enemies", "Enemies looted"), ("objects", "Objects looted"),
        ("cash", "Cash loot records"), ("wallet", "Wallets looted"), ("trunks", "Trunks looted"),
        ("secretly", "Undetected looting"),
    )),
)


TOTAL = OWNERS[:1]
PERSONAL = OWNERS[1:]
EXTRA_RECORDS = (
    ("Session", "Times cheated", "timescheated", 0, "int32", "count", TOTAL),
    ("Partner activity", "Free-roam time with partner", "totalplayingtimems", 0, "int64", "ms",
     (("Total", "withpartnerfreeroam"),), "withpartnerfreeroam"),
    ("Partner activity", "Time with partner", "totalplayingtimems", 0, "int64", "ms",
     (("Total", "withpartner"),), "withpartner"),
    ("Partner activity", "Meditations with partner", "totalmeditations", 0, "u32", "count",
     (("Total", "withpartner"),), "withpartner"),
    ("Mission history", "Tasks completed", "taskscompleted", 0, "int32", "count", PERSONAL),
    ("Mission history", "Deaths during missions", "diedinmission", 0, "int32", "count", TOTAL),
    ("Mission history", "Secrets completed", "secretscompleted", 0, "u32", "count", TOTAL),
    ("Mission history", "Puzzles completed", "puzzlescompleted", 0, "u32", "count", TOTAL),
    ("Property and clothing", "Outfits stolen", "stolen", "outfits", "int32", "count", TOTAL),
    ("Property and clothing", "Properties owned", "propertiesowned", 0, "int32", "count", TOTAL),
    *(("Heat and recognition", f"Recognition lost · {label}", "recognitionlost", qualifier,
       "int32", "count", TOTAL) for qualifier, label in (
        ("all", "All"), ("partner", "Partner"), ("clothing", "Clothing"),
        ("appearance", "Appearance"), ("vehicle", "Vehicle"),
    )),
    ("Heat and recognition", "Times heat cleared", "heatcleared", 0, "int32", "count", TOTAL),
    ("Combat history", "CCTV cameras destroyed", "destroyed", "cctv", "u32", "count", TOTAL),
    ("Combat history", "Windows broken", "windowsbroken", 0, "int32", "count", TOTAL),
    *(("Combat history", f"Dismembered · {label}", "dismembered", qualifier, "int32", "count", TOTAL)
      for qualifier, label in (("arms", "Arms"), ("heads", "Heads"), ("hands", "Hands"), ("legs", "Legs"))),
    ("Combat history", "Throws", "throws", 0, "int32", "count", OWNERS),
    ("Combat history", "Misses", "misses", 0, "int32", "count", OWNERS),
    ("Combat history", "Suicides", "suicides", 0, "int32", "count", OWNERS),
    *(("Stunt history", f"Parachute deployments · {color.title()}", "parachutedeployed", color,
       "int32", "count", TOTAL) for color in ("black", "blue", "orange", "yellow", "red")),
    ("Stunt history", "Drawbridge jumps", "drawbridgejump", 0, "int32", "count", TOTAL),
    ("Stunt history", "Most spins in one jump", "mostspinsinonejump", 0, "int32", "count", TOTAL),
    ("Stunt history", "Most flips in one jump", "mostflipsinonejump", 0, "int32", "count", TOTAL),
)
DEATH_RECORDS = tuple(spec for spec in EXTRA_RECORDS if spec[2] in ("diedinmission", "suicides"))


def rows(stats, duplicates, root, stat_path, stat_hash, existing, specs=None):
    """Return only verified saved fields that the curated dossier did not list."""
    records = []
    if specs is None:
        specs = (*((*spec, OWNERS) for spec in RECORDS), *EXTRA_RECORDS)
    for group, label, base, qualifier, storage, unit, owners, *scope in specs:
        fields = []
        base_hash, qual_hash = stat_hash(base), stat_hash(qualifier) if qualifier else 0
        for owner_label, owner in owners:
            identity = (base_hash, qual_hash, stat_hash(owner))
            record = stats.row(*identity)
            if identity in duplicates or record is None or record["type"] != storage:
                continue
            value = record["value"]
            hi = {"u32": 2**32-1, "int32": 2**31-1, "int64": 2**63-1}[storage]
            if type(value) is not int or not 0 <= value <= hi:
                continue
            path = stat_path(root, record["group"], record["row"])
            if path in existing:
                continue
            existing.add(path)
            saved = str(value) if storage == "int64" else value
            fields.append(dict(path=path, sourcePath=path, section="0635cbd9", label=owner_label, owner=owner_label,
                               value=saved, expected=[*identity, storage, saved], mode=MODE,
                               type="integer", gameType=storage, unit=unit, recordName=label))
        if fields:
            key = "_".join(str(part) for part in (base, qualifier, *scope) if part)
            records.append(dict(label=label, description=group, statGroup=group, kind="Stat",
                                sectionName="Stats", key=key, values=fields))
    return records
