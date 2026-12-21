"""Per-hideout save counters and linked key loot, independent of inventory."""
import json
import math
import re
from pathlib import Path

import featurelib as fl
import gangs
import checklist
import savedit

from gangloot import INFERRED, SITE_TASKS, TASKS
from gang_task_names import TASK_NAMES

# Display names from the in-game PROG_WEAPONS_UNIQUE entries and PowerPyx's
# All Weapon Variants Locations. The slot label alone is shared across sites.
# owner -> (loot key, independently named task if known, English variant)
SITE_VARIANTS = {
    "2e7a0f25": (0x111243ee, "2c63ad9b", "Kingfishers W-22 Small Game Rifle"),
    "4b3cabc3": (0x15c91700, "912d0830", "Chronic Vatra SMG"),
    "96c8a5c5": (0x15c91700, "7ed5927c", "Kingfishers Akulus Revolver"),
    "0043448f": (0x15c91700, "fc0ea58f", "Kingfishers Laird 350 Sniper Rifle"),
    "ab25ee93": (0x15c91700, "66a977f4", "Gutterball Moreland 850 Shotgun"),
    "3953cce8": (0x15c91700, "85d285ac", "Kolt & Associates Vatra SMG"),
    "d07a0139": (0x15c91700, "dcda97ab", "Scrapper VF5C SMG"),
    "56e1500e": (0x15c91700, "5dfd7334", "Clunker 556 Assault Rifle"),
    "4a01380e": (0x15c91700, "db2d5ebc", "Kolt & Associates 556 Assault Rifle"),
    "8e304ce4": (0x15c91700, "b501d98d", "Marabunta Grande KZ-59 Assault Rifle"),
    "dfbba237": (0x15c91700, "71d605d5", "La Polilla Negra KZ-59 Assault Rifle"),
    "70e97b95": (0x15c91700, "5502d13d", "La Polilla Negra VF-G1 Assault Rifle"),
    "43cbea22": (0x15c91700, "9a2ee7ae", "Throttler Verro Shotgun"),
    "06f093e8": (0x15c91700, "567a9cff", "Ride Free H&L .38 Revolver"),
    "7bdf2ca6": (0xe5b9646b, "b8609005", "Final Chapter KVGA-12 Shotgun"),
    "67370147": (0x15c91700, "4254b57f", "Chromium W-10 SMG"),
    "0199cf00": (0x15c91700, "49d5264c", "San4San KZ-59 Assault Rifle"),
    "0c5eab74": (0x15c91700, "5c831684", "San4San Gorse 425 Shotgun"),
    "cbc14f15": (0x15c91700, "256fa9a7", "PTT Youngin$ K17 Pistol"),
    "f7cab3c1": (0x883fe265, "6bf73a3c", "The Guardian ES18 Pistol"),
    "2163727e": (0x15c91700, "d4b7311b", "Guardia Brothers FRA Assault Rifle"),
    "ae6567c4": (0x15c91700, "b8209999", "Guardia Brothers VF5 SMG"),
    "c41c3def": (0x15c91700, "8dfb441e", "Quarter Mile ES9 Pistol"),
    "865ff13b": (0x15c91700, "ecae35b5", "Zodiac Nipper .38 Pistol"),
}

BONUS = "4f0275f5"
# A shared label can mean a different collectible at every hideout.
# Index the two independent save records separately, never by row position.
REWARDS = [(owner, *entry) for owner, entry in SITE_VARIANTS.items()] + [
    ("56e1500e", 0x214f74f7, "971d3f2f", "Vapid Smuggler Caracara"),
    ("3953cce8", 0x06986915, "2f0e50fc", "Vapid Truth & Justice Caracara"),
    ("ab25ee93", 0x6a3946ae, "60f39af5", "Crowex Octane 'Orca'"),
    ("d07a0139", 0x06986915, "33e00671", "Vapid Firebug Dominator"),
    ("8e304ce4", 0x06986915, "43e307ae", "Albany Teniente Manana"),
    ("dfbba237", 0x0368ccbe, "c38d3ae8", "Crowex Octane 'Elite'"),
    ("70e97b95", 0x06986915, "c9248bd0", "Canis Black Moth Kamacho"),
    ("70e97b95", 0x415c4713, "66d15863", "B&G Ark Royal Quantum"),
    ("06f093e8", 0x06986915, "18a56d89", "LCC Monarch Avarus"),
    ("43cbea22", 0xf9b9ccb4, "bc4421b1", "Western Searing Zombie Bobber"),
    ("0199cf00", 0x06986915, "b9c83813", "Declasse Pink Gin Tulip"),
    ("67370147", 0x06986915, "b9aac54d", "Pegassi Charred Toros"),
    ("cbc14f15", 0xb92fdddb, "a2ada323", "Novak Laurent Argonaut"),
    ("889f3695", 0xee789964, "9b0f3f41", "B&G Ark Royal Ashore"),
    ("2163727e", 0x06986915, "6faf639b", "Benefactor Nightlight Schafter"),
    ("2163727e", 0xb0f0574a, "a70aa36e", "Crowex Ambassador"),
    ("ae6567c4", 0xcf04c5b9, "ec93eedb", "B&G Ark Royal Ashore"),
    ("f7cab3c1", 0x06986915, "73bf0bf3", "Dundreary Cherry Bomb Chino"),
    ("c41c3def", 0x06986915, "e920dfde", "Progen Purple Drank Emerus"),
    ("28173bc2", 0x06986915, "8d4c3fc8", "Imponte Bloodbath Phoenix"),
    (BONUS, 0x154f6315, "a1cf7c6b", "Large safe"),
    (BONUS, 0x15c91700, "abfe8ae6", "Eris Fresh DSG SMG"),
    (BONUS, 0x06986915, "795fcf5f", "Maibatsu Tropical Manchez"),
]
LOOT_LABELS = {(owner, key): name for owner, key, _, name in REWARDS}
TASK_LABELS = {(owner, tid): name for owner, _, tid, name in REWARDS if tid}
PHOTOS = json.loads(Path(__file__).with_name("gang-photos.json").read_text(encoding="utf8"))
LOOT_TASKS = {(int(owner, 16), key): tid for owner, key, tid, _ in REWARDS if tid}
LOOT_TASKS.update(SITE_TASKS)


