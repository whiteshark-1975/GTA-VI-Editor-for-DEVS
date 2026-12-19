# 28 — Fishing & never-touch list

## Fishing

Species can show in menus with **empty largest caught**. Completion-quality edits fill:

- `biggestcaught` (weight)
- `totalcaught` (count)

per species that was actually landed (don’t invent species the save never registered).

## Layers

| Layer | What | Catalog |
|-------|------|---------|
| Records Spec `fish` | `totalcaught` / qual `fish` (count) | `records-stats-catalog.json` |
| Per-species log | `biggestcaught` + `totalcaught` + `biggestcaughtid` per `discoverable_name_*` | **Historical fishing observation** |
| Animal discovery | aquatic DiscoverableMemory flags | `animals-aquatic-subset.json` |

Sample SARC0000: **73** fishing-log rows; `totalcaught.fish` = 48 (story000). Qualifiers look like `discoverable_name_bass_largemouth` (float kg weights on `biggestcaught`).

**Rule:** raise weights / counts only for species rows the save already has — do not invent new qualifiers.

Cal fishing challenge / story contact flow: **do not** bulk-complete (mission / trophy `baited_my_tackle`).

## Never touch (mission / softlock)

| Asset | Why |
|-------|-----|
| Wyman classic car keys + shell UniqueCollectibles | Story / softlock |
| Mud Club / mudstall merch garments (bulk clothing) | Stall buy step softlocks if pre-granted |
| Final mission / heist prep / story % | Breaks narrative gates |
| Cal fishing challenge contact flow | Mission |
| SCAN146 / WAiNK force mid-story | Softlock risk |

Mudstall exclusion sets appear in clothing bulk-grant code as dedicated deny lists — keep those out of “all garments”.

See also [06-completion-dead-angles.md](06-completion-dead-angles.md).
