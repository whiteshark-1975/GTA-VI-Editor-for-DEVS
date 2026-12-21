"""Display-only NPC references for exact, already editable outfit pieces."""
import csv
from functools import lru_cache
import hashlib
import io
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
INDEX = HERE / "wardrobe-npc-references.json"
if __name__ == "__main__":
    sys.path.insert(0, str(PROJECT / "save-library/engine"))

import charlooksnpc
import equip
import items
import tryonpieces


def _model_label(model, names):
    if model in names:
        return names[model]
    if re.fullmatch(r"[a-f0-9]{8}(?:[a-f0-9]{8})?", model):
        return "Unidentified model"
    # Use model words in the absence of an established name.
    words = model.split("_")
    if len(words) >= 5 and words[0] in ("a", "s", "g") and words[1] in ("f", "m") and words[2] == "x":
        words = words[4:]
    elif words[0] in ("cs", "csc", "css", "ig", "ie", "ex"):
        words = words[1:]
    words = [word for word in words if word not in ("mixed", "mid") and not word.isdecimal()]
    text = " ".join(words).replace("scubaboat", "scuba boat").replace("scubadiving", "scuba diving")
    return text.title() if text else "Unidentified model"


def generate(source):
    raw = source.read_bytes()
    base = f"{equip.BASE:08x}"
    pieces = {(p["id"], p["state"], p["drawable"]): p["who"]
              for p in tryonpieces.PIECES if p["id"] in items.TRY_ON and p["offered"]}
    names = {p[1]: p[4] for p in charlooksnpc.LOOKS}
    matches = {}
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter="\t")
    for row in reader:
        key, pack, drawable = row["Item"], row["Pack"], row["Drawable"]
        who = pieces.get((key, pack, drawable))
        if pack != base or who != {"female": "lucia", "male": "jason"}.get(row["Gender"]) or who is None:
            continue
        if items.TRY_ON[key]["who"] != who:
            continue
        npcs = row["NPCs"].split(" | ")
        if not any(npcs):
            continue
        previous = matches.setdefault(f"{who}/{key}/{pack}", [drawable, set()])
        if previous[0] != drawable:
            raise ValueError(f"Different drawables for {who}/{key}/{pack}")
        previous[1].update(npcs)
    records = {key: {"npcModels": sorted({_model_label(npc, names) for npc in npcs}),
                     "npcSearch": sorted(npc for npc in npcs if re.fullmatch(r"[a-z0-9_]+", npc)
                                         and not re.fullmatch(r"[a-f0-9]{8}(?:[a-f0-9]{8})?", npc))}
               for key, (_, npcs) in matches.items()}
    return (json.dumps({"source": source.name, "sha256": hashlib.sha256(raw).hexdigest(), "pieces": records},
                       ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


@lru_cache(maxsize=1)
def _load():
    try:
        index = json.loads(INDEX.read_bytes())
    except (OSError, ValueError):
        return {}
    pieces = index.get("pieces") if isinstance(index, dict) else None
    return pieces if isinstance(pieces, dict) else {}


def get(who, key, pack):
    return _load().get(f"{who}/{key}/{pack}", {})


if __name__ == "__main__":
    source = PROJECT / "save-library/sections/clothing/npc-drawables.tsv"
    if not source.is_file():
        source = PROJECT / "local-knowledge/progress/npc-drawables.tsv"
    INDEX.write_bytes(generate(source))