def decorate_loot(owner, loot, tasks):
    """Use known task IDs, never the positions of two independently ordered lists."""
    for slot in loot:
        name = slot["name"]
        photo = PHOTOS["items"].get(owner + "/" + name) or PHOTOS["items"].get(name)
        if photo:
            slot["kind"], slot["photo"] = photo
        elif "safe" in name.lower().split():
            slot.update(kind="Safe", photo="/photos/safe.svg")
        task = LOOT_TASKS.get((int(owner, 16), int(slot["key"]) & fl.M32))
        if task:
            slot["taskPath"] = f"/gang/{owner}/{task}/progress"
    # Only group a single safe with a single safe task. Multiple safes keep
    # independent labels and controls, even when only one slot is present.
    safes = [slot for slot in loot if slot.get("kind") == "Safe"]
    safe_tasks = [v for task in tasks if "safe" in task["label"].lower().split()
                  for v in task["values"] if v["label"] == "Progress"]
    if len(safes) == len(safe_tasks) == 1 and owner not in {
            "4058221e", "2c2805fa", "56e1500e", "96c8a5c5"}:
        safes[0].setdefault("taskPath", safe_tasks[0]["path"])


def visible(loc):
    return loc["counted"] or (loc["id"] == BONUS and bool(loc["enterprise"]))

ENTERPRISES = fl.hexid(gangs.SEC_ENTERPRISES)
TASK_COLUMNS = {"progress": (gangs.K_TASK_PROGRESS, int), "resolved": (gangs.K_TASK_RESOLVED, bool)}

SECTION = "0635cbd9"
DISCOVERY_MODE = "gang_discovered"
DISCOVERY_BASE = "ganglocationdiscovered"
LABELS = {"goodsStolen": "Operation goods stolen", "encounters": "Encounters", "membersKilled": "Members killed"}
TOTAL_LABELS = {"discovered": "Hideouts discovered", "cleared": "Hideouts cleared", "hits": "Successful hits",
                "uniqueHits": "Unique hideouts hit", "itemsFound": "Key loot found"}
HEADER_LABELS = LABELS | TOTAL_LABELS
GANG_TOTAL_BASES = dict(gangs.PER_GANG)
PARTNER_OWNER = "withpartner"
PARTNER_LABEL = "All gangs · With partner"
NAMES = {key: name for key, _, name, _ in gangs.GANGS}
QUAL = {key: q for key, q, _, _ in gangs.GANGS}


# The engine iterates qualifiers by hash, not by the numbered task slot.
SLOT_KEYS = tuple(fl.h(f"enterprisetaskslot{i}") for i in range(1, 5))
SLOT_ITEM_PATH = re.compile(r"/gang/([0-9a-f]{8})/slot/([1-4])/item")
STILT_ID = "0cd52291"
STILT_TAB = "kingfishers"
STILT_LABEL = "Kingfishers Stilt House"
STILT_TAKEN_PATH = re.compile(rf"/gang/({STILT_ID})/slot/([1-4])/taken")
SAVED_OPERATION_SCALARS = {
    "discovered": ("ganglocationdiscovered", "bool", "Saved discovered flag"),
    "cleared": ("ganglocationcleared", "bool", "Saved cleared flag"),
    "hits": ("successfulhits", "int32", "Successful hits"),
    "itemsFound": ("uniqueitemsfound", "int32", "Key loot found"),
}

STILT_SCALARS = SAVED_OPERATION_SCALARS

def field(label, key, value, kind="integer", **more):
    item = dict(label=label, value=value, type=kind, **more)
    if value is None:
        item.update(value="Unavailable", readOnly=True, type="string")
    else:
        item.update(section=SECTION, mode="gang", path="/gang/" + key)
    return item


def loot_name(owner, key, slot):
    task = SITE_TASKS.get((owner, key))
    known = TASKS[fl.hexid(owner)][task]["label"] if task else gangs.ITEM_LABELS.get(key)
    known = LOOT_LABELS.get((fl.hexid(owner), key), known)
    inferred = INFERRED.get((owner, key)) if not known else None
    return known or inferred or f"Unidentified loot {slot}", bool(inferred)


def slots(stats, owner, duplicates=None, *, require_complete=False):
    if duplicates is None:
        from category_views import duplicate_stat_keys
        duplicates = duplicate_stat_keys(stats)
    result = []
    for i in range(1, len(SLOT_KEYS) + 1):
        pair = slot_pair(stats, duplicates, owner, i)
        if not pair:
            if require_complete:
                return None
            continue
        key, taken = (record["value"] for record in pair)
        if key:
            name, inferred = loot_name(owner, key, i)
            result.append(dict(slot=i, key=str(key), taken=taken, inferred=inferred, name=name))
    return result


def snapshot(location, loot):
    return {"count": location["itemsFound"], "slots": [[x["slot"], x["key"], x["taken"]] for x in loot]}


def task_labels(save):
    """Match tasks by hideout and ID. Never zip the task list with the Taken slots."""
    records = fl.payload(save.text(gangs.SEC_ENTERPRISES), gangs.SEC_ENTERPRISES)[gangs.K_DATA]
    result = {}
    for entry in records:
        owner = fl.hexid(entry[gangs.K_ID])
        if owner in TASKS:
            ids = {fl.hexid(t[gangs.K_ID]) for t in entry.get(gangs.K_TASKS) or []}
            result[owner] = [item["label"] for key, item in TASKS[owner].items() if key in ids]
    return result


