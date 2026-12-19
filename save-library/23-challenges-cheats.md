# 23 — Challenges & cheats

## Section

| Hash | Module |
|------|--------|
| `3000010d` | `challenges.SEC` |

## Catalog

`generated/challenges-full.json` — categories, cheats, tracker/unlock maps.

Rough sizes (engine): ~25 matched cheats, ~23 unmatched cheat ids, ~62 tracker/unlock pairs.

## How to

Prefer `challenges.apply` / `apply_cheats` / `apply_awards` over hand-editing packed unlock rows. Cheats share those state bits with weapon cosmetics. Bit 0 is the new diamond, so `state | 15` turns a seen entry (14) back into a new one (15).

Unmatched cheat IDs = hash ID work ([04](04-hash-identification.md)).

## Related catalogs

| File | Role |
|------|------|
| `generated/challenges-full.json` | Challenge categories / awards |
| `generated/sample-challenges-live.json` | Sample SARC0000 read |
| `generated/cheatdata-catalog.json` | Cheat table |
| `generated/trophydata-catalog.json` | Trophy definitions (+ sample) |
| `generated/completiondata-catalog.json` | Completion data helpers |

Range awards: `rangerewards` + [17](17-activities-races-ranges.md).
