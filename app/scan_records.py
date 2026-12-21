"""Single-record editing for the shared WAiNK/underwater scan family."""
import csv
import re
from pathlib import Path
from datetime import datetime, timezone

import collectibles2 as coll
import featurelib
from challenge_rewards import SPACE_SCANS

SECTION = f"{coll.SEC:08x}"
EXCLUDED = (set(coll.WYMAN.values()) | set(coll.WYMAN_SHELLS_ALL)
            | set(coll.MURALS_1010) | set(coll.UNDERWATER_KNOWN))
KEYS = tuple(k for k in coll.SCAN146 if k not in EXCLUDED)
CATALOG = Path(__file__).resolve().parents[1] / "save-library" / "generated"
with (CATALOG / "waink-r10-crosswalk.tsv").open(encoding="utf-8-sig") as source:
    PINS = {int(r["Scan ID"], 16): r for r in csv.DictReader(source, delimiter="\t")}
if set(PINS) != set(KEYS):
    raise ValueError("WAiNK crosswalk does not match the editable scan pool")
with (CATALOG / "ahol-hash-candidates.tsv").open(encoding="utf-8-sig") as source:
    ART = {int(r["Hash"], 16): r for r in csv.DictReader(source, delimiter="\t")}


def art_status(save):
    """Map discovery and artwork pickups are independent in actual saves."""
    tables = coll._tables(save.text(coll.SEC))
    available = found = 0
    for key in coll.AHOL:
        positions = tables["U"]["pos"].get(key, [])
        if len(positions) != 1:
            continue
        stamp, flags = coll._entry(tables,"U",positions[0])
        if (stamp,flags)==(0,0):
            available += 1
        elif flags==coll.DONE and 0 < stamp <= 253402300799:
            available += 1
            found += 1
    total = len(coll.AHOL)
    return dict(found=found,unknown=total-available,total=total,mapped=art_map_count(save))


def art_map_count(save):
    """Read Discovery independently of the collection history."""
    total = len(coll.AHOL)
    state = coll._ahol_map(save)
    mapped = None
    if state=="complete":
        mapped = total
    elif state=="not_started":
        mapped = 0
    elif isinstance(state,list) and state[1]==total and 0<=state[0]<=total:
        mapped = state[0]
    return mapped


def utc_text(seconds):
    if not seconds:
        return ""
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="seconds")[:-6]


def bulk_open(save,tables):
    import category_views
    fl = featurelib
    if sum(entry[0]==fl.STATS for entry in save.ents)!=1:
        return False
    try:
        stats = fl.Stats(save.text(fl.STATS))
        key = (fl.h(coll.TP),fl.h("story"),fl.h(fl.STORY))
        row = stats.row(*key)
        return (row is not None and row["type"] == "float" and key not in category_views.duplicate_stat_keys(stats)
                and coll.scan_gate(tables,stats)["open"])
    except (fl.FeatureError, ValueError, TypeError, KeyError, IndexError):
        return False


def rows(save):
    tables = coll._tables(save.text(coll.SEC))
    stamp = coll._save_time(save)
    now = utc_text(stamp) if 0 < stamp <= 253402300799 else ""
    gate = bulk_open(save,tables)
    result = []
    for number, key in enumerate(KEYS, 1):
        positions = tables["U"]["pos"].get(key, [])
        ident = f"{key:08x}"
        pin = PINS[key]
        description = pin["Category"]
        label = pin["Display name"] or f"Scan {number} · G{pin['Group']} R{pin['Round']}"
        values = []
        if len(positions) == 1:
            stamp, flags = coll._entry(tables, "U", positions[0])
            if (stamp, flags) == (0, 0) or (flags == coll.DONE and 0 < stamp <= 253402300799):
                values.append({
                    "section": SECTION, "path": "/scan/" + ident, "mode": "scan",
                    "linkedLoot": key in SPACE_SCANS,
                    "label": "Scanned · date and time (UTC)", "type": "scan",
                    "value": utc_text(stamp), "expected": [str(stamp), flags], "saveTime": now,
                })
        if key in SPACE_SCANS:
            description += " · Space debris · Powdered Sugar"
        if not values:
            description += " · missing or unsupported record"
        result.append({"label": label, "description": description, "sectionName": "WAiNK",
                       "unverified": not pin["Marker ID"], "pairingSource": pin["Evidence"],
                       "bulkScanReason": ("Story completion required for bulk scans" if not gate else
                                          "Location pairing unverified" if not pin["Marker ID"] else
                                          "Save time unavailable" if not now else ""),
                       "scanGroup": pin["Category"], "scanPath": "/scan/" + ident, "values": values})
    return result


def update(data, section, path, value, expected, error):
    if section != SECTION or not re.fullmatch(r"/scan/[0-9a-f]{8}", path):
        raise error("bad_value", "Invalid scan selection")
    key = int(path[-8:], 16)
    if key not in KEYS:
        raise error("not_editable", "This record is outside the editable scan pool")
    save = featurelib.Save(data)
    text = save.text(coll.SEC)
    tables = coll._tables(text)
    positions = tables["U"]["pos"].get(key, [])
    if len(positions) != 1:
        raise error("stale_field", "Scan no longer has a unique save record")
    index = positions[0]
    stamp, flags = coll._entry(tables, "U", index)
    if expected != [str(stamp), flags]:
        raise error("stale_field", "The scan changed after it was loaded")
    if (stamp, flags) != (0, 0) and not (flags == coll.DONE and 0 < stamp <= 253402300799):
        raise error("not_editable", "Unsupported scan state")
    if not isinstance(value, str):
        raise error("bad_value", "Expected a UTC date or an empty scan")
    target = (0, 0)
    if value:
        try:
            date = datetime.strptime(value, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
            seconds = int(date.timestamp())
            if seconds <= 0 or utc_text(seconds) != value:
                raise ValueError
        except (OSError, ValueError, OverflowError) as exc:
            raise error("bad_value", "Invalid UTC scan time") from exc
        target = (seconds, coll.DONE)
    if target == (stamp, flags):
        return None, stamp, flags
    edits = {("U", col): {index: str(new).encode("ascii")}
             for col, old, new in zip((coll.K_TIME, coll.K_FLAGS), (stamp, flags), target) if old != new}
    save.set_text(coll.SEC, coll._write(text, tables, edits))
    built = save.build()
    checked = coll._tables(featurelib.Save(built).text(coll.SEC))
    if checked["U"]["pos"].get(key) != [index] or coll._entry(checked, "U", index) != target:
        raise error("write_failed", "Scan verification failed")
    return built, stamp, flags
