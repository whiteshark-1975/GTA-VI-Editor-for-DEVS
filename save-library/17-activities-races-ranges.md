# 17 — Activities: races, ranges, drones, games

Start with the [games, sports and drone field guide](sections/activities/field-guide.md). For individual race records use [races](sections/racing/races-fields.tsv) and [trials](sections/racing/trials-fields.tsv). The [shooting range table](sections/ranges/shooting-fields.tsv) includes per-tier records and venue totals.

## Gyms and exercise records

Activities → Sports → Gyms includes nine visit flags, eight paid memberships and a separate exercise table. The project SARC0001 has 19 exercise qualifiers. For each, `gympersonalbest` stores three independent unsigned 32-bit values for Total, Jason and Lucia. Total can be zero when both characters have positive records. Preserve all three separately. `gymequipmentused` is a Total counter for 18 exercises. Punching bag has no such counter in this sample.

The exercise with qualifier `0x08c198c4` is still unidentified. Personal best units can vary by exercise, so the editor shows the stored numbers. Editing a record does not purchase a membership or mark a gym visited.

## Explore / race editors

Primary docs (do not duplicate blindly — keep as source):

| Topic | Doc |
|-------|-----|
| Explore hub | `notes/send-explore-editor/explore-editor.md` |
| Races | `notes/send-explore-editor/race-editor.md` |
| Games | `notes/send-explore-editor/games-editor.md` |
| WAiNK | `notes/send-explore-editor/waink-editor.md` |
| Shooting ranges | `notes/send-explore-editor/shooting-ranges.md` |
| Engine helpers | `notes/send-explore-editor/engine-sgx/*.py` |

UI helpers: `notes/race-times.html`, `notes/range-score-corrector.html`

## Engine modules

