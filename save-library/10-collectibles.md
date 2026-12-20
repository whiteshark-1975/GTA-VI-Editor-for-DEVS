# 10 — Collectibles (Unique / Infinite / scans)

## Recorded times and scan photos

Open the UTC date below a found or sold unique collectible to edit its recorded time to the second. Reset time cancels the draft for that record. The reference SARC0001 has 356 editable dates across 112 Ahol pieces, five 1010 murals, 41 Kenton treasures and 198 Exploration entries. Eighteen more use the marker 1. Treat that marker as an acquisition with no recorded date.

The modified engine uses collection_time with the unique collectible ID, original decimal seconds and flags. Accept 2 through 253402300799 UTC seconds on a verified layout. Do not mix a clear or a raw timestamp edit with a date edit for the same row. Keep status, linked counters and repair classifications intact. Cards and WAiNK use separate controls.

The scan page links 92 named locations to matching atlas photos by exact scan ID and category. Selecting Show on map isolates one scan. The portrait tick and UTC field edit that same scan. Group-only records have no guessed individual photo or pin.


## Engine

Module: `collectibles2.py` (`FEATURE` collectibles). 
Set sizes: `generated/collectibles2-sets.json`

| Set | Count | Notes |
|-----|------:|-------|
| CARDS | 480 | InfiniteCollectibles + pocket items |
| SCAN146 | 146 | WAiNK + underwater + mission scans (mixed) |
| MAGAZINES (+ unnamed) | 11+1 | UniqueCollectibles |
| WATCHES | 34 | |
| MAGSTYLES | 39 | salon styles from magazines |
| FLAMINGOS | 125 | pink flamingo locations |
| HOOPS | 100 | |
| AHOL | 112 | street art family |
| BOOKSWAPS | 7 | experimental |
| WYMAN cars | 5 | **never touch** in explore editors |
| WYMAN shells | 15 | softlock risk if scans swept wrong |
| KENTON treasures | 41 | Seven sites. Ocio doubloons and the raw set counter are separate. |
| 1010 murals | 5 | SCAN146 #99–103. Reset with `repair: ['murals_1010']` |
| GOLD_DOUBLOONS | 99 | |
| DOUBLOONS_OCIO | 4 | |
| INF303 | 303 | meteorites family (one listed twice) |

| Meta dump | `generated/collectibles2-meta.json` | FLAMINGOS map (125), Kenton, gated sets, line labels |

Scan hash list: `generated/scan146-indexed.json` 
Overview hashes (mixed): `generated/ref-collectibles.json` 
Prose: `notes/reference/collectibles.md`

**World vs checklist:** flamingos **125** in world / checklist **100**; cards **18** sets / need **15**; Kenton sets **7** / need **5** — [07](07-completion-lines.md).

## How to mark Unique found

1. Locate key in UniqueCollectibles table
2. Set timestamp + **`stateFlags = 5`**
3. Bump related `numcollected.*` / `totalprogressmade.*` if the feature’s apply does (prefer `collectibles2.apply`)

Returned / sold-style: **`7`**.

## apply choice shape (high level)

```python
collectibles2.apply(b, {
 "categories": ["magazines", "cards", "watches", ...], # or "all"
 "card_items": "skip" | "give", # required if "cards" in categories
 "card_character": "lucia" | "jason", # if give
 "watch_items": "skip", # required if watches
 "repair": ["card_items", ...],
 "experimental": [...], # bookswaps, flamingos, cardsets, …
})
```

Refusals: unknown category, missing card_items/watch_items, unproven experimental without opt-in.

## WAiNK / SCAN146 danger

[Save Garage 1.63.1](14-discovery-map.md#waink-scan-review) lists 108 WAiNK locations. The checklist target is 100. The 146 scan keys cover multiple groups.

Bulk-marking all 146 early can **softlock Wyman** shell scans. Keep discovery separate. `55862f48` hashes from activityloc_fishinghotspots. See [the scan review](14-discovery-map.md#waink-scan-review). See `notes/send-explore-editor/waink-editor.md` and `notes/reference/DEAD_ANGLES.md`.

## Unique-85 / 1010 murals

Unidentified Unique pool ≠ murals. The five 1010 murals are SCAN146 `#99`–`#103` (`59818da8`, `9c16f4d0`, `8ac4522b`, `c18ebfbf`, `ae5f1960`). `repair: ['murals_1010']` clears those five and leaves the rest of the family. Gallery Unique-85 forget is a separate op.
Notes: `notes/unidentified85-forget.md`, `notes/1010-murals-and-session.md`.

Magazines and discovered styles are separate writes. A magazine request does not move the styles line. `nummessagesinabottlefound` has no known keys, so it is not written. The magazine checklist line is `booksandmagazines` out of 30.

## Kenton

[Pickup and task catalog](generated/kenton-treasures.json) covers the original 30 shipwreck keys and 11 additional UniqueCollectibles. Each internal name hashes to its key. The Collections screens confirm the final two menu positions and found/sold totals. The site assignments also match the item groups in [PowerPyx](https://www.powerpyx.com/gta-6-all-kenton-sets-locations-search-the-dive-sites) and [Push Square](https://www.pushsquare.com/guides/gta-6-underwater-discoveries-locations-and-kentons-treasures).

| Slot | Site | Pickups | Site key | Search task |
|---|---|---:|---|---|
| 7 | Belpoint Strait | 5 | `84ac8c2c` | `0a446cf9` |
| 8 | Bobcat Dive Site | 6 | `0018f87f` | `e88f1c14` |

Read `KENTON_ALL` for pickup counts. Flag 5 means found and 7 means returned. The reference save has 41 returned, seven completed groups and a separate raw counter of 8. The experimental writer retains its original 30-key `KENTON_TREASURES` scope plus Ocio doubloons. Inventory rewards and localized item labels remain unverified.

Gold-doubloon pickups do not write the contact count unless `contact_stats: {doubloons: n}` is sent (`0x09544ec5`, only if that row exists).

## Project helpers

- Forget unidentified Unique scripts under `tools/edit_workspace/_forget_unidentified85.py`
- Mag style / tattoo unlock helpers: `_unlock_mag_*.py`, `_unlock_all_styles.py`

## Messages in Bottles

Collections → Messages in Bottles exposes six Total owner found booleans qualified by messageinabottle01 through messageinabottle06. The separate nummessagesinabottlefound value is an unsigned byte. The reference save records six in that counter and zero true flags. This does not establish whether the pickups have disappeared in the world. [All seven field addresses](sections/collectibles/bottles-fields.tsv).

Tick all six stages only the flags. Match count to ticks copies the six selections to the numeric draft. Apply changes commits the requested edits.

The local bottle route uses six photographed sites in travel order. Stop 1 starts at (−1975, −4660), then (−2538, −5101), (−2835, −5472), (−2868, −5636), the wrecked boat at (−3144, −5962) and the southern island at (−3746, −5866). The map marker suffixes are 006 through 001. No one-to-one pairing with the six save flags has been proven. The atlas therefore leaves their status unknown. To verify a site, compare snapshots immediately before and after that one pickup.
