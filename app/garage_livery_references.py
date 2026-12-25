"""Read-only decal evidence for exact same-model installed vehicle words."""
from collections import defaultdict
import csv
from functools import lru_cache
import hashlib
import io
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
GARAGE_SOURCES = HERE.parent / "save-library/sections/garage"
INDEX = HERE / "garage-livery-references.json"
STYLE_INDEX = HERE / "garage-style-references.json"
HASH32 = re.compile(r"[0-9a-f]{8}")


def _source_rows(name):
    raw = (GARAGE_SOURCES / name).read_bytes()
    text = io.StringIO(raw.decode("utf-8-sig"), newline="")
    return list(csv.DictReader(text, delimiter="\t")), hashlib.sha256(raw).hexdigest()


def _triple(model, part, slot):
    keys = (model.lower(), part.lower(), slot.lower())
    return keys if all(HASH32.fullmatch(key) for key in keys) else None


def _label(text, fallback):
    text = text.strip()
    return text if text and not HASH32.fullmatch(text.lower().removeprefix("0x")) else fallback


def slot_catalog(options):
    groups = defaultdict(list)
    positions = defaultdict(set)
    for row in options:
        identity = _triple(row["Model32"], row["Part32"], row["Slot32"])
        if identity:
            model, part, slot = identity
            positions[model, part].add(slot)
            groups[model, slot].append(row)
    slots = defaultdict(list)
    for (model, slot), rows in groups.items():
        title = _label(rows[0]["Slot label"], "")
        if not title or rows[0]["Internal slot"] in {"tyres", "tyres_rear"}:
            continue
        choices = {}
        members = set()
        for row in rows:
            part = row["Part32"].lower()
            members.add(part)
            name = _label(row["Part label"], "")
            if name and len(positions[model, part]) == 1:
                choices[part] = name
        if len(choices) > 1 and len(set(choices.values())) == len(choices):
            slots[model].append(dict(slotLabel=title, options=choices, members=sorted(members)))
    return slots


def generate():
    options, options_digest = _source_rows("garage-options.tsv")
    rules, rules_digest = _source_rows("livery-rules.tsv")
    by_key = defaultdict(list)
    for row in rules:
        identity = _triple(row["model"], row["part"], row["slot"])
        if identity:
            by_key[identity].append(row)
    result = defaultdict(lambda: defaultdict(list))
    for row in options:
        identity = _triple(row["Model32"], row["Part32"], row["Slot32"])
        matches = by_key.get(identity, [])
        if not matches or row["Matching livery rows"] != str(len(matches)):
            continue
        model, part, _ = identity
        fallback = row["Internal slot"].replace("_", " ").strip().capitalize() or "Exterior detail"
        slot = _label(row["Slot label"], fallback)
        label = _label(row["Part label"], slot)
        configs = row["Factory configurations"].split()
        if configs and not all(re.fullmatch(r"[0-9]+", config) for config in configs):
            continue
        layers = {rule["layer"] for rule in matches if rule["layer"]}
        if not all(re.fullmatch(r"[0-9]+", layer) for layer in layers):
            continue
        result[model][part].append({
            "label": label,
            "slotLabel": slot,
            "ruleRows": len(matches),
            "requiredRows": sum(bool(rule["required"].strip()) for rule in matches),
            "blockedRows": sum(bool(rule["blocked"].strip()) for rule in matches),
            "layers": sorted(map(int, layers)),
            "factoryConfigurations": sorted({int(config) for config in configs}),
        })
    # A saved part word lacks the source's slot field. Retain only unambiguous groups.
    models = {
        model: {part: rows[0] for part, rows in parts.items() if len(rows) == 1}
        for model, parts in result.items()
        if any(len(rows) == 1 for rows in parts.values())
    }
    data = {"sources": {"garage-options.tsv": options_digest, "livery-rules.tsv": rules_digest},
            "models": models, "slots": slot_catalog(options)}
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")


@lru_cache(maxsize=1)
def _index():
    try:
        index = json.loads(INDEX.read_bytes())
    except (OSError, ValueError):
        return {}
    return index if isinstance(index, dict) else {}


def _load():
    models = _index().get("models")
    return models if isinstance(models, dict) else {}

@lru_cache(maxsize=1)
def source_styles():
    try:
        data=json.loads(STYLE_INDEX.read_bytes()).get("models",{})
        return data if isinstance(data,dict) else {}
    except (OSError,ValueError,TypeError):
        return {}

def installed_options(model, words):
    choices = {}
    for group in _index().get("slots", {}).get(model, []):
        members = set(group["members"])
        hits = [i for i, word in enumerate(words) if word in members]
        if len(hits) == 1 and words[hits[0]] in group["options"]:
            choices[hits[0]] = dict(slotLabel=group["slotLabel"], options=group["options"])
            styles={key:source_styles().get(model,{}).get(key) for key in group["options"]}
            styles={key:value for key,value in styles.items() if value}
            if styles:choices[hits[0]]["optionStyles"]=styles
    return choices


def installed(model, words):
    references = _load().get(model, {})
    if not isinstance(references, dict):
        return {}
    styles=source_styles().get(model,{})
    return {i: {**references[word],**({"sourceStyles":styles[word]} if word in styles else {})}
            for i, word in enumerate(words) if isinstance(references.get(word), dict)}


if __name__ == "__main__":
    INDEX.write_bytes(generate())