def task_rows(save):
    rows = {}
    for rec in fl.payload(save.text(gangs.SEC_ENTERPRISES), gangs.SEC_ENTERPRISES)[gangs.K_DATA]:
        owner = fl.hexid(rec[gangs.K_ID])
        for i, task in enumerate(rec.get(gangs.K_TASKS) or [], 1):
            tid = fl.hexid(task[gangs.K_ID])
            name = TASKS.get(owner, {}).get(tid, {}).get("label") or TASK_NAMES.get(tid)
            name = TASK_LABELS.get((owner, tid), name)
            values = []
            for key, (member, kind) in TASK_COLUMNS.items():
                if type(task.get(member)) is kind:
                    values.append(dict(label=key.title(), value=task[member], section=ENTERPRISES,
                                       mode="gang", path=f"/gang/{owner}/{tid}/{key}",
                                       type="boolean" if kind is bool else "integer"))
            if values:
                rows.setdefault(owner, []).append(dict(label=name or f"Unidentified task {i}", values=values))
    return rows


def hideout_control(loc, loot, tasks):
    owner = loc["id"]
    progress = {v["path"].split("/")[3]: v["value"] for t in tasks
                for v in t["values"] if v["label"] == "Progress"}
    rec = loc["enterprise"]
    enabled = bool(rec and loc["discovered"] and loc["inSync"] and loc["mapFlags"]
                   and (loc["cleared"] or loc["canClear"] or loc["clearWhy"] == "items_left"
                        or owner == BONUS) and loc["itemsFound"] is not None
                   and len(progress) == len(tasks) and all(n in (0, 1) for n in progress.values()))
    expected = dict(snapshot(loc, loot), cleared=loc["cleared"], progress=progress,
                    status=rec["status"] if rec else None, map=loc["mapFlags"])
    return dict(section=SECTION, mode="gang", path=f"/gang/{owner}/hideout",
                label="Cleared", type="boolean", value=loc["cleared"], expected=expected,
                readOnly=not enabled)


def clearance_issue(report):
    # This counter includes bonus operations, unlike the 39-site checklist.
    flags = [loc["cleared"] for loc in report["locations"] if loc["gang"]]
    saved = report["allGangs"]["cleared"]
    if not flags or any(type(v) is not bool for v in flags) or type(saved) is not int:
        return "All gangs · cleared count unavailable"
    if saved != sum(flags):
        return f"All gangs · saved {saved} cleared, counted {sum(flags)} including bonus records"
    return ""


def source_path(root, saved):
    group = saved["group"]
    nested = "$data/" if isinstance(root[group][savedit.K_VAL], dict) else ""
    return f"/{fl.CODE}/{fl.key(fl.STATS)}/{group}/{savedit.K_VAL}/{nested}{saved['row']}"


def slot_pair(stats, duplicates, owner, slot):
    qualifier = SLOT_KEYS[slot - 1]
    key_base, taken_base = gangs.B_SLOT_ITEM, gangs.B_SLOT_TAKEN
    if any((base, qualifier, owner) in duplicates for base in (key_base, taken_base)):
        return None
    item = stats.row(key_base, qualifier, owner)
    taken = stats.row(taken_base, qualifier, owner)
    if (item and item["type"] == "u32" and type(item["value"]) is int and 0 <= item["value"] <= fl.M32
            and taken and taken["type"] == "bool" and type(taken["value"]) is bool):
        return item, taken
    return None


def slot_records(stats, duplicates, root, unique_stats, loc):
    ident = loc["id"]
    owner = int(ident, 16)
    record_name = loc["mapName"] or loc["label"]
    records = []
    for slot in range(1, len(SLOT_KEYS) + 1):
        pair = slot_pair(stats, duplicates, owner, slot) if unique_stats else None
        path = f"{ident}/slot/{slot}/item"
        if not pair:
            records.append(dict(slot=slot, name="Unavailable", taken=None, inferred=False,
                                item=field("Item key", path, None)))
            continue
        saved, flag = pair
        key, taken = saved["value"], flag["value"]
        name, inferred = loot_name(owner, key, slot) if key else ("Empty", False)
        item = field("Item key", path, key, gameType="u32", expected=[ident, slot, key, taken],
                     sourcePath=source_path(root, saved), recordName=f"{record_name} · Slot {slot}",
                     readOnly=taken)
        if taken:
            item["hint"] = "Uncheck Taken and apply that change before editing this item key."
        records.append(dict(slot=slot, name=name, taken=taken, inferred=inferred, item=item))
    return records


def verified_total(stats, duplicates, base, qualifier, kind="int32", *, owner=gangs.STORY):
    if (fl.h(base), fl.h(qualifier), fl.h(owner)) in duplicates:
        return None
    saved = stats.row(base, qualifier, owner)
    if not saved or saved["type"] != kind:
        return None
    amount = saved["value"]
    if kind == "bool" and type(amount) is bool:
        return saved
    if kind == "int32" and type(amount) is int and 0 <= amount <= savedit.TYPE_RANGE[kind][1]:
        return saved
    if kind == "float" and type(amount) is float and math.isfinite(amount):
        return saved
    return None


def verified_clearance_progress(stats, duplicates):
    return (verified_total(stats, duplicates, *checklist.OVERALL, "float") is not None and
            all(verified_total(stats, duplicates, checklist.TP, line["qual"], "float")
                for line in checklist.LINES))


def counters_ready(stats, duplicates, tab, base):
    return all(verified_total(stats, duplicates, base, qualifier)
               for qualifier in (QUAL[tab], gangs.ALL))


def header_field(stats, duplicates, root, unique_stats, tab, key, label):
    base = GANG_TOTAL_BASES[key]
    saved = verified_total(stats, duplicates, base, QUAL[tab]) if unique_stats else None
    ready = saved and verified_total(stats, duplicates, base, gangs.ALL)
    if ready and key == "cleared":
        ready = verified_clearance_progress(stats, duplicates)
    item = field(label, f"{tab}/{key}", saved["value"] if ready else None,
                 unit="money" if key == "goodsStolen" else None, recordName=NAMES[tab])
    if ready:
        item.update(sourcePath=source_path(root, saved), expected=saved["value"])
    return item


