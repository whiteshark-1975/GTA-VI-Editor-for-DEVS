# Challenges, trophies and cheats

## Four optional cheat flags

OpenSix has one unlock-only rule for each entry below. These sit outside the editor’s 61 menu entries. Read by target ID, since the array position varies by save. Set or clear only mask 0x02. Keep unrelated bits, shared access, tracked objectives and normal menu bulk edits independent.

| Lookup | Target | Award | Section | Observed in 25 files |
| --- | --- | --- | --- | --- |
| unlock_cheat_vehicle_spawn_lowline | 21f9d5cb | 647246e4 | 7f587594 | 24 zero, one 2 |
| unlock_cheat_vehicle_spawn_mamba_gt | 4d184a67 | cd9b494a | 6df5d2cf | 25 zero |
| unlock_cheat_ultra_force_ped | 27db004a | 1f51e829 | 6df5d2cf | 25 zero |
| unlock_cheat_ultra_force_vehicle | de6a8ada | 539058c3 | 7f587594 | 25 zero |

The Lowline example comes from the additional files, which include modified saves. No activation sequence is established. To test each flag, compare the menu before and after changing that flag alone, save again and check persistence. Do not equate Ultra Force with the normal Attack Force or Vehicle Force entries.

[Read the metadata evidence](progression-evidence.md) · [challenge-groups](challenge-groups.tsv) · [progression-analysis](progression-analysis.tsv)

[All topics](../README.md) · [AI file list](index.json)

Distinguish challenge counters from the underlying records.

## Guides and data

- [challenge_guide.py](../../../app/challenge_guide.py)
- [challenge_counters.py](../../../app/challenge_counters.py)
- [23-challenges-cheats.md](../../23-challenges-cheats.md)
- [challenges-fields.tsv](../../sections/challenges/challenges-fields.tsv)
- [cheats-fields.tsv](../../sections/challenges/cheats-fields.tsv)

## Catalogs

- [progress-counts.json](../../sections/challenges/progress-counts.json)
- [challenges-catalog.json](../../generated/challenges-catalog.json)
- [challenges-full.json](../../generated/challenges-full.json)
- [challenges-meta.json](../../generated/challenges-meta.json)
- [cheatdata-catalog.json](../../generated/cheatdata-catalog.json)
- [trophydata-catalog.json](../../generated/trophydata-catalog.json)

## Reference logic

- [challenge_rewards.py](../../../app/challenge_rewards.py)
- [challenges.py](../../engine/challenges.py)
- [cheatdata.py](../../engine/cheatdata.py)
- [trophydata.py](../../engine/trophydata.py)

## Constants

- [challenges__CATEGORIES.json](../../generated/named/full/challenges__CATEGORIES.json)
- [challenges__CHEAT_PAIRS.json](../../generated/named/full/challenges__CHEAT_PAIRS.json)
- [challenges__CHEATS.json](../../generated/named/full/challenges__CHEATS.json)
- [challenges__CHEATS_UNMATCHED.json](../../generated/named/full/challenges__CHEATS_UNMATCHED.json)
- [challenges__CHEATS_UNMATCHED_IDS.json](../../generated/named/full/challenges__CHEATS_UNMATCHED_IDS.json)
- [challenges__KNOWN.json](../../generated/named/full/challenges__KNOWN.json)
- [challenges__OTHER_SETS.json](../../generated/named/full/challenges__OTHER_SETS.json)
- [challenges__REWARDS.json](../../generated/named/full/challenges__REWARDS.json)
- [cheatdata__CHEATS.json](../../generated/named/full/cheatdata__CHEATS.json)
- [trophydata__REASONS.json](../../generated/named/full/trophydata__REASONS.json)

## Choose challenge objectives across categories

Start with the numbered objectives. Choose Review completions to preview the current filters, a whole category, all eight categories or a selection. The preview shows which counters will increase, which trackers completion clears and which objectives are skipped. Apply changes offers eligible rewards. Use Counters & rewards to edit the saved counts separately.

Across three fixtures, 80 objectives and nine independently editable counters were present. Incomplete tracker controls varied from zero to eleven, including two booleans. A mixed export applied one tracker alongside 77 completions. A separate high-counter check kept existing offsets with Combat 25 → 34 and overall 150 → 228. The early fixture held two completed objectives. The all-category preview listed 78 additions and two skips. The eight category counters and overall count are stored separately from objective flags. The completion checklist uses a 70-credit target while the individual list contains 80 objectives. On the fifth Combat objective we verified Cancel, accepting the Speeder 700 GT reward, exporting the menu flag and byte-exact Undo.

## Choose cheats across all five categories

Choose Unlock cheats in bulk to review the current filter, one category, all 61 menu entries or selected cheats. Already unlocked entries and pending edits are skipped. Tracker results, the shared access switch and additional switches remain separate. Use Show sequences to see the button combinations.

The early fixture held zero enabled flags and no completed trackers. The Chapter 4 copy held four enabled flags and 23 completed trackers, with 19 mismatches. The verified v1.0.2 copy had all 61 enabled and all 61 trackers complete. These fields cannot establish activation in a play session. Of 21 vehicle entries, 19 have matched photos including the exact standout name Brimstone Golfer. The other two use icons.

## Jump by objective name and compare tracker scores

Choose **Find an objective by name** or use a numbered shortcut in Challenges. Green segments show saved completions and teal segments show pending completions. A tracker edit alone leaves the objective incomplete. Read the separate saved Stats value below each supported tracker before editing.

Four verified controls added. Exploration 4 stores separate vehicle and weapon study scores (13 and 6 on the early fixture, against Stats 17 and 9). Shopping 1 tracks vehicle modifications (2 on the baseline). Sports 5 tracks a Mariana County scoring condition (true with 9 recorded scores). Each requires a matching incomplete record. Completion replaces the tracker. Across four fixtures the editor exposed 0, 3, 9 and 11 controls respectively on the completed development save, early save, baseline and Company Cars. Browser tests confirmed all 80 named shortcuts, the nine-objective Combat batch with reward, and four tracker edits across two exports with unchanged Stats and byte-exact Undo.

## See the Super Jump sequence and tracker evidence

Open **Cheats → Player → Additional switches** for Super Jump. Review the listed requirement, saved tracker status, stored score and current drawbridge jumps. Expand the effect to copy the button sequence. This switch stays outside the 61 menu unlocks. Its in-game availability remains unverified.

The Company Cars sample contains a Super Jump score and counter of 1 with an incomplete tracker. The later fixture has a completed tracker, no stored score and eight recorded jumps. A missing score is distinct from zero. Vehicle Force showed 8 versus 19, Raise Wanted Level 25 versus 27 and Golden Hour 615673 versus 618014 ms in Company Cars. Only exact references to unique typed stats qualify. The editor keeps the stored score, current stat and unlock independent.

## Save health review

When the saved milestone count reaches a reward threshold but the corresponding menu flag is still locked, identify the reward by its expected flag and tracker pair. Show progress and tracker state separately. The review does not itself unlock rewards.
