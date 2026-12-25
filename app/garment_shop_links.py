"""Exact garment-to-shop labels from matching typed item pairs."""
from functools import lru_cache
import json
from pathlib import Path

import featurelib as fl
import items


@lru_cache(maxsize=1)
def catalog():
    rows=json.loads(Path(__file__).with_name("garment-shop-links.json").read_text(encoding="utf8"))
    for key,row in rows.items():
        item=items.ITEMS[int(key,16)]
        wearer=row["lookup"].split("_")[3]
        if (fl.h(row["lookup"])!=int(key,16) or item["k"]!="clothing" or item["c"]!={"fr1":"L","mr1":"J"}[wearer]
                or not row["label"] or type(row["observations"]) is not int or row["observations"]<1):
            raise ValueError("Invalid garment shop attribution")
    return rows


def label(key):
    return catalog().get(key,{}).get("label")


def labels():
    return sorted({row["label"] for row in catalog().values()},key=str.casefold)