def partner_field(stats, duplicates, root, unique_stats, key, label):
    base = GANG_TOTAL_BASES[key]
    saved = verified_total(stats, duplicates, base, gangs.ALL, owner=PARTNER_OWNER) if unique_stats else None
    if saved and saved["owner"] in (0, 1, 2):
        saved = None
    item = field(label, f"partner/{key}", saved["value"] if saved else None,
                 unit="money" if key == "goodsStolen" else None, recordName=PARTNER_LABEL)
    if saved:
        item.update(sourcePath=source_path(root, saved), expected=saved["value"], gameType="int32",
                    hint="Saved partner total. Gang totals, hideouts and checklist progress are separate.")
    return item


def extra_totals(stats, duplicates, root, unique_stats):
    totals = []
    for key, label in HEADER_LABELS.items():
        saved = verified_total(stats, duplicates, GANG_TOTAL_BASES[key], gangs.ALL) if unique_stats else None
        amount = saved["value"] if saved else None
        if key == "cleared":
            item = dict(label=label, recordName="All gangs", type="integer", value=amount, readOnly=True,
                        hint="The overall cleared counter is editable in Stats → Completion.")
            if amount is None:
                item.update(type="string", value="Unavailable")
        else:
            item = field(label, f"all/{key}", amount, recordName="All gangs", gameType="int32",
                         unit="money" if key == "goodsStolen" else None, expected=amount)
        if saved:
            item["sourcePath"] = source_path(root, saved)
        totals.append(item)
    return totals


def saved_operation_fields(stats, duplicates, root, ident, label, description, prefix, section, mode):
    owner = int(ident, 16)

    def operation_field(name, path, value, game_type, record_name):
        item = field(name, "", value, "boolean" if game_type == "bool" else "integer",
                     recordName=record_name, gameType=game_type)
        if value is not None:
            item.update(section=section, mode=mode, path=f"{prefix}/{path}")
        return item

    values = []
    for key, (base, kind, name) in SAVED_OPERATION_SCALARS.items():
        saved = verified_total(stats, duplicates, base, 0, kind, owner=owner) if stats is not None else None
        value = saved["value"] if saved else None
        item = operation_field(name, key, value, kind, label)
        if saved:
            item.update(expected=value, sourcePath=source_path(root, saved))
        values.append(item)
    records = slot_records(stats, duplicates, root, stats is not None, dict(id=ident, mapName=None, label=label))
    for record in records:
        slot = record["slot"]
        pair = slot_pair(stats, duplicates, owner, slot) if stats is not None else None
        item = record["item"]
        item["developerOnly"] = True
        taken = operation_field("Taken", f"slot/{slot}/taken", record["taken"], "bool", f"{label} · Slot {slot}")
        if pair:
            saved, flag = pair
            item.update(section=section, mode=mode, path=f"{prefix}/slot/{slot}/item")
            taken.update(expected=item["expected"], sourcePath=source_path(root, flag))
            if not saved["value"] and not flag["value"]:
                taken.update(readOnly=True, hint="Set and apply an item key before marking this slot Taken.")
        record["takenControl"] = taken
    return dict(label=label, description=description, values=values, slotRecords=records)


def stilt_fields(stats, duplicates, root, unique_stats):
    return saved_operation_fields(stats if unique_stats else None, duplicates, root, STILT_ID, STILT_LABEL,
                                  "Saved Stats records. This location is outside the hideout checklist.",
                                  f"/gang/{STILT_ID}", SECTION, "gang")


def discovery_field(stats, duplicates, root, loc):
    owner = int(loc["id"], 16)
    if (fl.h(DISCOVERY_BASE), 0, owner) in duplicates:
        return None
    saved = stats.row(DISCOVERY_BASE, 0, owner)
    if not saved or saved["type"] != "bool" or type(saved["value"]) is not bool:
        return None
    return dict(label="Discovered (saved flag)", type="boolean", value=saved["value"], section=SECTION,
                mapDiscovered=None if loc["mapFlags"] is None else bool(int(loc["mapFlags"],16) & gangs.FS_DISCOVERED),
                operationDiscovered=loc["enterprise"]["discovered"] if loc["enterprise"] else None,
                mode=DISCOVERY_MODE, path=f"/gang/{loc['id']}/discovered", sourcePath=source_path(root, saved),
                expected=[loc["id"], saved["value"]])


