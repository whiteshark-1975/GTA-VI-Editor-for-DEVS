"""Edit one verified story-owned region visit flag, independent of fog."""
import json

import category_views
import featurelib as fl
import fog


SECTION = f"{fl.STATS:08x}"
PREFIX = "/region-visit/"
MODE = "region_visit"
READ_ERRORS = (fl.money.SaveError, ValueError, TypeError, KeyError, IndexError)


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise fl.FeatureError("protected", "The stats contain duplicate fields.")
    return result


def fields(save, path_for):
    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        return {}
    text = save.text(fl.STATS)
    try:
        root = json.loads(text, object_pairs_hook=_unique)[fl.CODE][fl.key(fl.STATS)]
        stats = fl.Stats(text)
        repeated = category_views.duplicate_stat_keys(stats)
    except READ_ERRORS:
        return {}
    story = fl.h(fl.STORY)
    result = {}
    for name, qualifier in fog.REGION_ID.items():
        if name not in fog.PLACE or (fog.VISITED, qualifier, story) in repeated:
            continue
        row = stats.row(fog.VISITED, qualifier, story)
        if row is not None and row["type"] == "bool" and type(row["value"]) is bool:
            result[name] = dict(section=SECTION, path=PREFIX + name, mode=MODE, type="boolean", label="Visited",
                                region=name, recordName=fog.PLACE[name], value=row["value"], expected=row["value"],
                                sourcePath=path_for(root, row["group"], row["row"]))
    return result


def update(editor, section, path, value, expected, error):
    if (section != SECTION or not isinstance(path, str) or not path.startswith(PREFIX)
            or type(expected) is not bool or type(value) is not bool):
        raise error("bad_value", "Select a named region's Visited checkbox.")
    name = path.removeprefix(PREFIX)
    original = editor.working_path.read_bytes()
    save = fl.Save(original)
    record = fields(save, editor._stat_value_path).get(name)
    if not record or record["value"] is not expected:
        raise error("stale_field", "The region visit changed or could not be verified. Reload World.")
    if value is expected:
        return {"changed": False, "value": value}
    text = save.text(fl.STATS)
    tokens = record["sourcePath"].split("/")[1:]
    start, end = editor._locate(text, tokens)
    if text[start:end] != (b"true" if expected else b"false"):
        raise error("stale_field", "The saved visit flag changed. Reload World.")
    save.set_text(fl.STATS, fl.splice(text, start, end, b"true" if value else b"false"))
    built = save.build()
    checked = fl.Save(built)
    after = fields(checked, editor._stat_value_path).get(name)
    if checked.secs != save.secs or not after or after["value"] is not value:
        raise error("write_failed", "The region visit edit could not be verified.")
    if editor.working_path.read_bytes() != original:
        raise error("stale_field", "The working save changed. Reload World.")
    editor._commit(built, section, path, record["recordName"] + " · Visited", expected, value)
    return {"changed": True, "value": value, "history": editor._history[-1]}
