"""Per-record progress controls. Inventory and story flow stay independent."""
import json
import re
from datetime import datetime, timedelta, timezone

import challenges as ch
import challenge_counters
import collectibles2 as coll
import featurelib as fl
import items
import card_inventory
import weaponunlocks


EXPLORATION = {
    "Magazines, Books & Comics": coll.MAGAZINES,
    "Book Swaps": coll.BOOKSWAPS,
    "Cocaine Flamingos": coll.FLAMINGOS,
    "Luxury Watches": coll.WATCHES,
    "Magazine Styles": coll.MAGSTYLES,
}
# Reviewed single-entry collection records. Labels describe catalogue names, not item grants.
EXTRA_COLLECTIONS = {
    "Books & comics · Additional": {
        "Book · Ashes": 0x01832c64,
        "Book · Cowboy’s Prayer": 0x366ba856,
        "Book · Deep": 0x71722012,
        "Book · Fantasy": 0xb472752c,
        "Book · Law": 0x73cf7b3a,
        "Book · Lethal": 0xf23c4e7e,
        "Book · Memoir": 0x5ff750e5,
        "Book · Military Memoir": 0x6e69f5f0,
        "Book · Orca": 0x970debe3,
        "Book · Passion": 0xf117fc1a,
        "Book · Pyramid": 0xbddb04f2,
        "Book · Romance": 0xdcda07aa,
        "Comic · Johnsons": 0xb62aeacf,
        "Comic · Placebo": 0x224543af,
        "Comic · Ratface": 0x5de029f9,
        "Comic · Special Friends": 0x4354f2a1,
    },
    "Music mix locations": {
        "Haitian 1": 0x6b0a8203,
        "Haitian 2": 0x7d35264c,
        "Haitian 3": 0x6b7782d1,
        "Haitian 4": 0xe04d6c7b,
        "The Vault Radio 1": 0x03b2ce68,
        "The Vault Radio 2": 0x0e91e426,
        "The Vault Radio 3": 0x9d1f8143,
    },
    "Unique accessories": {
        "Glasses 1": 0x51abdf52,
        "Glasses 2": 0x19a8ef4d,
        "Glasses 3": 0xeb6492c5,
        "Hat 1": 0x449c4b78,
        "Hat 2": 0x52ca67d4,
        "Hat 3": 0x3d123c64,
        "Hat 4": 0x0b005831,
        "Hat 5": 0x19b975a3,
        "Hat 6 · J": 0xf563683a,
        "Hat 6 · L": 0xaa05517f,
        "Hat 7 · J": 0x163f266d,
        "Hat 7 · L": 0x327c5ee3,
        "Mask 1": 0xb251a511,
        "Mask 4": 0x0eab5dc3,
    },
    "Facial hair discoveries": {
        "Beard 1": 0xe219f40f,
        "Beard 2": 0xadbf8b5b,
        "Moustache 1": 0x5e1fabd5,
        "Moustache 2": 0x4e590c48,
        "Moustache 3": 0xf288d4ad,
        "Moustache 4": 0xddc7ab2b,
    },
}
EXTRA_KEYS = {key for group in EXTRA_COLLECTIONS.values() for key in group.values()}
EXPLORATION.update(EXTRA_COLLECTIONS)

UNIQUE = set(coll.AHOL) | set(coll.MURALS_1010) | set(coll.KENTON_ALL)
for pool in EXPLORATION.values():
    UNIQUE.update(pool.values())



COLLECTION_TIME_MODE = "collection_time"
COLLECTION_TIME_SECTION = f"{coll.SEC:08x}"
OCIO_MODE = "ocio_pickup"
# The four records have been observed empty, at the engine's full quantities,
# and with one doubloon in the second record in the 8/10 saves.
_OCIO_QUANTITIES = dict(zip(coll.DOUBLOONS_OCIO, ((0, 3), (0, 1, 3), (0, 3), (0, 1)), strict=True))
_COLLECTION_TIME_PATH = re.compile(r"/collection_time/([0-9a-f]{8})")
_COLLECTION_UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}")
_UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_MAX_UTC = 253402300799


def _unique_collection_members(entries):
    obj = dict(entries)
    if len(obj) != len(entries):
        raise fl.FeatureError("layout_changed")
    return obj


def collection_time_layout(save):
    if sum(entry[0] == coll.SEC for entry in save.ents) != 1:
        return False
    try:
        doc = json.loads(save.text(coll.SEC), object_pairs_hook=_unique_collection_members)
        cols = doc[fl.CODE][fl.key(coll.SEC)][coll.K_U]
        if any(cols[key].get("$content") != kind for key, kind in zip(
                coll.COLS["U"], ("int_array", "int64_array", "char_array"), strict=True)):
            return False
        return True
    except (fl.money.SaveError, ValueError, TypeError, KeyError, AttributeError):
        return False


