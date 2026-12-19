# 20 — Records & stats (`SEC_STAT`)

## Section

| Hash | Constant |
|------|----------|
| `0635cbd9` | `money.SEC_STAT` |

## Catalog

All editor Specs (id, base, qual, owners, unit): 
`generated/records-stats-catalog.json` (~91 rows)

Use the [records and stats catalog](generated/records-stats-catalog.json) to look up stat definitions.

## Owners

| owner | Meaning |
|------:|---------|
| 0 | Total / orphan total row |
| 1 | Lucia |
| 2 | Jason |

Some lines are **total-only** in the save (no L/J rows): e.g. Times busted, packages/meteorites fenced. editor UI may still show empty L/J boxes.

## Orphan totals

If total ≠ L+J before edit, auto-sync may **not** rewrite owner-0. Force total explicitly (Example: runover 83, vehicleweapon 68 after L/J set).

## Wanted examples

| Spec id | Fields | Notes |
|---------|--------|-------|
| `evaded_l6` | `evadedwantedlevel` / `level6` | count per char |
| `wanted_time_l6` | `timeinwantedlevel` / `level6` | **milliseconds** (45 min = `2700000`) |

## Apply

```python
savedit.apply(b, {"stats": [
 {"group": "...", "row": n, "base": ..., "qual": ..., "owner": 1,
 "value": old, "newValue": new, "label": "..."},
]})
```

Resolve rows by matching joaat(base)/joaat(qual) via `savedit.stat_rows`. Prefer building changes from Specs in `records-stats-catalog.json`.

## Related

- Gym levels / bars / Professional / love → `levels`, `growth`, `player` (not always STAT rows)
- News read → `newsapp` (separate section)
- Shooting range scores → explore / range editors
