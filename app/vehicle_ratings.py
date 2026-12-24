"""Exact stock model ratings for the garage catalogue; no save edits."""

import csv
import json
import math
from functools import lru_cache
from pathlib import Path

import featurelib as fl


CATALOG = Path(__file__).with_name("vehicle-ratings.json")
METRICS = ("overall", "speed", "handling", "acceleration", "brakes")
GROUPS = {
    "AIRCRAFT": "Aircraft", "BIKES": "Bikes", "VANS": "Vans",
    "CARS_COUPE": "Coupes", "CARS_MUSCLE": "Muscle cars", "CARS_OFFROAD": "Off-road cars",
    "CARS_PICKUP": "Pickups", "CARS_SEDAN": "Sedans", "CARS_SPORT": "Sports cars",
    "CARS_SUPER": "Supercars", "CARS_SUV": "SUVs", "SERVICE_EMERGENCY": "Emergency",
    "SERVICE_INDUSTRIAL": "Industrial", "SERVICE_MILITARY": "Military",
    "SERVICE_TRANSPORT": "Transport", "SERVICE_TRUCKS": "Trucks", "SERVICE_UTILITY": "Utility",
    "": "Other models",
}


def build(source):
    result = {}
    with Path(source).open(encoding="utf8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            key = row["Model ID"]
            if key != f'{fl.h(row["Model"]):08x}' or key in result:
                raise ValueError(f"Invalid or repeated model {key}")
            category = GROUPS[row["Menu group"].removeprefix("PROG_VEHICLES_")]
            ratings = {surface.lower(): {metric: float(row[f"{surface} {metric}"])
                       for metric in METRICS} for surface in ("Road", "Offroad")}
            strength = float(row["Strength"])
            if not math.isfinite(strength) or strength < 0 or not all(math.isfinite(value) and value >= 0 for points in ratings.values() for value in points.values()):
                raise ValueError(f"Invalid rating {key}")
            result[key] = dict(group=category, strength=strength, **ratings)
    return result


@lru_cache(maxsize=1)
def catalog():
    return json.loads(CATALOG.read_text(encoding="utf8"))


if __name__ == "__main__":
    source = CATALOG.parent.parent / "local-knowledge/progress/vehicle-ratings.tsv"
    CATALOG.write_text(json.dumps(build(source), separators=(",", ":")), encoding="utf8")
