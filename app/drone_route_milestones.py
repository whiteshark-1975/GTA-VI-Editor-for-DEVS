"""Source-derived drone route comparisons, with no pool-writing operations."""
from functools import lru_cache
import json
from pathlib import Path

import activities2 as a
import race_results as rr


@lru_cache(maxsize=1)
def catalog():
    rows = json.loads(Path(__file__).with_name("drone-route-identities.json").read_text(encoding="utf8"))
    identities = {(r["owner"], r["qualifier"]): int(r["content"]) for r in rows}
    if (len(rows) != len(identities) or len(identities) != 42 or set(identities.values()) != set(a.DRONE_CONTENT)
            or set(identities) != {(o, r) for o in a.DRONE_VENUES for r in a.DRONE_ROUTES}):
        raise ValueError("Invalid drone route identities")
    return identities


def snapshot(save):
    """Keep absent pools, absent rows and ambiguous records distinguishable."""
    state, data = rr._read(rr._pool_index, save)
    matches = []
    records = None
    if data is not None:
        text, offsets = data
        matches = offsets.get(a.DRONE_POOL_ID, [])
        if len(matches) == 1:
            state, records = rr._read(rr._milestones, text, matches[0], a.DRONE_POOL_ID,
                                      {a.FINISHED: "Finished", a.PASSED_BRONZE: "Par beaten"})
        else:
            state = "ambiguous" if matches else "absent"
    by_id = {int(r["id"]): r for r in records or []}
    result = {}
    for key, content in catalog().items():
        row = by_id.get(content)
        if state != "available":
            result[key] = dict(state="no-pool" if state == "absent" else "unknown", finished=None, par=None)
        elif row is None:
            result[key] = dict(state="no-record", finished=False, par=False)
        elif row["state"] != "verified":
            result[key] = dict(state="unknown", finished=None, par=None)
        else:
            result[key] = dict(state="recorded", finished="Finished" in row["places"], par="Par beaten" in row["places"])
    return result


def compare(record, stats_state):
    result = dict(record or {"state": "unknown", "finished": None, "par": None})
    if type(stats_state) is int and stats_state in (0, 1, 3) and result["finished"] is not None:
        result["comparison"] = "match" if (result["finished"], result["par"]) == (stats_state != 0, stats_state == 3) else "different"
    else:
        result["comparison"] = "unknown"
    return result
