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

## Reading the field inventory

[Field index](sections/stats/field-index.tsv) lists 23,760 distinct STAT addresses in the bundled reference. Count each owner, base and qualifier combination once. Where two screens share a field, the Route column lists both. For example, Pinhole under Cheats and successful hits with a partner under Gangs point to one value. A section table can therefore have fewer rows than controls visible in that section.

| Evidence | Addresses | Meaning |
| --- | ---: | --- |
| Control | 23,302 | A corresponding control was found while reading the sample. This includes grouped operations. |
| Linked control | 38 | A character operation maintains the related stat. |
| Read only | 179 | The editor presents a saved fact without an independent write. |
| No direct match | 241 | See [unmatched fields](sections/stats/unmatched-fields.tsv) for remaining identities. Verify the owner and qualifier against gameplay before assigning a name. |

This inventory covers one save's STAT section. It does not measure other script sections or prove console persistence. The 61 cheat switches, for instance, live outside this table. See [Challenges and Cheats](23-challenges-cheats.md).
