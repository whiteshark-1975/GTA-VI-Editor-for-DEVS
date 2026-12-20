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
| `generated/cheatdata-catalog.json` | Cheat table |
| `generated/trophydata-catalog.json` | Trophy definitions (+ sample) |
| `generated/completiondata-catalog.json` | Completion data helpers |

Range awards: `rangerewards` + [17](17-activities-races-ranges.md).

## Challenge objectives and saved counters

The editor compares the complete ordered ten-ID sequence per category to two observed saves before adding numbered objective hints. The eight engine titles take precedence. Additional labels are short guide-order hints based on [PowerPyx's challenges guide](https://www.powerpyx.com/gta-6-all-challenges-guide/), not newly confirmed hash pairs. A changed sequence gets no inferred hints. The hints omit some conditions. Use the in-game objective for the exact rules.

The eight category counters use the set ID as qualifier. The ninth is the unqualified total. All are story000 challengescompleted signed int32 values from 0 to 2,147,483,647. Each category page offers its own counter and the shared overall counter. A direct edit updates matching unfinished tracker scores only when the identity and prior score agree. The overall counter recalculates the challenge checklist line with the 70 objective cap. Counters do not grant reward items or complete objectives.

Complete uses the original engine action including linked counts. Stage completions acts only on enabled rows in the displayed list and goes through the normal Apply and reward preview. Keep counter and overlapping completion writes separate. The completed parameter no longer contains the original tracker state. Use Undo or a prior copy to recover it. Copying an incomplete parameter from another save could introduce a different baseline.
