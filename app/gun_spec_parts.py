"""Engine-compatible standard kit pairs and parts-only source configurations."""
from functools import lru_cache
import json
from pathlib import Path
import re
import items

HERE=Path(__file__).resolve().parent
HEX=re.compile(r"[0-9a-f]{8}")


@lru_cache(maxsize=1)
def compatible_pairs():
    try:rows=json.loads((HERE/"weapon-spec-pairs.json").read_text(encoding="utf8"))
    except (OSError,ValueError):return frozenset()
    result=set()
    for sig in rows:
        fields=sig.split("/")
        if len(fields)!=4 or not all(HEX.fullmatch(k) for k in fields):continue
        weapon,kit,slot,item=fields
        meta=items.ITEMS.get(int(item,16),{})
        if (items.GUNS.get(int(weapon,16),{}).get("kit")==kit and meta.get("k") in ("attachment","finish")
                and weapon in meta.get("g",()) and (meta.get("gs") or {}).get(weapon,meta.get("s"))==slot):
            result.add(sig)
    return frozenset(result)


@lru_cache(maxsize=1)
def presets():
    try:rows=json.loads((HERE/"weapon-spec-presets.json").read_text(encoding="utf8"))
    except (OSError,ValueError):return []
    approved=compatible_pairs();result=[];counts={}
    for row in rows:
        weapon,kit=row["weapon"],row["kit"]
        if items.GUNS.get(int(weapon,16),{}).get("kit")!=kit:continue
        if not row["parts"] or any(f"{weapon}/{kit}/{slot}/{item}" not in approved for slot,item in row["parts"].items()):continue
        counts[weapon]=counts.get(weapon,0)+1
        # Source IDs have no verified user-facing labels. Use an ordinal and
        # retain the exact source identity for search-independent provenance.
        result.append(dict(row,label=f"Parts configuration {counts[weapon]:02d}",sources=[row["source"]]))
    return result
