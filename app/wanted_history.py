"""Saved wanted-level history, independent of the current wanted state."""
import category_views
import featurelib as fl


OWNERS = {fl.h(fl.STORY): "Total", fl.h("charjason"): "Jason", fl.h("charlucia"): "Lucia"}
LEVELS = {fl.h("any"): "Any level", **{fl.h(f"level{n}"): f"{n} star" + ("s" if n != 1 else "") for n in range(1, 7)}}
METRICS = {
    fl.h("reachedwantedlevel"): ("Reached", "int32"),
    fl.h("evadedwantedlevel"): ("Evaded", "int32"),
    fl.h("diedorbustedwantedlevel"): ("Died or busted", "int32"),
    fl.h("timeinwantedlevel"): ("Time wanted", "int64"),
    fl.h("longesttimeinwantedlevel"): ("Longest time wanted", "int64"),
}
ANY_LABELS = {fl.h("reachedwantedlevel"): "Stars gained", fl.h("evadedwantedlevel"): "Stars lost"}
CRIME_BASE = fl.h("crimecountlifetime")
CRIMES = {fl.h(key): label for key, label in (
    ("accomplice", "Accomplice"),
    ("assault", "Assault"),
    ("assaultanimal", "Assault on an animal"),
    ("assaultlaw", "Assault on law enforcement"),
    ("assaultlivestock", "Assault on livestock"),
    ("atmrobbery", "ATM robbery"),
    ("attemptedmurder", "Attempted murder"),
    ("attemptedmurderlaw", "Attempted murder of law enforcement"),
    ("bankrobbery", "Bank robbery"),
    ("burglary", "Burglary"),
    ("dangerousdriving", "Dangerous driving"),
    ("drugabuse", "Drug abuse"),
    ("explosion", "Explosion"),
    ("failuretocomply", "Failure to comply"),
    ("graverobbery", "Grave robbery"),
    ("hitandrun", "Hit and run"),
    ("thefthorse", "Horse theft"),
    ("intimidation", "Intimidation"),
    ("jailbreak", "Jailbreak"),
    ("kidnapping", "Kidnapping"),
    ("kidnappinglaw", "Kidnapping of law enforcement"),
    ("theftlivestock", "Livestock theft"),
    ("looting", "Looting"),
    ("murder", "Murder"),
    ("murderanimal", "Murder of an animal"),
    ("murderlaw", "Murder of law enforcement"),
    ("murderlivestock", "Murder of livestock"),
    ("partnerdecoy", "Partner decoy"),
    ("rampage", "Rampage"),
    ("rampagelaw", "Rampage against law enforcement"),
    ("resistarrest", "Resisting arrest"),
    ("robbery", "Robbery"),
    ("stolengoods", "Stolen goods"),
    ("theft", "Theft"),
    ("threaten", "Threatening"),
    ("threatenlaw", "Threatening law enforcement"),
    ("totalreported", "Total reported"),
    ("trainrobbery", "Train robbery"),
    ("trespass", "Trespassing"),
    ("unarmedassault", "Unarmed assault"),
    ("unarmedassaultlaw", "Unarmed assault on law enforcement"),
    ("unpaidtoll", "Unpaid toll"),
    ("vandalism", "Vandalism"),
    ("vandalismlaw", "Vandalism against law enforcement"),
    ("vaultrobbery", "Vault robbery"),
    ("vehicledestruction", "Vehicle destruction"),
    ("vehicledestructionlaw", "Destruction of a law enforcement vehicle"),
    ("theftvehicle", "Vehicle theft"),
    ("vandalismvehicle", "Vehicle vandalism"),
    ("vandalismvehiclelaw", "Vandalism of a law enforcement vehicle"),
    ("weaponpossession", "Weapon possession"),
)}


def _label(base, qualifier):
    if base == CRIME_BASE:
        return f"Crime · {CRIMES[qualifier]}"
    metric = ANY_LABELS.get(base, METRICS[base][0]) if qualifier == fl.h("any") else METRICS[base][0]
    return f"{LEVELS[qualifier]} · {metric}"


def _control(fields, duplicates, base, qualifier, owner):
    if owner not in OWNERS:
        return None
    if base == CRIME_BASE and qualifier in CRIMES:
        kind = "int32"
    elif base in METRICS and qualifier in LEVELS:
        kind = METRICS[base][1]
    else:
        return None
    item = category_views.game_stat(fields, owner, duplicates, OWNERS[owner], base, kind, qualifier)
    value = item["value"]
    if type(value) is not int or not 0 <= value <= fl.savedit.TYPE_RANGE[kind][1]:
        return None
    item.update(mode="wanted_stat", recordName=_label(base, qualifier))
    if kind == "int64":
        item.update(value=str(value), unit="ms", trialTime=True)
    return item


def rows(editor):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = category_views.StatFields(editor)
    duplicates = category_views.duplicate_stat_keys(fields.stats)
    rows = []
    for level in LEVELS:
        for base in METRICS:
            values = [item for owner in OWNERS if (item := _control(fields, duplicates, base, level, owner)) is not None]
            if values:
                rows.append(dict(label=_label(base, level), description="", wantedLevel=LEVELS[level],
                                 sectionName="Wanted history", values=values))
    for qualifier in CRIMES:
        values = [item for owner in OWNERS if (item := _control(fields, duplicates, CRIME_BASE, qualifier, owner)) is not None]
        if values:
            rows.append(dict(label=_label(CRIME_BASE, qualifier), description="", lifetimeCrime=True,
                             sectionName="Wanted history", values=values))
    return rows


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
    base = fields.stats.tables["base"][group["base"][index]]
    qualifier = fields.stats.tables["qual"][group["qual"][index]]
    owner = fields.stats.tables["owner"][group["owner"][index]]
    item = _control(fields, category_views.duplicate_stat_keys(fields.stats), base, qualifier, owner)
    return item if item and item["path"] == path else None
