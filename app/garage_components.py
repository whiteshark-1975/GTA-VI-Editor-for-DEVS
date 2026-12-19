"""Compiled subset of the shared name table. Rebuild with generate_vehicle_names.py."""
import json
from pathlib import Path
import zlib

def load():
    data, candidates = json.loads(zlib.decompress(Path(__file__).with_name("vehicle_names.zlib").read_bytes()))
    return {int(k,16):v for k,v in data.items()}, frozenset(candidates)

NAMES, CANDIDATES = load()