def page(data, tab):
    from category_views import duplicate_stat_keys

    report = gangs.read(data)
    save = fl.Save(data)
    stats = fl.Stats(save.text(fl.STATS))
    duplicates = duplicate_stat_keys(stats)
    root = fl.payload(stats.txt, fl.STATS)
    unique_stats = sum(entry[0] == fl.STATS for entry in save.ents) == 1
    tasks = task_rows(save)
    gang = next(g for g in report["gangs"] if g["key"] == tab)
    counters = [header_field(stats, duplicates, root, unique_stats, tab, key, label)
                for key, label in LABELS.items()]
    header = dict(label=gang["name"], description="Gang stats", sectionName="Gangs", values=counters)
    header["gangTotals"] = [header_field(stats, duplicates, root, unique_stats, tab, key, label)
                            for key, label in TOTAL_LABELS.items()]
    header["partnerTotals"] = [partner_field(stats, duplicates, root, unique_stats, key, label)
                               for key, label in HEADER_LABELS.items()]
    header["extraTotals"] = extra_totals(stats, duplicates, root, unique_stats)
    if tab == STILT_TAB:
        header["stiltHouse"] = stilt_fields(stats, duplicates, root, unique_stats)
    header["clearanceIssue"] = clearance_issue(report)
    has_clear_progress = unique_stats and verified_clearance_progress(stats, duplicates)
    rows = []
    for loc in report["locations"]:
        if not visible(loc) or loc["gang"] != tab:
            continue
        ident = loc["id"]
        owner = int(ident, 16)
        checked_loot = slots(stats, owner, duplicates, require_complete=True) if unique_stats else None
        count_ok = unique_stats and verified_total(stats, duplicates, "uniqueitemsfound", 0, owner=owner)
        loot = checked_loot or []
        task_table = tasks.get(ident, [])
        decorate_loot(ident, loot, task_table)
        titles = [r["label"] for r in task_table]
        values = [dict(label="Actual in save", value=loc["state"], readOnly=True, type="string", tone="good"),
                  field("Hits", ident + "/hits", loc["hits"]),
                  field("Key loot found", ident + "/loot", loc["itemsFound"], loot=loot,
                        expected=snapshot(loc, loot))]
        hits_ok = unique_stats and verified_total(stats, duplicates, "successfulhits", 0, owner=owner)
        if not hits_ok:
            values[1] = field("Hits", ident + "/hits", None)
        elif not loc["hits"] and not (loc["enterprise"] and gangs.hit_in_step(loc["enterprise"], 1, loc["cleared"])):
            values[1] = dict(label="Hits", value=loc["hits"], type="integer", readOnly=True)
        master = hideout_control(loc, loot, task_table)
        if checked_loot is None or not count_ok:
            values[2] = field("Key loot found", ident + "/loot", None,
                              hint="The saved loot count or its paired slots could not be verified.")
            master["readOnly"] = True
        if unique_stats:
            discovered = discovery_field(stats, duplicates, root, loc)
            if discovered:
                values.append(discovered)
        row = dict(label=loc["mapName"] or loc["label"], description=gang["name"], sectionName=gang["name"],
                   master=master,
                   taskRows=task_table, valueLabel=" ".join(titles + [x["name"] for x in loot]), values=values,
                   slotRecords=slot_records(stats, duplicates, root, unique_stats, loc))
        if hits_ok and recovery_recorded(loc):
            row["recoveryRecorded"] = True
        row["gangBulk"] = dict(tab=tab, bonus=ident == BONUS, clearanceIssue=header["clearanceIssue"],
                               clearanceReady=bool(has_clear_progress and counters_ready(
                                   stats, duplicates, tab, "ganglocationscleared")),
                               lootReady=bool(unique_stats and counters_ready(
                                   stats, duplicates, tab, "uniqueitemsfound")))
        if ident in PHOTOS["sites"]:
            row["photo"] = PHOTOS["sites"][ident]
        if ident == BONUS:
            row["description"] = "Ultimate Edition bonus · Excluded from completion"
            header["bonus"] = row
        else:
            rows.append(row)
    return rows, [header]


def recovery_recorded(loc):
    """Report historical timestamps only. They do not prove an active timer."""
    record = loc.get("enterprise")
    return (isinstance(record, dict) and record.get("recovering") is True
            and record.get("hit") is False and record.get("cleared") is False
            and loc.get("cleared") is False and type(loc.get("hits")) is int
            and loc["hits"] > 0)


def update_discovery(editor, section, path, value, expected, error):
    from category_views import duplicate_stat_keys

    if section != SECTION or type(value) is not bool:
        raise error("bad_value", "Use the saved discovery checkbox.")
    data = editor.working_path.read_bytes()
    save = fl.Save(data)
    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        raise error("not_editable", "The saved hideout discovery flag is unavailable.")
    matches = [loc for loc in gangs.read(data)["locations"]
               if visible(loc) and loc["gang"] and path == f"/gang/{loc['id']}/discovered"]
    if len(matches) != 1:
        raise error("not_editable", "This path does not match a visible hideout.")
    loc = matches[0]
    stats = fl.Stats(save.text(fl.STATS))
    field = discovery_field(stats, duplicate_stat_keys(stats), fl.payload(stats.txt, fl.STATS), loc)
    if not field:
        raise error("not_editable", "The saved hideout discovery flag is missing or ambiguous.")
    current = field["value"]
    if (not isinstance(expected, list) or len(expected) != 2 or type(expected[1]) is not bool
            or expected != field["expected"]):
        raise error("stale_field", "Reload the hideout to check its saved discovery flag.")
    if current == value:
        return {"changed": False, "value": current}
    label = (loc["mapName"] or loc["label"]) + " · " + field["label"]
    owner = int(loc["id"], 16)
    if not stats.set(DISCOVERY_BASE, 0, value, label, owner):
        raise error("not_editable", "The saved hideout discovery flag is missing.")
    text, log = stats.apply()
    if len(log) != 1:
        raise error("write_failed", "Unexpected change while writing the discovery flag.")
    save.set_text(fl.STATS, text)
    built = save.build()
    verified = fl.Stats(fl.Save(built).text(fl.STATS))
    if verified.value(DISCOVERY_BASE, 0, owner) is not value:
        raise error("write_failed", "Hideout discovery flag verification failed.")
    editor._commit(built, section, path, label, current, value)
    return {"changed": True, "value": value, "history": editor._history[-1]}


def patch_hideout(save, loc, cleared, progress, error):
    """Patch one existing site, preserving resolution, cooldowns and all unrelated records."""
    ident = int(loc["id"], 16)
    for section, array in ((gangs.SEC_ENTERPRISES, gangs.K_DATA), (gangs.SEC_DISCOVERY, gangs.K_FLAGSTATE)):
        text = save.text(section)
        document = fl.payload(text, section)
        start = fl.walk(text, fl.CODE, fl.key(section), array)[0]
        edits = []
        found = 0
        def replace(offset, record, key, new):
            if record[key] != new:
                edits.append((*fl.member(text, offset, key), str(new).encode("ascii")))
                record[key] = new
        for (offset, _), record in zip(fl.elements(text, start), document[array], strict=True):
            if section == gangs.SEC_DISCOVERY:
                if gangs._hash(record[gangs.K_NAME]) != ident:
                    continue
                found += 1
                flags = record[gangs.K_STATEFLAGS]
                if cleared != loc["cleared"]:
                    flags &= ~gangs.FS_TRANSIENT
                    replace(offset, record, gangs.K_STATEFLAGS,
                            flags | gangs.FS_CLEARED if cleared else flags & ~gangs.FS_CLEARED)
                continue
            if record[gangs.K_ID] & fl.M32 != ident:
                continue
            found += 1
            if cleared != loc["cleared"]:
                status = record[gangs.K_STATUS] & ~gangs.ST_TRANSIENT
                if cleared:
                    status = (status & ~gangs.ST_UNSEEN_CLEARED) | gangs.ST_CLEAR_SET
                else:
                    status &= ~gangs.ST_CLEARED
                    if not loc["hits"]:
                        status &= ~gangs.ST_HIT
                replace(offset, record, gangs.K_STATUS, status)
            if progress:
                pos = fl.member(text, offset, gangs.K_TASKS)[0]
                for (p, _), task in zip(fl.elements(text, pos), record[gangs.K_TASKS], strict=True):
                    tid = fl.hexid(task[gangs.K_ID])
                    if tid in progress:
                        replace(p, task, gangs.K_TASK_PROGRESS, progress[tid])
        if found != 1:
            raise error("not_editable", "Missing or duplicate hideout record")
        for a, b, token in sorted(edits, reverse=True):
            text = text[:a] + token + text[b:]
        if fl.payload(text, section) != document:
            raise error("write_failed", "Hideout record verification failed")
        if edits:
            save.set_text(section, text)


