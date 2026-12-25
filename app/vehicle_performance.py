"""Source vehicle performance parameters, indexed by exact model identity."""
import json
import math
from functools import lru_cache
from pathlib import Path

import featurelib as fl

PARAMETERS=("topSpeed","accelZeroTwenty","accelZeroSixty","brakingSixtyZero",
            "turnRadius","maxGforceLateral","maxGforceSteering",
            "idlePitchAngle","buoyancyOffsetZ","takeOffSpeed")


@lru_cache(maxsize=1)
def catalog():
    rows=json.loads(Path(__file__).with_name("vehicle-performance.json").read_text(encoding="utf8"))
    for key,row in rows.items():
        if key!=f"{fl.h(row['model'].lower()):08x}" or row["surface"] not in ("water","nonWater"):
            raise ValueError(f"Unexpected performance identity {key}")
        if not all(type(row[p]) in (int,float) and math.isfinite(row[p]) for p in PARAMETERS):
            raise ValueError(f"Invalid source parameters {key}")
    return rows