def _utc_text(seconds):
    return (_UNIX_EPOCH + timedelta(seconds=seconds)).isoformat(timespec="seconds")[:-6]


def ocio_tables(save):
    if sum(entry[0] == coll.SEC for entry in save.ents) != 1:
        return None
    try:
        text = save.text(coll.SEC)
        doc = json.loads(text, object_pairs_hook=_unique_collection_members)
        cols = doc[fl.CODE][fl.key(coll.SEC)][coll.K_I]
        kinds = ("int_array", "int64_array", "char_array", "int_array", "int_array")
        if all(cols[key].get("$content") == kind for key, kind in zip(coll.COLS["I"], kinds, strict=True)):
            return coll._tables(text)
    except (fl.money.SaveError, ValueError, TypeError, KeyError, IndexError, AttributeError):
        pass
    return None


def ocio_quantity(record):
    stamp, flag, found, sold = record
    if not any(record):
        return 0
    if flag == coll.DONE and 0 < stamp <= _MAX_UTC and 1 <= found <= max(coll.OCIO_COUNTS) and sold == 0:
        return found
    return None


def ocio_record(tables, key):
    if tables and key in _OCIO_QUANTITIES:
        positions = tables["I"]["pos"].get(key, [])
        if len(positions) == 1 and not tables["U"]["pos"].get(key):
            return coll._entry(tables, "I", positions[0])
    return None


def ocio_control(key, record):
    if record is None or ocio_quantity(record) is None or record[0] == 1:
        return None
    options = dict.fromkeys((*_OCIO_QUANTITIES[key], record[2]))
    return dict(section=COLLECTION_TIME_SECTION, path=f"/{OCIO_MODE}/{key:08x}", label="Doubloons",
                mode=OCIO_MODE, type="integer", value=record[2],
                options={str(count): str(count) for count in sorted(options)}, expected=[str(record[0]), *record[1:]])


def check_ocio_batch(save, changes, error):
    counts = [change for change in changes if change.get("mode") == OCIO_MODE]
    raw = [change for change in changes if change.get("mode") in (None, "time_record")
           and str(change.get("section", "")).lower().removeprefix("0x") == COLLECTION_TIME_SECTION]
    if not counts or not raw or (tables := ocio_tables(save)) is None:
        return
    prefix = ("", fl.CODE, fl.key(coll.SEC), coll.K_I)
    aliases = [tuple((part.lstrip("0") or "0") if part.isascii() and part.isdecimal() else part
                     for part in change["path"].split("/")) for change in raw]
    for edit in counts:
        ident = edit["path"].removeprefix(f"/{OCIO_MODE}/")
        if not re.fullmatch(r"[0-9a-f]{8}", ident):
            continue
        indices = tables["I"]["pos"].get(int(ident, 16), [])
        for index in indices:
            for col in coll.COLS["I"]:
                path = (*prefix, col, "$data", str(index))
                if any(alias == path[:len(alias)] or path == alias[:len(path)] for alias in aliases):
                    raise error("bad_request", "Choose either the Ocio pickup count or its raw fields.")


def change_ocio_pickup(data, key, value, expected, error):
    save = fl.Save(data)
    tables = ocio_tables(save)
    record = ocio_record(tables, key)
    control = ocio_control(key, record)
    if not control:
        raise error("not_editable", "The Ocio pickup record could not be verified.")
    if type(expected) is not list or [type(part) for part in expected] != [str, int, int, int] or expected != control["expected"]:
        raise error("stale_field", "Reload the saved Ocio pickup.")
    if type(value) not in (int, str) or str(value) not in control["options"]:
        raise error("bad_value", "Choose a verified quantity for this pickup.")
    count = int(value)
    old = record[2]
    if old == count:
        return data, old, count
    if count:
        try:
            stamp = record[0] or coll._save_time(save)
        except (fl.money.SaveError, KeyError, ValueError, TypeError, IndexError) as exc:
            raise error("not_editable", "The save time is unavailable for this pickup.") from exc
        if not 1 < stamp <= _MAX_UTC:
            raise error("not_editable", "The save time is unavailable for this pickup.")
        target = (stamp, coll.DONE, count, 0)
    else:
        target = (0, 0, 0, 0)
    index, = tables["I"]["pos"][key]
    edits = {("I", col): {index: str(new).encode("ascii")}
             for col, before, new in zip(coll.COLS["I"][1:], record, target, strict=True) if before != new}
    text = save.text(coll.SEC)
    updated = coll._write(text, tables, edits)
    after = coll._tables(updated)
    for family, table in tables.items():
        for col, (_, before) in table["cols"].items():
            replacements = edits.get((family, col), {})
            if after[family]["cols"][col][1] != [replacements.get(i, part) for i, part in enumerate(before)]:
                raise error("write_failed", "The saved Ocio pickup edit did not verify.")
    if _repair_evidence(after) != _repair_evidence(tables):
        raise error("protected", "This pickup would change shared timestamp evidence used by collection repair.")
    save.set_text(coll.SEC, updated)
    built = save.build()
    checked = fl.Save(built)
    if checked.secs != save.secs or ocio_record(ocio_tables(checked), key) != target:
        raise error("write_failed", "The rebuilt Ocio pickup edit did not verify.")
    return built, old, count


