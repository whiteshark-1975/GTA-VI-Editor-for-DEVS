# 24 — Fog of war

## Section

| Hash | Name |
|------|------|
| `6ac593ca` | FogOfWar |

## Data

| File | Contents |
|------|----------|
| `generated/fog-meta.json` | SEC + CELLS (837) / NAMED (52) counts |
| `generated/fog-named.json` | Named fog regions |

Engine: `fog.py`, `fogdata.py`, `fogleave.py`

## World → Map discovery

The [individual Visited controls](sections/map/region-visits-fields.tsv) resolve by story owner, region ID and boolean type. Toggling one flag does not change fog or activities. A visited region that remains hidden may differ from normal play. A missing or ambiguous flag cannot be edited here.

The map list and the 52 Total `discoveredmapregion` booleans are separate. The editor's bulk action calls `fog.apply(raw, "known")`. It appends missing known entries and sets existing false visit flags to true. A fully visible map can still have unvisited regions. The Chapter 4 Company Cars checkpoint had zero missing entries and 10 visits. Applying the action on a copy took visits to 52, left the map list intact and produced no further change on a second pass. This does not verify a console trophy.

## How to

Use `fog.apply` / leave helpers — do not hand-edit cell bitfields unless you know the layout. Clearing fog early can spoil exploration; document intent when reproducing a 100% map reveal.
