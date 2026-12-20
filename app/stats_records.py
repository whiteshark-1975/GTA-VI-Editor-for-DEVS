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
    ("Session", "Playing time in seconds", "totalplayinggametimesec", 0, "int64", "s"),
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


def rows(stats, duplicates, root, stat_path, stat_hash, existing):
    """Return only verified saved fields that the curated dossier did not list."""
    records = []
    for group, label, base, qualifier, storage, unit in RECORDS:
        fields = []
        base_hash, qual_hash = stat_hash(base), stat_hash(qualifier) if qualifier else 0
        for owner_label, owner in OWNERS:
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
            key = f"{base}_{qualifier}" if qualifier else base
            records.append(dict(label=label, description=group, statGroup=group, kind="Stat",
                                sectionName="Stats", key=key, values=fields))
    return records