def collection_time_control(tables, key, verified):
    if not verified or key not in UNIQUE or key in coll.CARDS:
        return None
    field = record_control(tables, key)
    if not field or field["value"] not in (coll.DONE, coll.RETURNED):
        return None
    index, = tables["U"]["pos"][key]
    stamp, flags = coll._entry(tables, "U", index)
    label = "Recorded time (UTC)"
    if stamp == 1:
        return dict(label=label, value="No recorded UTC time", type="string", readOnly=True,
                    hint="This record has a saved acquisition marker.")
    if not 1 < stamp <= _MAX_UTC:
        return None
    ident = f"{key:08x}"
    source = f"/{fl.CODE}/{fl.key(coll.SEC)}/{coll.K_U}/{coll.K_TIME}/$data/{index}"
    return dict(label=label, value=_utc_text(stamp), type=COLLECTION_TIME_MODE, mode=COLLECTION_TIME_MODE,
                section=COLLECTION_TIME_SECTION, path=f"/{COLLECTION_TIME_MODE}/{ident}", sourcePath=source,
                expected=[ident, str(stamp), flags],
                hint="Saved collection time. Found, Sold and linked counters stay unchanged.")


def _parse_collection_utc(value, error):
    if type(value) is str and _COLLECTION_UTC.fullmatch(value):
        try:
            date = datetime.strptime(value, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
            delta = date - _UNIX_EPOCH
            seconds = delta.days * 86400 + delta.seconds
            if 1 < seconds <= _MAX_UTC:
                return seconds
        except ValueError:
            pass
    raise error("bad_value", "Enter a valid UTC date and time to the second.")


def _collection_time_tables(save, error):
    if collection_time_layout(save):
        try:
            return coll._tables(save.text(coll.SEC))
        except (fl.money.SaveError, ValueError, TypeError, KeyError, IndexError):
            pass
    raise error("not_editable", "The collection timestamp layout could not be verified.")


def plan_collection_times(original, changes, error):
    timestamps = [change for change in changes if change.get("mode") == COLLECTION_TIME_MODE]
    if not timestamps:
        return {}
    tables = _collection_time_tables(original, error)
    status = {change["path"][len("/collection/"):]: change["value"] for change in changes
              if change.get("mode") == "collection" and change.get("section") == COLLECTION_TIME_SECTION
              and change["path"].startswith("/collection/")}
    raw_paths = set()
    for change in changes:
        if change.get("mode") not in (None, "time_record") or change.get("section", "").lower() != COLLECTION_TIME_SECTION:
            continue
        prefix, _, index = change["path"].rpartition("/")
        digits = index.lstrip("0") or "0"
        if index.isdecimal() and len(digits) <= 10:
            raw_paths.add(f"{prefix}/{int(digits)}")
    planned = {}
    for change in timestamps:
        match = _COLLECTION_TIME_PATH.fullmatch(change["path"])
        if change.get("section") != COLLECTION_TIME_SECTION or not match:
            raise error("bad_value", "Choose a supported collection timestamp.")
        ident = match[1]
        key = int(ident, 16)
        field = collection_time_control(tables, key, True)
        if not field or field.get("readOnly"):
            raise error("not_editable", "This collectible has no unique editable UTC time.")
        if change.get("expected") != field["expected"]:
            raise error("stale_field", "The collection time or status changed. Reload the record.")
        if key in planned:
            raise error("bad_request", "Choose one timestamp for each collectible.")
        flags = status.get(ident, field["expected"][2])
        if str(flags) == "0":
            raise error("bad_request", "Apply clearing the collectible separately from editing its timestamp.")
        if str(flags) not in (str(coll.DONE), str(coll.RETURNED)):
            raise error("bad_request", "Choose a supported collection status.")
        source = field["sourcePath"]
        if any(source.replace(coll.K_TIME, col) in raw_paths for col in coll.COLS["U"]):
            raise error("bad_request", "Choose the collection timestamp or its developer fields separately.")
        planned[key] = (field, _parse_collection_utc(change.get("value"), error), int(flags))
    return planned


def _repair_evidence(tables):
    """Keep the repair tools' shared-timestamp classifications stable."""
    stamps = coll._stamps(tables)
    unique = set(coll.WYMAN_SHELLS_ALL) | set(coll.MAGSTYLES.values()) | {coll.WATCHES[name] for _, name in coll.HIDEOUT_WATCHES}
    swept = {key for key in unique if coll._swept(tables, "U", key, stamps)}
    cards = {key for key in coll.CARDS for index in tables["I"]["pos"].get(key, ())
             if coll._card_kind(coll._entry(tables, "I", index), stamps) == "bulk"}
    return swept, cards


def apply_collection_times(data, planned, error):
    save = fl.Save(data)
    tables = _collection_time_tables(save, error)
    text = save.text(coll.SEC)
    edits, review = {}, []
    for key, (old, seconds, flags) in planned.items():
        current = collection_time_control(tables, key, True)
        if not current or current.get("readOnly") or current["expected"][1:] != [old["expected"][1], flags]:
            raise error("stale_field", "The collection time or status changed before the edit could apply.")
        if str(seconds) == old["expected"][1]:
            continue
        index, = tables["U"]["pos"][key]
        edits[index] = str(seconds).encode("ascii")
        review.append(dict(label=old["label"], path=old["path"], before=old["value"], after=_utc_text(seconds)))
    if not edits:
        return data, review
    time_start, stored = tables["U"]["cols"][coll.K_TIME]
    span, _ = fl.typed_values(text, time_start)
    start, end = span
    updated = coll._write(text, tables, {("U", coll.K_TIME): edits})
    after = coll._tables(updated)
    expected = [edits.get(index, token) for index, token in enumerate(stored)]
    width = len(b",".join(expected))
    if (after["U"]["cols"][coll.K_TIME][1] != expected or updated[:start] != text[:start]
            or updated[start + width:] != text[end:]):
        raise error("write_failed", "The collection timestamp edit did not verify.")
    if _repair_evidence(after) != _repair_evidence(tables):
        raise error("protected", "This date would change the shared timestamp evidence used by collection repair.")
    save.set_text(coll.SEC, updated)
    built = save.build()
    reread = fl.Save(built)
    if reread.secs != save.secs or [entry[0] for entry in reread.ents] != [entry[0] for entry in save.ents]:
        raise error("write_failed", "The rebuilt collection timestamp edit did not verify.")
    return built, review

def record_control(tables, key):
    family = "I" if key in coll.CARDS else "U"
    slots = tables[family]["pos"].get(key, [])
    if len(slots) != 1 or (family == "U" and key not in UNIQUE):
        return None
    entry = coll._entry(tables, family, slots[0])
    stamp, flags = entry[:2]
    choices = {0: "Not found", 5: "Found"}
    if family == "I" or key in coll.KENTON_ALL:
        choices[7] = "Sold"
    if flags not in choices or (flags == 0 and any(entry)):
        return None
    if (key in coll.AHOL or key in EXTRA_KEYS) and flags and not 0 < stamp <= 253402300799:
        return None
    # Retain repeated pickups. A status switch cannot express their history.
    if family == "I" and entry[2:] != {0: (0, 0), 5: (1, 0), 7: (1, 1)}[flags]:
        return None
    return dict(section="e4fcc5fa", path=f"/collection/{key:08x}", label="Record status",
                type="integer", mode="collection", value=flags, options=choices,linkedLoot=key in coll.FLAMINGOS.values() or coll.CARD_TEAM.get(key)=="flamingos",
                expected=[str(stamp), *entry[1:]])


def change_record(data, key, value, expected, error):
    save = fl.Save(data)
    text = save.text(coll.SEC)
    tables = coll._tables(text)
    field = record_control(tables, key)
    if not field or expected != field["expected"]:
        raise error("stale_field", "Reload the collection record")
    if type(value) not in (str, int) or str(value) not in map(str, field["options"]):
        raise error("bad_value", "Unsupported collectible state")
    new = int(value)
    current = field["value"]
    if current == new:
        return data, current, new
    family = "I" if key in coll.CARDS else "U"
    index, = tables[family]["pos"][key]
    stamp = int(expected[0]) or coll._save_time(save)
    if (key in coll.AHOL or key in EXTRA_KEYS) and new and not 0 < stamp <= 253402300799:
        raise error("not_editable", "The save time is unavailable for this pickup.")
    target = (stamp if new else 0, new)
    if family == "I":
        target += (int(bool(new)), int(new == 7))
    edits = {(family, col): {index: str(v).encode()} for col, v in zip(coll.COLS[family][1:], target, strict=True)}
    save.set_text(coll.SEC, coll._write(text, tables, edits))
    built = save.build()
    checked = coll._tables(fl.Save(built).text(coll.SEC))
    if checked[family]["pos"].get(key) != [index] or coll._entry(checked, family, index) != target:
        raise error("write_failed", "Collection verification failed")
    return built, current, new


CARD_TICKS = {"found": "Found", "sold": "Sold", "jason": "Inbox J", "lucia": "Inbox L"}


def card_controls(tables, pockets, key, flags, holders=None):
    rows = pockets.get(coll.CARD_ITEM[key], [])
    owners = sorted(who for who, ok in rows if ok)
    record = record_control(tables, key)
    safe = record and flags in (0,5,7) and len(owners) == len(rows) and len(owners) <= 1
    unknown=False
    count=0
    if holders is not None and (rows or coll.CARD_ITEM[key] in holders):
        holder=holders.get(coll.CARD_ITEM[key])
        unknown=holder is None
        owners=[] if unknown else [holder[0]]
        if owners==["both"]:
            owners=["jason","lucia"]
        count=0 if unknown else holder[1]
        safe=safe and count==1
    ticks = dict(found=flags in (5, 7), sold=flags == 7, jason="jason" in owners, lucia="lucia" in owners)
    fields = []
    for role, label in CARD_TICKS.items():
        field = dict(label=label, type="boolean", value=ticks[role], role=role)
        if role in ("found","sold") and (flags not in (0,5,7) or len(tables["I"]["pos"].get(key,()))!=1):
            field.update(type="string",value="Unknown",readOnly=True)
            if role=="found":
                # Preserve the raw integer text even if it exceeds JS safe precision.
                field["rawFlags"]=[str(coll._entry(tables,"I",i)[1])
                                   for i in tables["I"]["pos"].get(key,())]
        elif role in ("jason","lucia") and unknown:
            field.update(type="string",value="Unverified",readOnly=True)
        elif role in owners and count>1:
            hint="× 1 each · Both owners" if len(owners)==2 else f"× {count} · Stack, read only"
            field.update(readOnly=True,stack=True,hint=hint)
        elif safe:
            field.update(mode="card",linkedLoot=coll.CARD_TEAM.get(key)=="flamingos", section="e4fcc5fa", path=f"/card/{key:08x}",
                         expected=[*record["expected"], *owners])
        else:
            field.update(readOnly=True, hint="Unsupported card history or inventory layout")
        fields.append(field)
    return fields


def change_card(data, key, target, expected, error):
    if key not in coll.CARDS or type(target) is not dict or target.keys() != CARD_TICKS.keys() or any(
            type(v) is not bool for v in target.values()):
        raise error("bad_value", "Invalid card selection")
    item = coll.CARD_ITEM[key]
    def read(blob):
        tables = coll._tables(fl.Save(blob).text(coll.SEC))
        record = record_control(tables, key)
        if not record:
            raise error("not_editable", "Unsupported card history")
        try:
            pockets,owners=card_inventory.read(blob)
        except card_inventory.READ_ERRORS as exc:
            raise error("not_editable","Card inventory unavailable") from exc
        fields = card_controls(tables,pockets,key,record["value"],owners)
        if fields[0].get("readOnly"):
            raise error("not_editable", "Multiple or unsupported card items")
        return {v["role"]: v["value"] for v in fields}, fields[0]["expected"]
    old, snapshot = read(data)
    if snapshot != expected:
        raise error("stale_field", "Reload the card and check its owner")
    if target == old:
        return data, old, target
    holders = [who for who in ("jason", "lucia") if target[who]]
    if len(holders) > 1 or (holders and target["sold"]) or (not target["found"] and (holders or target["sold"])):
        raise error("bad_value", "Choose one owner for a found, unsold card")
    flags = 7 if target["sold"] else 5 if target["found"] else 0
    built, _, _ = change_record(data, key, flags, snapshot[:4], error)
    if holders != snapshot[4:]:
        if snapshot[4:]:
            built, removed = items.drop_pocket_rows(built, [item])
            if removed != {snapshot[4]: [item]}:
                raise error("write_failed", "Card removal verification failed")
        if holders:
            built, added = items.add_pocket_rows(built, holders[0], [item])
            if added != 1:
                raise error("write_failed", "Card delivery verification failed")
    if read(built)[0] != target:
        raise error("write_failed", "Card verification failed")
    return built, old, target


def toggle(label, mode, item, value):
    return dict(label=label, mode=mode, path=f"/{mode}/{item['id']}", section="3000010d",
                type="boolean", value=value)


# A saved unlocked value must survive without conversion to the repair target.
REWARD_LOCKED = 13
REWARD_TARGET = {"coal_roll":14, "red_headlights":15}
REWARD_UNLOCKED = {"coal_roll":(14,), "red_headlights":(14,15)}


def reward_choices(mode, state):
    enabled=state if state in REWARD_UNLOCKED[mode] else REWARD_TARGET[mode]
    return {REWARD_LOCKED:"Locked", enabled:"Unlocked"}


RACE_REWARDS = {
    "coal_roll": (fl.joaat("vehiclemod_cmn_exhaust_vfx_coal_roll"), "7f587594",
                  "Coal Roll", "Mud Club", 6, reward_choices("coal_roll",None)),
    "red_headlights": (fl.joaat("vehiclemod_cmn_lightmod_c_headlights_ind_h_l_red"), "6df5d2cf",
                       "Red Headlights", "Outside Mud Club", 7, reward_choices("red_headlights",None)),
}


VINYLS = {
    0x3c01fc05: ("7f587594", 13, "Off-road Tread", "Possible Dirt Track colour"),
    0x1d860200: ("6df5d2cf", 13, "Fracture Camo", "Common livery"),
    0x01588dbd: ("7f587594", 9, "Carbon RS", "Construction puzzle"),
    0x645305ce: ("6df5d2cf", 9, "Youga XL", "Death Metal"),
    0xadbd45ed: ("6df5d2cf", 9, "Manchez", "Bridge jump"),
    0xf043d880: ("7f587594", 9, "Deviant", "Capri"),
}


def vinyl_rows(save):
    found = weaponunlocks._lists(save)[0]
    rows = []
    for key, (section, source, name, desc) in VINYLS.items():
        entry = found.get(key)
        state = entry[2] if entry and save.ents[entry[0]][0] == int(section, 16) else None
        supported = state in (source, 14, 15)
        values = [dict(label="Actual in save", value=f"State {state}" if state is not None else "Unavailable",
                       type="string", readOnly=True)]
        if supported:
            values.append(dict(label="Unlock flag", type="boolean", mode="vinyl", value=state in (14, 15),
                               section=section, path=f"/vinyl/{key:08x}", expected=state,
                               hint="Experimental. Check the vehicle shop after loading."))
        rows.append(dict(label=name, description=desc, sectionName="Vinyls", values=values))
    return rows


def reward_state(save, mode):
    key, section, *_ = RACE_REWARDS[mode]
    entry = weaponunlocks._lists(save)[0].get(key)
    if entry and save.ents[entry[0]][0] == int(section, 16):
        return entry[2]


def reward_row(save, mode, gold):
    key, section, name, group, total, _ = RACE_REWARDS[mode]
    state = reward_state(save, mode)
    choices = reward_choices(mode, state)
    status = choices.get(state, "Unverified")
    values = [dict(label="Gold medals", value=f"{gold} / {total}" if gold is not None else "Unknown", type="string", readOnly=True),
              dict(label="Actual in save", value=status, type="string", readOnly=True)]
    if state in choices:
        values.append(dict(label="Reward", mode=mode, section=section,
                           path=f"/{mode}/{key:08x}", type="integer", value=state,
                           expected=state, options=choices))
    return dict(label=name, description=group, sectionName="Race Challenges", values=values)


def arcade_access_fields(save):
    """Match only the four named cabinet unlocks in their observed lists."""
    import activities2 as a
    try:
        entries=weaponunlocks._lists(save)[0]
    except fl.FeatureError:
        return {}
    result={}
    for token in a.ARCADE_UNLOCKS:
        owner="arcadegame"+token.replace("_","")
        name="unlock_arcade_"+token+"_unlocked"
        key=fl.h(name)
        entry=entries.get(key)
        section="7f587594" if token=="time_jackers_rewind" else "6df5d2cf"
        if (owner not in dict(a.ARCADE) or (name,"videogames") not in a.UNLOCKS or not entry
                or type(entry[2]) is not int or entry[2] not in (0,2)
                or fl.hexid(save.ents[entry[0]][0])!=section):
            continue
        result[owner]=dict(mode="arcade_access",section=section,path=f"/arcade_access/{key:08x}",
                           label="Unlocked",type="boolean",value=entry[2]==2)
    return result


def drone_fee_fields(save):
    """Match the named payment flag to its venue, independently of flight history."""
    import activities2 as a
    try:
        entries=weaponunlocks._lists(save)[0]
    except fl.FeatureError:
        return {}
    second={"balsero","capri","port_gellhorn","vice_beach","waning_sands"}
    result={}
    for token in a.DRONE_FEES:
        venue="moreausawmill" if token=="moreau" else token.replace("_","")
        name="unlock_story000_drone_racing_payment_"+token+"_paid"
        key=fl.h(name)
        entry=entries.get(key)
        section="7f587594" if token in second else "6df5d2cf"
        if (venue not in a.DRONE_VENUES or (name,"drones") not in a.UNLOCKS or not entry
                or entry[2] not in (0,2) or fl.hexid(save.ents[entry[0]][0])!=section):
            continue
        result[venue]=dict(mode="drone_fee",section=section,path=f"/drone_fee/{key:08x}",
                           label="Fee paid",type="boolean",value=entry[2]==2)
    return result


def set_unlock(data, key, enabled, variant=False, reward=None, vinyl=False, activity_flag=False):
    # Only the named unlock bit changes. Tracker history and shared state bits survive.
    save = fl.Save(data)
    found, lists = weaponunlocks._lists(save) if variant or reward or vinyl or activity_flag else ch._unlock_lists(save)
    n, pos, old = found[key]
    span, tokens = lists[n]
    text = save.secs[n]
    doc = json.loads(text)
    states = doc[fl.CODE][fl.key(save.ents[n][0])][ch.K_UNLOCK_STATES]["$data"]
    if states[pos] != old or tokens[pos] != str(old).encode():
        raise fl.FeatureError("verify_failed")
    bit = 1 if variant else ch.UNLOCKED
    if vinyl:
        section, source, *_ = VINYLS[key]
        if save.ents[n][0] != int(section, 16) or old not in (source, 14, 15) or type(enabled) is not bool:
            raise fl.FeatureError("verify_failed")
        states[pos] = (old if old in (14, 15) else 15) if enabled else source
    elif reward:
        allowed_key = RACE_REWARDS[reward][0]
        choices = reward_choices(reward, old)
        if key != allowed_key or old not in choices or type(enabled) is not int or enabled not in choices:
            raise fl.FeatureError("verify_failed")
        states[pos] = enabled
    else:
        states[pos] = old | bit if enabled else old & ~bit
    updated = list(tokens)
    updated[pos] = str(states[pos]).encode()
    save.secs[n] = fl.splice(text, *span, b",".join(updated))
    built = save.build()
    ch._verify(data, built, {n: doc})
    return built


def update(editor, section, path, value, expected, mode, error, *, card_pickups=None):
    data = editor.working_path.read_bytes()
    if not re.fullmatch(f"/{mode}/[0-9a-f]{{8}}", path):
        raise error("bad_value", "Invalid progress record")
    ident = path[-8:]
    if mode in ("drone_fee","arcade_access"):
        arcade=mode=="arcade_access"
        reader=arcade_access_fields if arcade else drone_fee_fields
        entries=reader(fl.Save(data))
        matches=[(v,f) for v,f in entries.items() if f["path"]==path and f["section"]==section]
        if len(matches)!=1 or type(value) is not bool:
            raise error("not_editable","Unknown game access" if arcade else "Unknown drone fee")
        venue,control=matches[0]
        old=control["value"]
        if old is not expected:
            raise error("stale_field","Reload game access" if arcade else "Reload the venue fees")
        if old is value:
            return {"changed":False,"value":value}
        import category_views
        if arcade:
            label=dict(category_views.activities2.ARCADE)[venue]+" · Unlocked"
        else:
            label=next((v for v in category_views.DRONE_VENUES if v.lower().replace(" ","")==venue),"Drone venue")+" · Fee paid"
        built=set_unlock(data,int(ident,16),value,activity_flag=True)
        if reader(fl.Save(built)).get(venue,{}).get("value") is not value:
            raise error("write_failed","Game access verification failed" if arcade else "Drone fee verification failed")
    elif mode == "vinyl":
        key = int(ident, 16)
        if key not in VINYLS or section != VINYLS[key][0] or type(value) is not bool:
            raise error("bad_value", "Unsupported vinyl")
        entry = weaponunlocks._lists(fl.Save(data))[0].get(key)
        if not entry or entry[2] != expected or expected not in (VINYLS[key][1], 14, 15):
            raise error("stale_field", "Reload the vinyl list")
        old, label = expected in (14, 15), VINYLS[key][2]
        built = set_unlock(data, key, value, vinyl=True)
        if (weaponunlocks._lists(fl.Save(built))[0][key][2] in (14, 15)) != value:
            raise error("write_failed", "Vinyl verification failed")
    elif mode in RACE_REWARDS:
        key, required, label, *_ = RACE_REWARDS[mode]
        if section != required or int(ident, 16) != key:
            raise error("bad_value", "Invalid reward record")
        old = reward_state(fl.Save(data), mode)
        choices = reward_choices(mode, old)
        if old not in choices or old != expected:
            raise error("stale_field", "Reload the race reward")
        if str(value) not in map(str, choices):
            raise error("bad_value", "Choose a supported reward state")
        value = int(value)
        built = set_unlock(data, key, value, reward=mode)
        if reward_state(fl.Save(built), mode) != value:
            raise error("write_failed", "Reward verification failed")
    elif mode == "card" and section == "e4fcc5fa":
        key = int(ident, 16)
        built, old, value = change_card(data, key, value, expected, error)
        label = coll.CARD_LABEL[key]
        if value["found"]:
            if card_pickups is None:
                built, _ = apply_card_pickups(built, {key}, error)
            else:
                card_pickups.add(key)
    elif mode == COLLECTION_TIME_MODE:
        planned = plan_collection_times(fl.Save(data), [dict(mode=mode, section=section, path=path, value=value,
                                                            expected=expected)], error)
        built, review = apply_collection_times(data, planned, error)
        if not review:
            return {"changed": False, "value": value}
        label, old, value = review[0]["label"], review[0]["before"], review[0]["after"]
    elif mode == OCIO_MODE and section == COLLECTION_TIME_SECTION:
        key = int(ident, 16)
        built, old, value = change_ocio_pickup(data, key, value, expected, error)
        label = f"N.S. del Ocio · Pickup {coll.DOUBLOONS_OCIO.index(key) + 1}"
    elif mode == "collection" and section == "e4fcc5fa" and int(ident, 16) not in coll.CARDS:
        built, old, value = change_record(data, int(ident, 16), value, expected, error)
        label = "Collection record"
    elif mode == "variant_new" and section == "d3f59a5e" and type(value) is bool:
        key = int(ident, 16)
        current = weaponunlocks._lists(fl.Save(data))[0].get(key)
        if key not in weaponunlocks.VARIANT_KITS or not current or current[2] not in (14, 15) or current[2] != expected:
            raise error("stale_field", "Reload the variant entry")
        old, label = current[2] == 15, "Variant marked new"
        built = set_unlock(data, key, value, variant=True)
    elif section == "3000010d" and type(value) is bool and type(expected) is bool:
        if mode == "challenge":
            def lookup(blob):
                return {c["id"]: (c["title"], c["done"]) for g in ch.read(blob)["categories"] for c in g["challenges"]}
        elif mode == "cheat":
            def lookup(blob):
                return {c["id"]: (c["name"], c["unlocked"]) for c in ch.read_cheats(blob)["cheats"] if c["name"] != "Super Jump"}
        else:
            raise error("bad_value", "Invalid progress type")
        label, old = lookup(data).get(ident, (None, None))
        if old is not expected:
            raise error("stale_field", "Reload the progress table")
        if old == value:
            return {"changed": False, "value": value}
        if mode == "challenge":
            if not value:
                raise error("not_editable", challenge_counters.LOCK_REASON)
            try:
                challenge_counters.verify_completion(fl.Save(data), ident)
            except challenge_counters.READ_ERRORS as exc:
                raise error("not_editable", "The challenge or its linked counters could not be verified.") from exc
            built, _ = ch.apply(data, {"challenges": [ident]})
        else:
            built = set_unlock(data, int(ident, 16), value)
        if lookup(built)[ident][1] is not value:
            raise error("write_failed", "Progress verification failed")
    else:
        raise error("bad_value", "Invalid progress edit")
    if old == value and (mode != "card" or built == data):
        return {"changed": False, "value": value}
    editor._commit(built, section, path, label, old, value)
    return {"changed": True, "value": value, "history": editor._history[-1]}


def apply_card_pickups(data, keys, error):
    import card_hotfix_core

    tables = coll._tables(fl.Save(data).text(coll.SEC))
    for key in keys:
        positions = tables["I"]["pos"].get(key, ())
        if key not in coll.CARDS or len(positions) != 1 or coll._entry(tables, "I", positions[0])[1] not in (5, 7):
            raise error("not_editable", "Mark the selected card found before adding its pickup record.")
    try:
        return card_hotfix_core.patch(data, card_keys=keys)
    except card_hotfix_core.PatchError as exc:
        raise error("not_editable", f"Card pickups could not be verified. {exc}") from exc
