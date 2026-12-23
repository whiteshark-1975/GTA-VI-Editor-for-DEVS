"""Apply the audited card world records to a decrypted story save in memory."""

import json
import math
import struct
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT.parent / "save-library" / "engine"
if ENGINE.is_dir():
    sys.path.insert(0, str(ENGINE))

import card_world_transfer as transfer

fl = transfer.fl
WORLD = transfer.world.SECTION
COLLECTIBLES = 0xe4fcc5fa
INFINITE = "$0xa474d047"
KEYS = "$0x2c99b768"
FOUND = "$0x69e24cfe"
PROP = "$0x00e97e62"
POSITION = "$0x0c928991"
ARRAYS = (transfer.GUIDS, transfer.CLEAR, transfer.EXPIRATION)
ABSENT = transfer.ABSENT


class PatchError(ValueError):
    """A save or the bundled card records could not be verified."""


def require(condition, message):
    if not condition:
        raise PatchError(message)


@lru_cache(maxsize=1)
def _resource():
    return json.loads((ROOT / "card_hotfix_data" / "cards.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _data():
    try:
        data = _resource()
        records = {}
        for guid, guide, clear, expiration, _source_sha in data["world"]:
            require(guid not in records and json.loads(guide)[transfer.GUID] == guid,
                    "The bundled card GUIDs are inconsistent.")
            records[guid] = (guide.encode("ascii"), clear.encode("ascii"),
                             None if expiration is None else expiration.encode("ascii"))
        count_only = frozenset(data["count_only"])
        require(len(records) == 467 and len(count_only) == len(data["count_only"]) == 13,
                "The bundled card list is incomplete.")
        return records, count_only
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise PatchError("The bundled card records could not be loaded.") from exc


@lru_cache(maxsize=1)
def pickup_ids():
    records, fallbacks = _data()
    try:
        by_card = {int(key, 16): int(guid, 16) for key, guid in _resource()["world_by_card"].items()}
        require(len(by_card) == len(records) and set(by_card.values()) == records.keys()
                and by_card.keys().isdisjoint(fallbacks), "The bundled card mappings are inconsistent.")
        return by_card, fallbacks
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise PatchError("The bundled card mappings could not be loaded.") from exc


def _read(raw):
    require(len(raw) >= 16 and raw[:4] == b"JSAV", "Choose a decrypted GTA VI JSAV save.")
    count = sum(struct.unpack_from("<II", raw, 8))
    require(0 < count <= (len(raw) - 16) // 20, "The save has an invalid section directory.")
    previous_end = 16 + 20 * count
    for _, _, _, offset, size in struct.iter_unpack("<IIIII", raw[16:previous_end]):
        require(previous_end <= offset and 0 < size and offset + size <= len(raw),
                "The save has an invalid section boundary.")
        previous_end = offset + size
    require(not any(raw[previous_end + 4:]), "The save has unrecognized trailing data.")
    return fl.Save(raw)


def _compatible_clear(current, expected):
    if not isinstance(current, dict):
        return False
    try:
        position = [current[POSITION]["$" + axis] for axis in "xyz"]
        return (current[PROP]["$data"] == expected[PROP]["$data"]
                and all(type(value) in (float, int) for value in position)
                and math.dist(position, [expected[POSITION]["$" + axis] for axis in "xyz"]) < 0.001)
    except (KeyError, TypeError):
        return False


def _link(guide, key, index):
    start, end = fl.walk(guide, key)
    return fl.splice(guide, start, end, str(index).encode("ascii"))


def _append_row(rows, token):
    require(len(rows) < ABSENT, "The save has no space for additional Persistence records.")
    index = len(rows)
    rows.append(token)
    return index


def _world(save, records, summary):
    text, _, arrays = transfer.persistence(save)
    original_links = transfer.links(arrays)
    indices = {row[transfer.GUID]: index for index, row in enumerate(arrays[0])}
    spans = [transfer.array(text, key) for key in ARRAYS]
    guides, clears, expirations = [tokens for _, tokens in spans]
    for guid, (donor_guide, donor_clear, donor_expiry) in records.items():
        existing = original_links.get(guid)
        if existing and _compatible_clear(existing[1], json.loads(donor_clear)):
            summary["world_present"] += 1
            continue
        if existing:
            index = indices[guid]
            row = arrays[0][index]
            guide = guides[index]
            clear_at = row[transfer.CLEAR_INDEX]
            expiry_at = row[transfer.EXPIRATION_INDEX]
            summary["world_repaired"] += 1
        else:
            guide = donor_guide
            clear_at = expiry_at = ABSENT
            summary["world_added"] += 1

        if clear_at == ABSENT:
            clear_at = _append_row(clears, donor_clear)
        else:
            clears[clear_at] = donor_clear
        if expiry_at == ABSENT and donor_expiry is not None:
            expiry_at = _append_row(expirations, donor_expiry)
        guide = _link(_link(guide, transfer.CLEAR_INDEX, clear_at), transfer.EXPIRATION_INDEX, expiry_at)
        if existing:
            guides[index] = guide
        else:
            _append_row(guides, guide)

    if summary["world_added"] or summary["world_repaired"]:
        for (start, end), rows in sorted(spans, reverse=True):
            text = fl.splice(text, start, end, b"[" + b",".join(rows) + b"]")
    return text, original_links


def _count_table(text):
    path = (fl.CODE, fl.key(COLLECTIBLES), INFINITE)
    keys_start, _ = fl.walk(text, *path, KEYS)
    found_start, _ = fl.walk(text, *path, FOUND)
    _, keys = fl.typed_values(text, keys_start)
    span, counts = fl.typed_values(text, found_start)
    require(span is not None and len(keys) == len(counts), "The save has invalid collectible count columns.")
    return span, [int(key) & fl.M32 for key in keys], counts


def _counts(text, fallbacks, summary):
    (start, end), keys, counts = _count_table(text)
    indices = {key: index for index, key in enumerate(keys) if key in fallbacks}
    require(len(indices) == len(fallbacks) and sum(key in fallbacks for key in keys) == len(fallbacks),
            "The save does not contain a unique count for each fallback card.")
    for index in indices.values():
        count = int(counts[index])
        require(count >= 0, "The save has a negative card count.")
        if count == 0:
            counts[index] = b"1"
            summary["counts_raised"] += 1
        else:
            summary["counts_present"] += 1
    return fl.splice(text, start, end, b",".join(counts)) if summary["counts_raised"] else text


def pickup_status(save):
    """Return verified pickup states by collectible ID for the collection view."""
    records, _ = _data()
    by_card, fallbacks = pickup_ids()
    states = {}
    read_errors = (fl.FeatureError, ValueError, TypeError, KeyError, IndexError)
    try:
        links = transfer.links(transfer.persistence(save)[2])
        states.update({
            key: guid in links and _compatible_clear(links[guid][1], json.loads(records[guid][1]))
            for key, guid in by_card.items()
        })
    except read_errors:
        pass
    try:
        _, keys, values = _count_table(save.text(COLLECTIBLES))
        results = {}
        for key, value in zip(keys, values, strict=True):
            if key in fallbacks:
                results[key] = None if key in results else int(value) > 0
        states.update(results)
    except read_errors:
        pass
    return states


def patch(raw: bytes, *, card_keys=None) -> tuple[bytes, dict]:
    """Apply all audited pickup records, or only records for the supplied collectible IDs."""
    records, fallbacks = _data()
    if card_keys is not None:
        by_card, all_fallbacks = pickup_ids()
        selected = set(card_keys)
        require(selected <= by_card.keys() | all_fallbacks, "A selected card has no bundled pickup method.")
        guids = {by_card[key] for key in selected if key in by_card}
        records = {guid: row for guid, row in records.items() if guid in guids}
        fallbacks = selected & all_fallbacks
    summary = dict(world_added=0, world_repaired=0, world_present=0, counts_raised=0, counts_present=0)
    try:
        save = _read(raw)
        require(sum(entry[0] == COLLECTIBLES for entry in save.ents) == 1,
                "The save must have exactly one Collectibles section.")
        if records:
            world_text, old_links = _world(save, records, summary)
        if fallbacks:
            counts_text = _counts(save.text(COLLECTIBLES), fallbacks, summary)
        summary["changed"] = bool(summary["world_added"] or summary["world_repaired"] or summary["counts_raised"])
        if not summary["changed"]:
            for section in save.secs:
                json.loads(section)
            return raw, summary

        if records:
            save.set_text(WORLD, world_text)
        if fallbacks:
            save.set_text(COLLECTIBLES, counts_text)
        output = save.build()
        checked = _read(output)
        require(checked.secs == save.secs and checked.gaps == save.gaps and checked.tail == save.tail,
                "The rebuilt save changed data outside the requested edits.")
        if records:
            new_links = transfer.links(transfer.persistence(checked)[2])
            require(all(new_links.get(guid) == link for guid, link in old_links.items() if guid not in records)
                    and all(guid in new_links and _compatible_clear(new_links[guid][1], json.loads(row[1]))
                            for guid, row in records.items()),
                    "The rebuilt save did not preserve the expected Persistence links.")
        if fallbacks:
            _, keys, values = _count_table(checked.text(COLLECTIBLES))
            require(all(int(value) >= 1 for key, value in zip(keys, values, strict=True) if key in fallbacks),
                    "The rebuilt save did not retain the requested found counts.")
        return output, summary
    except PatchError:
        raise
    except transfer.TransferError as exc:
        raise PatchError(str(exc)) from exc
    except (fl.FeatureError, fl.money.SaveError, ValueError, KeyError, TypeError, IndexError, struct.error) as exc:
        raise PatchError("The save could not be edited and verified as a decrypted GTA VI story save.") from exc
