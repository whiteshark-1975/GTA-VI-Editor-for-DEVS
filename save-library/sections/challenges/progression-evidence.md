# Progression metadata cross-check

Read-only comparison of Xbox 1.0.2.1 progression metadata against `save-library/generated/` and `save-library/engine/collectibles2.py`. The findings establish static catalog relationships. Playable state changes remain governed by the existing save-side evidence and verification.

## Challenges and cheats

[All 212 challenge definitions](challenge-groups.tsv) · [62 reward paths](progression-analysis.tsv)

The 62 tracker paths include the 61 menu cheats plus Super Jump. Super Jump uses tracker `0x0C7D4AE2` and the separate unlock `0x5469BC9C`. Both review and Player → Additional switches route to `/cheat-extra/super-jump` with the original packed value for stale checks. Selecting the unlock alone preserves the tracker and drawbridge jump count. The drawbridge requirement is 50 jumps of at least 15 meters. In-game availability remains unverified.

The challenges metadata source `challenges_story000-3636aa08bf25914f` contains 212 distinct definitions (`/3000010d`, `id`) and 11 groups (`/aa7bb319`, `id`). Group member array `1b1d657c` includes every challenge ID exactly once, with no dangling IDs. The 80 menu definitions and the order of every ten-member group match `sample-challenges-live.json` exactly. The other groups are achievements (54), actions awards (16), and cheat unlocks (62). All ten nonzero group `unlockId` values occur in `catalog_unlocks_sp`; the cheat group has `unlockId=0`. Group `rewards` arrays are empty for all 11 groups. Individual definitions carry 62 cheat rewards and 16 action rewards. Twelve action-award references, representing seven distinct award IDs, also resolve to award-catalog records.

**All 62 existing tracker-to-unlock mappings are independently confirmed.** The following fields establish the relationship.

1. Challenge definition `id` is the tracker ID. Each cheat has `reward.award`, which equals its presentation `578c3c38.c40d7a18`.
2. Join the award ID to `catalog_awards_sp-98e43f814d342b84`, section `/94f14fc3/awards`, `Key`.
3. The nested award `Item.f64f10f4.d7010b19` contains exactly one grant in every cheat case. Its `e9806307` is the unlock ID.
4. The resulting 62 IDs match all 62 entries in `challenges-full.json` `BY_TRACKER`, and each is present in `catalog_unlocks_sp-4eb207b7227d3a40` `/d7010b19/d7010b19`.

The independently verified IDs are in [progression-analysis.tsv](progression-analysis.tsv). For simple tracker condition structure `577aeba2` (47/62), the target is `2ce9bac0.adbe5b21`; the stat reference, where present, is `2ce9bac0.ee8f3e51.d8d74974` (`BaseId`, `ItemId`, `Scope`). Other condition structures are `b8a04940` (6), `8ed3b311` (4), `6b3541cd` (4), and `73dc4ca3` (1); their nested logic is not reduced to a flat scalar target in the table. The combat example confirms Speeder tracker `c2737d73` has threshold 5 and Banshee `d40c07aa` threshold 10 on the same challenge-category stat. The all-category tracker `a976680f` has nested conditions. No threshold meaning is inferred for unfamiliar condition structures.

## Collectibles

[Group expansion](../collectibles/collection-groups.tsv) · [Definition membership](../collectibles/collection-membership.tsv)

`collectibles_story000-f79fe4b91a3cb06a` contains 1,085 distinct definition IDs (`/18057225`, `Name`). Each `b53667be` references one of all 56 category IDs (`/69cda667`, `b53667be`). There are 32 group records (`/e2679450`, `Id`). The extractor's generic `records.id` can be empty, so use the `Id` in the JSON record for every group.

- `f25d002c` contains 67 references, comprising 61 category references and six nested group references. All resolve. Recursively expand the category members and nested groups to obtain the static group membership.
- `17c0eab7` contains 154 direct collectible-definition references, all of which resolve to known `Name` IDs.
- For all 480 cards, `Name` matches the existing catalog's card key and `18c30179` matches its inventory item ID. The 18 card categories resolve to exactly the 480 cards in `sportcardsets` (`3bc8bcb8`). This validates the distinction between card discovery ID and inventory ID independently of existing save-side research.

Direct definition-ID coverage of existing complete library sets:

| Library set | Matches / known |
|---|---:|
| CARDS | 480/480 |
| MAGAZINES | 11/11 |
| MAGAZINE_UNNAMED | 1/1 |
| WATCHES | 34/34 |
| MAGSTYLES | 39/39 |
| SCAN146 | 146/146 |
| HOOPS | 100/100 |
| AHOL | 112/112 |
| BOOKSWAPS | 7/7 |
| WYMAN | 5/5 |
| WYMAN_SHELLS_ALL | 15/15 |
| KENTON_TREASURES | 30/30 |
| DOUBLOONS_OCIO | 4/4 |
| FLAMINGOS | 0/125 |
| GOLD_DOUBLOONS | 0/99 |
| INF303 | 0/303 |

## Additional recursive group matches

| Metadata group | Expanded | Existing set | Exact overlap |
|---|---:|---|---:|
| `3bc8bcb8` sportcardsets | 480 | CARDS | 480/480 |
| `26062339` unnamed | 146 | SCAN146 | 146/146 |
| `1d6263f4` streetart | 112 | AHOL | 112/112 |
| `74ac5f1f` wymanvehicleparts | 15 | WYMAN_SHELLS_ALL | 15/15 |
| `5aa3e93d` kentonchartercoins | 4 | DOUBLOONS_OCIO | 4/4 |
| `a224761e` booksandmagazines | 34 | MAGAZINES + MAGAZINE_UNNAMED + BOOKSWAPS | 19/19 |
| `0253e376` kentontreasures | 41 | KENTON_TREASURES | 30/30 |
| `8b41af94` styles | 79 | WATCHES + MAGSTYLES | 73/73 |

The 15 books outside the named sets are `collectibleambientbook*` definitions (IDs `01832c64`, `224543af`, `366ba856`, `4354f2a1`, `5de029f9`, `5ff750e5`, `6e69f5f0`, `71722012`, `73cf7b3a`, `970debe3`, `b472752c`, `b62aeacf`, `dcda07aa`, `f117fc1a`, `f23c4e7e`). The Kenton group includes 11 additional north/west dive-spot definition IDs `23fa401d`, `3a2885ac`, `4c26fa50`, `742f68c2`, `7be487ae`, `9d0dbea0`, `a437d1c4`, `b2c303c7`, `e2e7de31`, `ea7cbef6`, `fbb85986`. The styles group includes six male facial-hair definitions `4e590c48`, `5e1fabd5`, `adbf8b5b`, `ddc7ab2b`, `e219f40f`, `f288d4ad`. These are statically established group members; the counts required by the 100% checklist and the appearance of these definitions in playable save records still require separate evidence. The absence of the three unmatched library sets from these definition IDs also does not determine where their state is stored.

## Save-side editing evidence · 24 December 2026

- Cross-check each local profile award against the complete 54-record set. The engine can complete selected records while preserving the other flags. These flags do not demonstrate a platform trophy grant.
- The 16 action definitions have independent recorded progress. Only edit a single existing numeric parameter on an incomplete record with the recognised type and unchanged source identity. Decimal and integer scores were exported and read back. No completion or reward is inferred from that edit.
- Of the 47 simple targets, 42 include a stat reference. On the early and reference saves these reduce to 32 distinct counters. The separate drawbridge jump condition adds a 33rd editable counter. Auto-set proposes 50 and can also select the separate Super Jump unlock. Ten pairs share a field. For example, losing a three-star wanted level has targets 25 and 50. Offer the higher target once and evaluate each linked menu flag against the value the player chose. Five discovery conditions have no direct stat reference. Preserve 64-bit values as decimal strings.
- Cheat tracker scores, gameplay counters and menu flags can differ. Offer linked flags explicitly. The gameplay counter alone does not establish a mission, tracker completion or earned achievement.

### Reversible cheat controls

Resolve the 62 tracker grants to their saved unlock IDs. A checked box means the requested unlock bit is set. Compare the requested state with the original instead of treating a checked box as a pending write. Use the existing cheat writer for 61 entries and the separate packed flag writer for Super Jump. Locking clears only the unlock bit. Preserve every other flag bit, tracker, score and gameplay counter. Auto-set can separately stage gameplay counters and linked grants. Manual choices take precedence over suggestions.

The reference v1.0.3 test locked one extra flag and then all 62 on disposable copies. Export checks compared every packed state and the set of changed sections. Undo restored the original bytes. A mixed test also locked Super Jump and unlocked Max Ammo in the same transaction.