[Open racing](sections/racing/records.md#engine-modules)

## Progress → Activities → Racing

[Open racing](sections/racing/records.md#progress--activities--racing)

## Race reward repairs

[Open racing](sections/racing/records.md#race-reward-repairs)

## Race Challenges

[Open ranges](sections/ranges/records.md#race-challenges)

### Map results and Progress

Race Challenges now show the saved map result beside Progress. Editing a best score or time updates its existing map record. Use **Sync map to Progress** to repair an older mismatch without changing Progress or the medal.

The editor pairs each Stats qualifier with one score key in ScriptContentPersistent `c5c89169`, under `24d043f2 / c5c89169 / 45a134ec / 0924889d`. Match `6098a50e.$data`, then edit the existing integer `f4e53011`. See `TRIAL_MAP_KEYS` in the editor’s race_results.py for all 13 pairings. Ten store milliseconds and three store points. Waning Sands uses qualifier `5d16f293` and map key `0cd2f333`. Its medal key `472b6791` is separate. Editing the score leaves the medal alone.

The map value is checked against the preview before writing. A missing, invalid or duplicated target leaves the map untouched. A local export test confirmed 900 → 3935 in both Waning Sands records and byte-exact Undo. Confirm the in-game tooltip after reloading on PS5.

Shooting ranges use ContentPools for course medal unlocks. Across 77 saves with positive range results, no second exact score or time was identified in ContentPools or ScriptContentPersistent. Keep best and recent results separate pending a controlled before-and-after capture.

## Shooting Ranges menu and course hashes

[Open ranges](sections/ranges/records.md#shooting-ranges-menu-and-course-hashes)

## ContentPools / venues (critical)

[Open ranges](sections/ranges/records.md#contentpools--venues-critical)

## Named range pools (sample = all 12 present)

[Open racing](sections/racing/records.md#named-range-pools-sample--all-12-present)

## Race groups

[Open racing](sections/racing/records.md#race-groups)

## The course id and its stats are different records

A new save can have the race hash with every child at 0. Unlocking the race does not fill them. Same rule for a jump and a robbery: [05](05-hard-won.md).

A street-race hash carries `raceswon`, `racesplayed`, `racescompleted`, `raceslost`, and `cashwon`. `activities2` full writes the win and one play. The same apply writes the other four when `stats.races` is sent: `[raceslost, racesplayed, racescompleted, cashwon]`. `[0, 0, 0, 0]` writes zeros. Leaving `stats` out leaves those four as they are. `besttime` is not a column on the street-race hash. A shooting course uses `[bestscore, recentscore, accuracy, bullseyes]`. A race challenge uses `[besttime, bestscore, timescompleted, timescancelled]`.

Pool uses `[gameswon, gameslost, gamesstarted, gameswithpartner]`. A star value writes the `pool` total. A per-venue dict writes that venue. Full also sets `tablecompleted` on the 16 named tables when that row exists. The 17th table has no name and is not written.

Mini golf uses `[gamescompleted, gameswon, gameswithinpar, holesinone]` on the two adventure courses. Full also sets `coursecompleted` on `dinogolf`, `leaflinksgolf`, and `mounthailesgolf` when that row exists.

Drones use the first two of `[besttime, attempts, 0, 0]`. `besttime` is the personal best in milliseconds, on the venue and on each route. `completionstate` 3 means under par. No par time is invented.

Race challenges can carry a separate `besttime`. Timed range courses use
`bestscore` in milliseconds. A gold medal alone does not establish a recorded
time or score. Full sets the unlock-list bit. It cannot create a missing
ContentPools place record.

## Rules of thumb

- Progress summary lines ≠ per-card data; fill cards when `hasCard`
- Best times must beat card par where required
- Don’t invent ContentPool rows the game never wrote
- Ambrosia / some venues: medal edits only after rows exist

## Sports history and editable result examples

In Activities > Sports the following Total (story000) Stats use the same typed game_stat editor, Compare and Undo as the other activity records. Bind only a unique field of the correct type in a single Stats section.

| Sport | Qualifier | Fields |
| --- | --- | --- |
| Mini golf | holes09 and activities2.HOLES18 | gamesstarted, gamescompleted, gameswithpartner for each length (six int32 counters) |
| Pool | pool | gameswithpartner and gameswononbreak (int32) alongside Started, Won, Lost and Opponents defeated |
| Basketball | basketball | challengescompleted (boolean) and farthestdistancescored (float, raw unit unverified) |

These records are independent of per-course scores, opponent and table flags, hoop records and checklist credit. ScriptSportsActivities also contained activity IDs in both samples. No history value was established for those IDs.

For an empty best result, Auto-set values stages the displayed example through the normal controls. Race Challenges uses the 13 observed Gold results (10 times in milliseconds and three point scores). Top Fun uses the observed time for that exact venue and route, Par beaten and one attempt only when attempts were zero. The 42 route examples are indexed by owner and route in droneExamples in static/app.js. The examples come from a completed SARC0001 and do not establish medal cutoffs. The player can adjust them before Apply. Existing best results and conflicting drafts are preserved.

## Racing history outside venue records

Four independent unsigned 32-bit Total counters are available above both Racing views when each address is unique and present. The unqualified uniqueracescompleted field has no proven denominator. The three raceswon qualifiers are super, sports and muscle. They are separate counters, never additional race events. The sample values in display order were 4, 0, 2 and 1. Do not equate any of these with the 40 venue slots, 41 individual race records or 13 Race Challenges.

A manual change uses the exact owner, base, qualifier, storage and previous value. Compare opens the matching input. Editing it leaves the venue results, individual times, checklist credit and rewards unchanged.

## Race height, losses and gym membership totals

Race Challenges includes separate Highest jump values for Mud Club Airtime, Hamlet Backyard BMX and Waning Sands MX. These are stored floats, independent of the best score and medal. Racing history includes Total races lost, a shared unsigned counter. It does not replace losses by venue.

Sports → Gyms → Gym activity includes Gym memberships purchased. Editing this stored byte does not add a membership document. An Add membership operation already updates the count. Apply those edits in separate steps. See also the five [stunt personal records](sections/stunts/field-guide.md).
