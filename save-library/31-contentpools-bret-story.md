# 31 — ContentPools, Bret decks, story block, meditation

## ContentPools (`ba7a26ca`)

Section holds `contentPoolStates`: one object per pool the game has opened.

| File | What |
|------|------|
| `generated/contentpool-names.json` | Engine pool name map (19) |
| `generated/activities2-pools.json` | Static race/range/drone pool tables |
| `generated/sample-contentpools-live.json` | **This library’s sample SARC0000** — 21 pools present |

Unlock joaats (races): finished / third / second / first; ranges: bronze / silver / gold; also dnf / failed.

**Rule:** if a pool is missing, visit that series once in-game, then re-apply fills. Do not invent pool objects from scratch unless you fully understand CodeSaveBlock layout.

Sample live highlights:

| Pool | Name | Pairs | Contents |
|------|------|-------|----------|
| `84f50707` | streetracingvicecity | 41 | 10 |
| `9ec1083f` | offroadracing | 32 | 8 |
| `49400941` | droneracing | 84 | 42 |
| `baa70621` | (LC / Animal Crackers group) | 32 | 8 |
| `bfaffcf7` | (Gellhorn) | 20 | 5 |

Unnamed range pools (3–4 tier ids each) sit beside the named race pools — see live JSON.

## Bret’s target decks

| | |
|--|--|
| Stat | `a49f352b` (`B_DECKS`) |
| Total | **15** |
| Mode | **counter_only** — raise story000 + Bret contact to the same value |
| Catalog | `generated/bret-target-decks.json` |
| Unlock (world) | Optional **Veteran Hunted** after Coffee Break (Ch2) — Bret’s house, Dawson Dam |
| Rewards (world) | Wortham W-22, Killtelligence SM-69, clothing; large carcass pickup once/day |

No per-deck ContentIds cracked yet — counter line only. Decks are texts listing animals/habitats/hours.

## Story block

Mission-gated guns/clothes the story still sells or gives. Live dump: `generated/sample-storyblock-live.json`.

Use to **free stall / shop inventory** mid-playthrough — not to skip story. Pair with garment deny lists below.

## Meditation

| Layer | Detail |
|-------|--------|
| Checklist | `uniquemeditations` **of 15** ([07](07-completion-lines.md)) |
| Records Spec | `meditations` → `totalmeditations` (Lucia/Jason), PS5-tested, cap hint 999 |
| Catalog | `generated/meditation-stat.json` |
| World | Spots raise max Focus; public lists incomplete vs checklist 15 |

## Street racing / ranges (unlock gates)

- Hit 'n' Run VC unlocks after **Dealer's Choice** (Ch3) — group chat marks first race.
- Range gold weapons: Rodgers → Nightmare KZ-59; Griffin → Pocketblast DSG; Gear Up + all gold → M306 TMR (`generated/completion-world-totals.json`).

## Garment never-remove

| File | What |
|------|------|
| `generated/garment-story-deny.json` | Story-given keep list (194) + Mud Club shop removable (44) + vest |

Never strip story-given garments mid-playthrough. Shop-tagged stall pieces are the removable set.