def update_slot(editor, save, report, stats, path, match, value, expected, error):
    ident, slot_text = match.groups()
    matches = [loc for loc in report["locations"]
               if loc["id"] == ident and (ident == STILT_ID or visible(loc)) and loc["gang"]]
    if len(matches) != 1 or sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        raise error("not_editable", "This path does not match a unique saved hideout slot.")
    loc = matches[0]
    label = STILT_LABEL if ident == STILT_ID else loc["mapName"] or loc["label"]
    taken_edit = STILT_TAKEN_PATH.fullmatch(path) is not None
    return update_saved_slot(editor, save, stats, SECTION, path, ident, int(slot_text),
                             label, taken_edit, value, expected, error)


def update_saved_slot(editor, save, stats, section, path, ident, slot, label, taken_edit, value, expected, error):
    from category_views import duplicate_stat_keys

    owner = int(ident, 16)
    duplicates = duplicate_stat_keys(stats)
    pair = slot_pair(stats, duplicates, owner, slot)
    if not pair:
        raise error("not_editable", "The item key or its paired Taken flag is missing or ambiguous.")
    current, taken = (record["value"] for record in pair)
    if (type(expected) is not list or [type(value) for value in expected] != [str, int, int, bool]
            or expected != [ident, slot, current, taken]):
        raise error("stale_field", "Reload this record to check the item key and Taken flag.")
    if taken_edit:
        if type(value) is not bool:
            raise error("bad_value", "Use the Taken checkbox.")
        if value and not current and not taken:
            raise error("not_editable", "Set and apply an item key before marking this slot Taken.")
        old, new, kind, base = taken, value, "Taken", gangs.B_SLOT_TAKEN
    else:
        if type(value) not in (str, int) or re.fullmatch(r"[0-9]+", str(value)) is None:
            raise error("bad_value", "Enter an unsigned whole number.")
        if len(str(value)) > 10 or int(value) > fl.M32:
            raise error("out_of_range", "Enter an item key from 0 to 4294967295.")
        old, new, kind, base = current, int(value), "Item key", gangs.B_SLOT_ITEM
        if taken and old != new:
            raise error("not_editable", "Uncheck Taken and apply that change before editing this item key.")
    if old == new:
        return {"changed": False, "value": new}
    label += f" · Slot {slot} · {kind}"
    if not stats.set(base, SLOT_KEYS[slot - 1], new, label, owner):
        raise error("not_editable", "Missing saved slot record.")
    text, log = stats.apply()
    if len(log) != 1 or log[0]["what"] != "stat":
        raise error("write_failed", "Unexpected change while writing the slot record.")
    save.set_text(fl.STATS, text)
    built = save.build()
    verified = fl.Stats(fl.Save(built).text(fl.STATS))
    after = slot_pair(verified, duplicate_stat_keys(verified), owner, slot)
    wanted = (current, new) if taken_edit else (new, taken)
    if not after or tuple(record["value"] for record in after) != wanted:
        raise error("write_failed", "The item key or its paired Taken flag could not be verified.")
    editor._commit(built, section, path, label, old, new)
    return {"changed": True, "value": new, "history": editor._history[-1]}


