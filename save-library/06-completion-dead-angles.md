# 06 — Completion dead angles

Checklist % can read 100% while the game still treats content as unfinished. Fix the **whole signal**, not one counter.

## Table

| Dead angle | Symptom | What to write |
|------------|---------|----------------|
| Standout hash = bare `preset_id` | Unique vehicles don’t tick | `joaat("vehiclepreset_" + preset_id)` |
| Stunt `completionstate = 1` only | Found but challenges short | Challenges need state **3** + counters; fill records if menu hollow |
| WAiNK = collectible table only | % up, **map** still open | Check the map independently. Leave fishing hotspots unchanged. |
| SCAN146 / scan gate mid-story | Softlock (esp. Wyman) | Don’t force early; never mark Wyman cars/shells |
| Animals / vehicles flag `1` | Seen, not examined | Prefer flag **3** when “studied” is the goal |
| Shop / unverified kits | Pocketblast / Nightmare missing | Allow unverified kits when intentional |
| Cosmetic row, no unlock entry | New diamond stays after the swatch is opened | The visit only rewrites an existing unlock state (15 → 14). `weaponunlocks` does not insert the id. See [13](13-weapons-discovery.md) |
| Race challenges counter-only | 10/10 but medals/times 0 | Full activity rows: `highestmedal`, non-zero `besttime` where rows exist |
| Range gold without complete | Gold but not done | `timescompleted >= 1` + unlocked; visit once so ContentPools exist |
| Missing range ContentPools | Only ~2 ranges in UI | Fill **existing** pools; log missing — play once, re-apply |
| Drone / race times empty | Blank times | Fill zero `besttime` rows |
| Fishing largest empty | Species with no biggest weight | Fill `biggestcaught` / `totalcaught` per landed species |
| Gang tip never discovered | Clear counter unsafe | Don’t invent ops; only clear already-found |
| Unlock without map Discovery | Pins empty | Write matching Discovery categories |
| Bulk “all clothing” | Mud Club merch softlock | Exclude Mudstall / mission shop stock from mass grants |
| Checklist `of` < world total | Counter maxed, world still has leftovers | Cards 15/18, flamingos 100/125, Kenton 5/7, challenges 70/80 — see [07](07-completion-lines.md) |
| ContentPools missing | Race/range never in UI | Visit once in-game, then re-apply ([31](31-contentpools-bret-story.md)) |

## Never touch (mission / story)

- Wyman Classic Car Collection keys + shell UniqueCollectibles 
- Cal fishing challenge / story contact flow 
- Final mission / heist prep / story % 
- Mud Club merch stall stock via bulk clothing unlock 
- Permanent easter upgrades (UFO / ritual / NoFlushers / Kyle berry) — event-coupled; see `generated/permanent-stat-upgrades-world.json`

## “Really done” signals (illustrative)

| Signal | Expectation |
|--------|-------------|
| SCAN146 | 146 / 146 |
| Discovery `a452f0bf` | piplocation, individual mapping unverified |
| Discovery `55862f48` | activityloc_fishinghotspots, separate from WAiNK |
| Stunt challenges | doneExtra = done (130) |
| Standouts | all `vehiclepreset_` hashes, flag 3 |
| Shooting ranges | gold + unlocked + timescompleted; pools present |
| Race challenges | medal 4 + real best times where rows exist |
| Fishing | non-zero biggest per landed species |

Community how-it-works: `notes/reference/how-it-works.md`. Explore fill: `notes/send-explore-editor/`.

## Story Recap field coverage and chapter filters

Three saves each exposed 143 owner records with three result fields per owner. Best completion time uses milliseconds. Highest medal and challenge flags are individual unsigned bytes. Show the medal code until its grade is verified. Individual bits 0 through 7 remain editable without guessing objective names. Saved completion is separate from results. Several tasks may share a title. Unassigned records keep their own identity.

The chapter filters count displayed rows, not unique missions or objectives. Editable results requires a writable result path. Without results covers rows without a writable result. Incomplete requires an explicit No. An absent record alone does not establish failure. Expand results opens just the visible rows. Mission images appear where matched.

The shared panel has up to 16 unique counters across all chapters. Required, synthetic lab, other and story missions each have Total, Jason and Lucia. Individual edits adjust a verified matching total unless explicitly overridden. Reset total clears that override. Raul, Tyrone Russo, Moses Watkins and Randy Kozlov have fence counters. A shared path in Contacts points to the same draft. No counter creates a mission result or advances the story.

## Last mission reference and restoring results

The unqualified story000 lastmissionname field (0x702d5a0c) is a signed int32 mission reference. Interpret its bits as an unsigned ID for the story catalog and write the signed decimal representation back to the same Stats token. Three saved examples match the chapter catalog.

| Mission | Chapter | ID | Signed value |
|---|---|---|---|
| Gone Fishing | 1 | 03da4607 | 64636423 |
| Company Cars | 4 | 641c4974 | 1679575412 |
| The End of the Road | 5 | 9530ab91 | -1791972463 |

The selector shows 99 named choices. Repeated titles include an entry number within that chapter. Unrecognized current references remain unchanged until a named replacement is selected. This single-field edit does not alter completion records, rewards or console metadata. The displayed in-game slot title after a change needs a separate console test.

Restore mission results clears pending times, medal codes and challenge bits for that title only. The last mission selection, chapter counters and other results stay in the draft. [Story field index](sections/story/story-recap-fields.tsv).
