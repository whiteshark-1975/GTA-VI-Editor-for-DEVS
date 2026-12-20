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

## Cheat menu editing and related records

Player 10, Combat 11, Spawn Vehicle 21, Environment 3 and Screen Filter 16 give 61 saved switches. Three Screen Filter rows also expose an independent partner counter when available. The switches only change their own unlock records. Story access, achievement trackers, vehicles, discovery and the partner stats stay separate. A stored switch alone cannot prove menu visibility.

Locked, Unlocked and Tracker differs filter the applied records. Unlock all uses visible eligible rows, leaving hidden rows and existing drafts untouched. Show sequences expands the visible controls. Spawn photos reuse 18 exact normalized vehicle names. No alias is assumed for the inflatable flamingo, Stanier G2 Taxi or Brimstone Golfer.

Compare navigates to a unique saved switch. Changes to a uniquely paired tracker can open the corresponding switch for inspection without editing the tracker. Super Jump is outside the 61 and has a separate switch on Player. Powdered Sugar links to the three C0-B8 scans. This link is navigation only.

## Saved objective trackers

The numbered strip jumps to any objective. Saved, staged and remaining states use separate labels. Restore pending applies to completion drafts in the displayed list. Stage skips objectives with tracker drafts. Restore tracker resets only the scores on that objective.

Company Cars supplied these eleven saved fields. The challenge section stores them under pSaveParam or its saveParams children. The source reference is scoped to story000. The signature must match the category, ordinal, challenge ID, parameter type, source and underlying Stats storage. Integer, float and boolean parameter types are 3423802967, 1716046905 and 1108273321. A boolean tracker is independent of the source count and the checkbox to complete the objective.

| Objective | ID | Control | Source | Stats type |
|---|---|---|---|---|
| Criminal 1 | `9cc2329b` | Hold-ups score | `holdups` | u32 |
| Shopping 4 | `550fb604` | Barber spending score | `lifetimemoneyspentinshoptype.barber` | int64 |
| Shopping 5 | `3bdf17a0` | Sidearm cosmetics score | `cosmetics.weaponslot_shortarm` | u8 |
| Shopping 5 | `3bdf17a0` | Longarm cosmetics score | `cosmetics.weaponslot_longarm` | u8 |
| Shopping 9 | `2903af4e` | Mod shop spending score | `lifetimemoneyspentinshoptype.modshop` | int64 |
| Survival 2 | `42a0430b` | Largest fish score | `biggestcaught.fish` | float |
| Survival 5 | `1862fa69` | Animal studies score | `studied.animals` | int32 |
| Vehicle 2 | `7c793100` | Longest wheelie score | `longestdist.wheelie` | float |
| Vehicle 6 | `3421d80f` | Fastest speed score | `fastestspeed` | float |
| Survival 9 | `5559283c` | Atlantic Spanish mackerel tracker | `totalcaught.discoverable_name_mackerel_atlanticspanish` | int32 |
| Vehicle 3 | `9ca97a70` | Sports car win tracker | `raceswon.sports` | u32 |

Editing the tracker leaves the underlying statistic unchanged. The game can recalculate a score later. The raw speed, wheelie and fish values have no confirmed display conversion here. Apply tracker changes separately from the same objective's completion or source. Completing replaces the parameter. Fully completed saves can therefore show no tracker inputs. Unknown condition layouts, including Exploration 4's study parameters, remain unverified.

## Additional Player switches

Cheats → Player → Additional switches exposes two independent saved fields. Super Jump uses unlock 0x5469bc9c in section 0x7f587594. The shared access marker uses 0xca39875f in section 0x6df5d2cf. Each checkbox changes only mask 0x02. Clearing the marker on a packed state of 15 produces 13. Re-enabling it returns 15. Bit zero and the remaining state are preserved. Compare opens the individual switch. Super Jump's tracker remains a separate record.

These two fields are excluded from the 61 menu count and bulk edits. Lock visible stages saved-on switches in the visible list. Restore visible discards pending menu switch edits for displayed rows, preserving other fields. Copy sequence copies the displayed directional sequence. If clipboard access is unavailable the sequence becomes selectable.

Changing a switch does not finish the story, trigger a tracker or establish console access. Super Jump and changes to the shared marker still need console testing.