def update(editor, section, path, value, expected, error):
    data = editor.working_path.read_bytes()
    report = gangs.read(data)
    save = fl.Save(data)
    stats = fl.Stats(save.text(fl.STATS))
    slot_match = (SLOT_ITEM_PATH.fullmatch(path) or STILT_TAKEN_PATH.fullmatch(path)) if section == SECTION else None
    if slot_match:
        return update_slot(editor, save, report, stats, path, slot_match, value, expected, error)
    parts = path.split("/")
    task_edit = section == ENTERPRISES and len(parts) == 5
    if parts[:2] != ["", "gang"] or not (task_edit or (section == SECTION and len(parts) == 4)):
        raise error("bad_value", "Invalid gang field")
    owner, key = parts[2], parts[-1]
    loc = next((x for x in report["locations"] if visible(x) and x["id"] == owner), None)
    changes = {}
    cleared_total_edit = False
    isolated_stat_edit = False
    from category_views import duplicate_stat_keys
    duplicates = duplicate_stat_keys(stats)
    unique_stats = sum(entry[0] == fl.STATS for entry in save.ents) == 1

    def number(raw):
        if type(raw) not in (int, str):
            raise error("bad_value", "Enter a whole number")
        amount = editor._coerce(raw, 0)
        if not 0 <= amount <= 2147483647:
            raise error("out_of_range", "Counter outside the saved integer range")
        return amount

    def check(current):
        if current is None or type(expected) != type(current) or expected != current:
            raise error("stale_field", "Reload this gang to check its current stats")

    def adjust(base, qual, delta):
        if delta:
            saved = verified_total(stats, duplicates, base, qual)
            if not saved:
                raise error("not_editable", "A linked gang counter is missing or ambiguous.")
            changes[base, qual, gangs.STORY] = number(saved["value"] + delta)

    if task_edit:
        if not loc or key not in TASK_COLUMNS:
            raise error("bad_value", "Unknown hideout task")
        member, kind = TASK_COLUMNS[key]
        text = save.text(gangs.SEC_ENTERPRISES)
        records = fl.payload(text, gangs.SEC_ENTERPRISES)[gangs.K_DATA]
        start = fl.walk(text, fl.CODE, fl.key(gangs.SEC_ENTERPRISES), gangs.K_DATA)[0]
        matches = []
        for (pos, _), rec in zip(fl.elements(text, start), records, strict=True):
            if fl.hexid(rec[gangs.K_ID]) != owner or not rec.get(gangs.K_TASKS):
                continue
            arr = fl.member(text, pos, gangs.K_TASKS)[0]
            for (offset, _), task in zip(fl.elements(text, arr), rec[gangs.K_TASKS], strict=True):
                if fl.hexid(task[gangs.K_ID]) == parts[3]:
                    matches.append((offset, task))
        if len(matches) != 1 or type(matches[0][1].get(member)) is not kind:
            raise error("stale_field", "Reload the hideout to check its tasks")
        offset, task = matches[0]
        current = task[member]
        check(current)
        new = number(value) if kind is int else value
        if type(new) is not kind:
            raise error("bad_value", "Use the Resolved checkbox")
        if current == new:
            return {"changed": False, "value": new}
        a, z = fl.member(text, offset, member)
        token = str(new).lower().encode("ascii")
        save.set_text(gangs.SEC_ENTERPRISES, text[:a] + token + text[z:])
        built = save.build()
        task[member] = new
        if fl.payload(fl.Save(built).text(gangs.SEC_ENTERPRISES), gangs.SEC_ENTERPRISES)[gangs.K_DATA] != records:
            raise error("write_failed", "Task verification failed")
        name = next(row["label"] for row in task_rows(save)[owner] if any(v["path"] == path for v in row["values"]))
        editor._commit(built, section, path, f"{loc['label']} / {name} / {key}", current, new)
        return {"changed": True, "value": new, "history": editor._history[-1]}
    if loc and key == "hideout":
        ident = int(owner, 16)
        loot = slots(stats, ident, duplicates, require_complete=True) if unique_stats else None
        if loot is None or not verified_total(stats, duplicates, "uniqueitemsfound", 0, owner=ident):
            raise error("not_editable", "The saved loot count or its paired slots could not be verified.")
        tasks = task_rows(save).get(owner, [])
        decorate_loot(owner, loot, tasks)
        control = hideout_control(loc, loot, tasks)
        current = control["expected"]
        check(current)
        if control["readOnly"]:
            raise error("not_editable", "This site needs a discovered, synchronized hideout record")
        flags = value.get("taken") if isinstance(value, dict) else None
        bulk = value.get("master") if isinstance(value, dict) else None
        if (not isinstance(flags, list) or len(flags) != len(loot) or any(type(f) is not bool for f in flags)
                or bulk is not None and (type(bulk) is not bool or any(f != bulk for f in flags))):
            raise error("bad_value", "Invalid hideout selection")
        before = [x["taken"] for x in loot]
        if bulk is None and before == flags:
            return {"changed": False, "value": current}
        cleared = bulk if bulk is not None else loc["cleared"] and all(flags)
        if cleared != loc["cleared"] and clearance_issue(report):
            raise error("not_editable", "Cleared totals disagree. This change would also rewrite checklist progress.")
        count = current["count"] + sum(flags) - sum(before)
        label = loc["label"] + " / Hideout"
        progress = dict(current["progress"])
        for slot, flag in zip(loot, flags):
            if flag != slot["taken"]:
                changes[gangs.B_SLOT_TAKEN, SLOT_KEYS[slot["slot"]-1], ident] = flag
            if slot.get("taskPath") and (bulk is not None or flag != slot["taken"]):
                tid = slot["taskPath"].split("/")[3]
                if tid in progress:
                    progress[tid] = int(flag)
        changes["ganglocationcleared", 0, ident] = cleared
        changes["uniqueitemsfound", 0, ident] = number(count)
        for qual in (QUAL[loc["gang"]], gangs.ALL):
            adjust("uniqueitemsfound", qual, count - current["count"])
            adjust("ganglocationscleared", qual, int(cleared) - int(loc["cleared"]))
        patch_hideout(save, loc, cleared, progress, error)
        new = dict(cleared=cleared, count=count, taken=flags)
        current = dict(cleared=loc["cleared"], count=loc["itemsFound"], taken=before,
                       progress=current["progress"])
        new["progress"] = progress
    elif (owner == "all" and key in HEADER_LABELS and key != "cleared"
          or owner == STILT_ID and key in STILT_SCALARS):
        if owner == "all":
            base, kind, label = GANG_TOTAL_BASES[key], "int32", "All gangs / " + HEADER_LABELS[key]
            qualifier, stat_owner = gangs.ALL, gangs.STORY
        else:
            base, kind, name = STILT_SCALARS[key]
            qualifier, stat_owner, label = 0, int(STILT_ID, 16), STILT_LABEL + " / " + name
        saved = verified_total(stats, duplicates, base, qualifier, kind, owner=stat_owner) if unique_stats else None
        if not saved:
            raise error("not_editable", "The saved gang record could not be verified.")
        current = saved["value"]
        check(current)
        if kind == "bool" and type(value) is not bool:
            raise error("bad_value", "Use the saved flag checkbox.")
        new = value if kind == "bool" else number(value)
        changes[base, qualifier, stat_owner] = new
        isolated_stat_edit = True
    elif owner == "partner" and key in HEADER_LABELS:
        base = GANG_TOTAL_BASES[key]
        saved = verified_total(stats, duplicates, base, gangs.ALL, owner=PARTNER_OWNER) if unique_stats else None
        if not saved or saved["owner"] in (0, 1, 2):
            raise error("not_editable", "The saved partner counter could not be verified.")
        current = saved["value"]
        check(current)
        new = number(value)
        label = PARTNER_LABEL + " / " + HEADER_LABELS[key]
        changes[base, gangs.ALL, PARTNER_OWNER] = new
        isolated_stat_edit = True
    elif owner in QUAL and key in HEADER_LABELS:
        base = GANG_TOTAL_BASES[key]
        saved = verified_total(stats, duplicates, base, QUAL[owner])
        aggregate = verified_total(stats, duplicates, base, gangs.ALL)
        if not saved or not aggregate or sum(entry[0] == fl.STATS for entry in save.ents) != 1:
            raise error("not_editable", "The gang counter or its All gangs total could not be verified.")
        cleared_total_edit = key == "cleared"
        if cleared_total_edit and not verified_clearance_progress(stats, duplicates):
            raise error("not_editable", "The linked checklist percentages could not be verified.")
        current = saved["value"]
        check(current)
        new = number(value)
        label = NAMES[owner] + " / " + HEADER_LABELS[key]
        changes[base, QUAL[owner], gangs.STORY] = new
        changes[base, gangs.ALL, gangs.STORY] = number(aggregate["value"] + new - current)
    elif loc and key in ("hits", "loot", "clear"):
        ident = int(owner, 16)
        label = loc["label"] + " / " + key
        if key == "clear":
            if not unique_stats or slots(stats, ident, duplicates, require_complete=True) is None:
                raise error("not_editable", "The hideout's saved loot slots could not be verified.")
            check(loc["cleared"])
            if clearance_issue(report):
                raise error("not_editable", "Cleared totals disagree. Check the gang records first.")
            if value is not True or not loc["canClear"]:
                raise error("not_editable", "This operation cannot be cleared")
            built, _ = gangs.apply(data, {"experimental": True, "clear_found": [owner]})
            after = next(x for x in gangs.read(built)["locations"] if x["id"] == owner)
            if not after["cleared"] or not after["inSync"]:
                raise error("write_failed", "Clear verification failed")
            editor._commit(built, section, path, label, False, True)
            return {"changed": True, "value": True, "history": editor._history[-1]}
        if key == "hits":
            if not unique_stats or not verified_total(stats, duplicates, "successfulhits", 0, owner=ident):
                raise error("not_editable", "The saved hideout counter could not be verified.")
            current = loc["hits"]
            check(current)
            new = number(value)
            record = loc["enterprise"]
            if (not record and new) or (record and not gangs.hit_in_step(record, new, loc["cleared"])):
                raise error("bad_value", "That count conflicts with the hideout's saved hit state")
            deltas = {"successfulhits": new - current, "uniquehits": int(bool(new)) - int(bool(current))}
            changes["successfulhits", 0, ident] = new
        else:
            loot = slots(stats, ident, duplicates, require_complete=True) if unique_stats else None
            if loot is None or not verified_total(stats, duplicates, "uniqueitemsfound", 0, owner=ident):
                raise error("not_editable", "The saved loot count or its paired slots could not be verified.")
            current = snapshot(loc, loot)
            check(current)
            flags = value.get("taken") if isinstance(value, dict) else None
            if (not isinstance(flags, list) or len(flags) != len(loot)
                    or any(type(flag) is not bool for flag in flags) or current["count"] is None):
                raise error("bad_value", "Invalid key loot selection")
            new = number(value.get("count"))
            delta = sum(flags) - sum(x["taken"] for x in loot)
            if any(flag != x["taken"] for x, flag in zip(loot, flags)) and new != current["count"] + delta:
                raise error("bad_value", "Apply the linked loot changes before overriding the counter")
            for x, flag in zip(loot, flags):
                if x["taken"] != flag:
                    changes[gangs.B_SLOT_TAKEN, SLOT_KEYS[x["slot"] - 1], ident] = flag
            changes["uniqueitemsfound", 0, ident] = new
            deltas = {"uniqueitemsfound": new - current["count"]}
            new = {"count": new, "taken": flags}
            current = {"count": current["count"], "taken": [x["taken"] for x in loot]}
        for base, delta in deltas.items():
            for qual in (QUAL[loc["gang"]], gangs.ALL):
                adjust(base, qual, delta)
    else:
        raise error("bad_value", "Unknown gang or hideout")
    if current == new:
        return {"changed": False, "value": new}
    for (base, qual, who), amount in changes.items():
        if not stats.set(base, qual, amount, label, who):
            raise error("not_editable", "Missing gang stat")
    if cleared_total_edit or (key == "hideout" and cleared != loc["cleared"]):
        total = stats.value("ganglocationscleared", gangs.ALL)
        if not stats.set("totalprogressmade", gangs.ALL, fl.pct32(total, gangs.OF), label) or checklist.refresh_overall(stats) is None:
            raise error("not_editable", "Missing checklist progress")
    text, log = stats.apply()
    if isolated_stat_edit and (len(log) != 1 or log[0]["what"] != "stat"):
        raise error("write_failed", "The gang record affected another saved stat.")
    save.set_text(fl.STATS, text)
    built = save.build()
    verified = fl.Stats(fl.Save(built).text(fl.STATS))
    if any(verified.value(*k) != v for k, v in changes.items()):
        raise error("write_failed", "Gang stat verification failed")
    if cleared_total_edit and any(not savedit._same("float", verified.value(*identity), stats.value(*identity))
                                  for identity in (("totalprogressmade", gangs.ALL), checklist.OVERALL)):
        raise error("write_failed", "Gang checklist verification failed.")
    if key == "hideout":
        result = gangs.read(built)
        after = next(x for x in result["locations"] if x["id"] == owner)
        fresh = hideout_control(after, slots(verified, ident), task_rows(fl.Save(built)).get(owner, []))
        if (not after["inSync"] or after["cleared"] != cleared or fresh["expected"]["progress"] != progress
                or cleared != loc["cleared"] and not result["checklist"]["percentConsistent"]):
            raise error("write_failed", "Hideout completion verification failed")
    editor._commit(built, section, path, label, current, new)
    return {"changed": True, "value": new, "history": editor._history[-1]}
