"""Reproduce an isolated, measured card pickup inside Persistence."""

import hashlib
import re
import secrets

import card_world as world

fl = world.fl
GUIDS = "$0xf4d28191"
CLEAR = "$0x1abb83d2"
EXPIRATION = "$0xba974a88"
GUID = "$0xd8cbe729"
CLEAR_INDEX = "$0xfdc448ec"
EXPIRATION_INDEX = "$0x041e46a6"
ABSENT = 65535
PATH = "card-world-transfer"
CLOCK = {"$0xc8893d05": 23, "$0xfb8c5018": 59, "$0xae65d6cb": 59}


class TransferError(ValueError):
    pass


def require(condition, detail):
    if not condition:
        raise TransferError(detail)


def persistence(save):
    require(sum(entry[0] == world.SECTION for entry in save.ents) == 1,
            "The save must have exactly one Persistence section.")
    text = save.text(world.SECTION)
    data = fl.payload(text, world.SECTION)
    arrays = [data[key] for key in (GUIDS, CLEAR, EXPIRATION)]
    require(all(type(rows) is list and len(rows) <= ABSENT for rows in arrays),
            "Invalid Persistence arrays.")
    return text, data, arrays


def links(arrays):
    guides, clear, expiration = arrays
    result = {}
    seen = (set(), set())
    for guide in guides:
        ident = guide[GUID]
        require(type(ident) is int and ident not in result, "Invalid or duplicate Persistence GUID.")
        values = []
        for key, rows, used in zip((CLEAR_INDEX, EXPIRATION_INDEX), (clear, expiration), seen, strict=True):
            index = guide[key]
            require(type(index) is int and (index == ABSENT or 0 <= index < len(rows) and index not in used),
                    "Persistence contains an invalid or shared reference index.")
            if index != ABSENT:
                used.add(index)
            values.append(None if index == ABSENT else rows[index])
        result[ident] = ({k: v for k, v in guide.items() if k not in (CLEAR_INDEX, EXPIRATION_INDEX)}, *values)
    return result


def array(text, key):
    start, end = fl.walk(text, fl.CODE, fl.key(world.SECTION), key)
    return (start, end), [text[a:b] for a, b in fl.elements(text, start)]


def without_row(rows, index):
    return rows[:index] + rows[index + 1:]


def mask_capture_fields(text, data, arrays):
    fields = [(span, b"[]") for span, _ in arrays]
    for key, maximum in CLOCK.items():
        if key in data:
            require(type(data[key]) is int and 0 <= data[key] <= maximum,
                    "The capture contains an invalid game clock.")
            fields.append((fl.walk(text, fl.CODE, fl.key(world.SECTION), key), b"0"))
    for (start, end), value in sorted(fields, reverse=True):
        text = fl.splice(text, start, end, value)
    return text


