"""Native primary shop colours, joined by exact item ID."""
import json
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def catalog():
    rows = json.loads(Path(__file__).with_name("item-shop-swatches.json").read_text(encoding="utf8"))
    for key,row in rows.items():
        packed = int(row["packed"],16)
        alpha = packed >> 24
        colour = f"#{packed&255:02x}{packed>>8&255:02x}{packed>>16&255:02x}" if alpha else None
        if row["alpha"] != alpha or row["rgb"] != colour:
            raise ValueError(f"Invalid shop swatch {key}")
    return rows


def get(key):
    row = catalog().get(key)
    return None if row is None else {"rgb":row["rgb"],"alpha":row["alpha"]}
