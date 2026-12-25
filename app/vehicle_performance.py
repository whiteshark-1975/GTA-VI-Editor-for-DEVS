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





HANDLING_PARAMETERS = ("mass", "brake_force", "steering_lock", "drive_bias_front")





@lru_cache(maxsize=1)

def handling_catalog():

    rows = json.loads(Path(__file__).with_name("vehicle-handling-reference.json").read_text(encoding="utf8"))

    for key, row in rows.items():

        if row["model"] and key != f"{fl.h(row['model'].lower()):08x}":

            raise ValueError(f"Unexpected handling identity {key}")

        if not all(type(row[p]) in (int, float) and math.isfinite(row[p])

                   for p in HANDLING_PARAMETERS if p in row):

            raise ValueError(f"Invalid handling parameters {key}")

    return {key: row for key, row in rows.items() if row["model"]}





# Exact observed preset and model joins from vehicle-preset-save-observations.tsv

# and vehicle-modelset-preset-recipe-links.tsv. These have no validated rebuild.

OBSERVED_PRESET_NAMES = {

    ("440851d8", "6996f73d"): "Street Racers · filler style",

    ("440851d8", "4b45d516"): "Gellhorn Racers · filler style 2",

}