def transfer(before, capture):
    source, donor = fl.Save(before), fl.Save(capture)
    old_text, old_data, previous = persistence(source)
    new_text, new_data, observed = persistence(donor)
    before_links, after_links = links(previous), links(observed)
    additions = after_links.keys() - before_links.keys()
    require(len(additions) == 1 and before_links.keys() <= after_links.keys(),
            "The capture must add exactly one pickup and keep every existing Persistence GUID.")
    ident = next(iter(additions))
    require(all(entry == after_links[key] for key, entry in before_links.items()),
            "The capture changed an existing Persistence record.")
    catalog = world.catalog()
    card = catalog.get(ident)
    require(card and card[1] and sum(row[1] == card[1] for row in catalog.values()) == 1
            and world.evidence(donor).get(ident) == world.RECORDED,
            "The added record has no unique verified card, prop and position match.")
    old_guid, old_clear, old_expiry = previous
    new_guid, new_clear, new_expiry = observed
    guid_at = next(i for i, guide in enumerate(new_guid) if guide[GUID] == ident)
    clear_at, expiry_at = (new_guid[guid_at][key] for key in (CLEAR_INDEX, EXPIRATION_INDEX))
    require([row[GUID] for row in old_guid] == [row[GUID] for row in without_row(new_guid, guid_at)]
            and without_row(new_clear, clear_at) == old_clear
            and (new_expiry if expiry_at == ABSENT else without_row(new_expiry, expiry_at)) == old_expiry,
            "The three Persistence arrays contain changes beyond the captured pickup.")
    names = (GUIDS, CLEAR, EXPIRATION)
    old_arrays, new_arrays = ([array(text, key) for key in names] for text in (old_text, new_text))
    require(mask_capture_fields(old_text, old_data, old_arrays) == mask_capture_fields(new_text, new_data, new_arrays),
            "The capture contains unrelated Persistence changes.")
    old_text_copy = old_text
    guide_rows = old_arrays[0][1]
    changed = {"guid": 0, "clear": 0, "expiration": 0}
    for i, guide in enumerate(old_guid):
        record = guide_rows[i]
        for key, inserted, count_key in ((CLEAR_INDEX, clear_at, "clear"), (EXPIRATION_INDEX, expiry_at, "expiration")):
            index = guide[key]
            if index != ABSENT and inserted != ABSENT and index >= inserted:
                start, end = fl.walk(record, key)
                require(record[start:end] == str(index).encode("ascii"), "Unexpected reference encoding.")
                record = fl.splice(record, start, end, str(index + 1).encode("ascii"))
                changed[count_key] += 1
        changed["guid"] += record != guide_rows[i]
        guide_rows[i] = record
    for (_, rows), (_, captured), index in zip(old_arrays, new_arrays, (guid_at, clear_at, expiry_at), strict=True):
        if index != ABSENT:
            rows.insert(index, captured[index])
        require(rows == captured, "The capture contains additional changes inside a Persistence record.")
    for (start, end), rows in sorted(old_arrays, reverse=True):
        old_text = fl.splice(old_text, start, end, b"[" + b",".join(rows) + b"]")
    source.set_text(world.SECTION, old_text)
    checked = fl.Save(source.build())
    require(persistence(checked)[2] == observed and world.evidence(checked).get(ident) == world.RECORDED,
            "The reconstructed pickup did not verify.")
    return old_text_copy, old_text, dict(card=card[2], position=card[3:],
                                        referenceChanges=changed, preservedGuids=len(before_links),
                                        capturedExpiration=expiry_at != ABSENT)


def prepare(editor, before, capture, error):
    try:
        old, replacement, summary = transfer(before, capture)
    except TransferError as exc:
        raise error("not_editable", str(exc)) from exc
    except (fl.FeatureError, OSError, TypeError, KeyError, ValueError, IndexError, AttributeError) as exc:
        raise error("not_editable", "Choose a readable decrypted after-pickup save with valid Persistence data.") from exc
    token = secrets.token_hex(24)
    editor.card_world_transfer = (token, hashlib.sha256(before).hexdigest(), old, replacement, summary)
    return dict(summary, token=token)


def apply(editor, stage, revision, change, error):
    token = change["value"]
    plan = getattr(editor, "card_world_transfer", None)
    if (type(token) is not str or not re.fullmatch(r"[a-f0-9]{48}", token) or plan is None
            or plan[:2] != (token, revision) or change["expected"] != revision):
        raise error("stale_field", "The pickup review expired. Choose the capture and review it again.")
    _, _, old, replacement, summary = plan
    if stage._save.text(world.SECTION) != old:
        raise error("stale_field", "Another pending edit changes Persistence. Apply it separately and review the capture again.")
    save = fl.Save(stage.working_path.read_bytes())
    save.set_text(world.SECTION, replacement)
    built = save.build()
    stage._commit(built, "studio", PATH, "World pickup · " + summary["card"], None, summary)
    return "World pickup recorded · " + summary["card"]
