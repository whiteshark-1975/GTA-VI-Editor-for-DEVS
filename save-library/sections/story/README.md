# Story, missions and heists

## World event unlock identities

Applying the same UUID derivation to the 4,454 indexed records explains all 1,489 distinct members of UnlockedWorldEvents in 43 snapshots. There are 687 independently hashed internal names and 136 distinct entries with catalogue labels. Other records keep their type and stable identity. No duplicate members were observed. The smallest sample has 49 entries and the largest has 1,268. These counts are observations, not a limit or a progress total.

Read section 749dffa7, field 948aee30, int64_array. Use unsigned 64-bit precision. Preserve other members and the adjacent CooldownGroups, FamilyCooldowns and FamilyEngagement structures. Membership is separate from mission completion, discovery and the 125 activity pool identities. The remaining derived IDs lack a demonstrated use in either array. Do not grant the complete DATB registry.

## Story and activity identifiers

A 24-byte entry starts with a 16-byte little-endian identifier followed by the four-byte ID and type. The main table identifies 4,412 entries across 26 repeated types. Adjacent runs contribute 42 more including 28 real estate entries. All 4,454 identifiers are distinct. 341 match other retained resources, including all 293 noninteractive events. One apparent aftermath ID (440d2da0) belongs to a run of eight-byte pairs and was excluded. The 1,739 indexed pairs are separate.

127 of 145 mission keys occur as story missions (94), contact missions (19), character missions (5) or flow tasks (9). All 16 branch identifiers match. The chapter catalogue and individual content keys are different sets. The three planning documents expose 13 ContentId references. Nine resolve to exact records, including air_final_data_hack_passed and ban_final. The records do not show every consequence of a choice.

The 1,017 shop IDs cover all 651 visit qualifiers, all 634 existing shop labels and 174 of 175 robbery locations. 213 additional identified locations have no matching saved visit or robbery stats across the sample. Checks found 651 visit and 541 robbery relationships. Keep catalogue presence independent from recorded visits and property ownership.

## Active content tags and typed references

The 43 snapshots contain 10,265 active rows for 781 identifiers. Of those, 437 have a matching unambiguous lookup and the two metadata fields always equal zero. Six unnamed tags vary between snapshots. Preserve all unrecognized metadata. There are no duplicate tag IDs within an observed list.

ContentTags (8496351d) holds ActiveContentTags 87fcfc4b. The tag is wrapped under 964561c1, with companion fields c4a17a2d and 75ccd129. Of 24 distinct direct TagId overlaps across 4,076 LSCH sources, 21 have resolved names. References include safehouse schedules, the ATM robbery condition and cabinet controls. The XML loadouts additionally reference three chapter completion tags. A script reference or named condition alone cannot reproduce a chapter, reposition a character or complete a mission. Preserve dependent records separately.

## Persistent character death records

The PersChars section (56e4cf96) holds DeathInfos (24447d1b). All 18 distinct observed character IDs match named definitions among 3,689 persistent characters. The 43-snapshot review found 194 entries, including repeated checkpoints. The observed entry has d8469403 wrapping the character ID in $data and 1f9173b0 set to true. Remove the entry to clear recorded membership. A false row was never observed.

ReviveInfos (11aa129d) was empty throughout. Preserve it together with decals, mission flags, rewards and schedules. Changing a death entry has no proven effect on an active mission, a character's availability or subsequent story logic.

## Distinguish character schedules and house repairs

Across 43 snapshots, each repair marker agreed with its paired flow tag and interaction record. The punching bag has a distinct triplet (af1d92ea, e0cd1902, 5d7be327). It appears in 25 files. Nine of the 34 files marked house complete lack it. Avoid adding the bag from house completion alone.

ScriptPlayerCharacterSchedule (f74954e3) stores owner 66434d1d and active schedule 65b74cd1 under bffc3ef4. Sixteen early saves have Lucia in prison with no Jason row. Sixteen have the Chapter 2 motel pair. One has the Chapter 4 pair and ten have the Chapter 5 pair. No Chapter 3 sample is available. These are associated schedules. They do not prove a chapter transition or restore a safehouse. Preserve independent timers and avoid inferring access or mission progress.

## Separate tutorial visibility and exhaustion

Across 43 snapshots, all 257 nonzero tutorial IDs have names and 232 have English prompts. There are 95 distinct unlock IDs and 230 exhaustion IDs.

ScriptTutorials f0e30b1d stores independent unlocked f97544d0 and exhausted 1ebcf9c3 arrays. Entries use e30a73b2.$data. Escalations f5f9b274 pair ea9ac82e.$data with level ff72c0fd. Preserve the zero placeholder. Six named escalation prompts have level evidence. Compare previous level and exhaustion together, keeping these separate from bulk edits. For example, RespawnAfterBoot occurs at levels 1 and 2 without exhaustion and at 3 with exhaustion. These flags describe tutorial records, not mission results.

## Chapter 1 bedroom paint and repairs

Read active content tags through socialposts._tag_ids. C01-003, 004 and 005 each start from C01-002. Among the five tracked story fields, only the colour tags distinguish those three deltas. Replace only the existing colour ID in the active tag row. Require one known colour, a matching prior value and unchanged repair evidence. Reject duplicates and concurrent writes to the same section. Leave the two common paint markers 1b7c6663 and 99a53e04 intact.

| Choice | Active tag | First observed |
| --- | --- | --- |
| Tropical Green | 13e98ee5 | 003 |
| Stormy Blue | 9178b56a | 004 |
| Pastel Peach | 83fa55ba | 005, then 006–014 and reference v1.0.3 |

Drywall 61f77822, roof 5eb8f76b, railing d37423b2 and steps c1c27783 appear at 002, 006, 007 and 008. Completion 1d9da236 and task 449725be also change at 008. A colour change leaves those records alone. Later saves retain the colour even when the building is inaccessible. Reload a changed Chapter 1 copy in the bedroom to check visible paint.

## Individual story unlocks

The following eight rules each switch on Unlocked and Visible. The table counts distinct save files, including related checkpoints and modified saves. It does not measure typical player progress.

| Lookup | Target | Award | Byte 0 | Byte 6 |
| --- | --- | --- | ---: | ---: |
| unlock_mo_tier_2 | d961c9c9 | 1fc6280d | 15 | 4 |
| unlock_mo_tier_3 | 84a9205d | 9c422107 | 15 | 4 |
| unlock_randy_tier_2 | 6f01e888 | 9c2a6ea2 | 15 | 4 |
| unlock_randy_tier_4 | 20804b92 | 80a8b79f | 16 | 3 |
| unlock_dealer_higher | 1d68e3ef | 44d663d6 | 16 | 3 |
| unlock_addict_higher | 1e568b38 | a8d3a266 | 15 | 4 |
| unlock_keys_boss_lower | f1438300 | c865a942 | 15 | 4 |
| unlock_flow_drive_to_town | 5760e7f4 | 9d90fe0e | 15 | 4 |

Mo tier 1 and Randy tier 3 already have Help controls. These are shared save records. A byte change alone cannot establish mission completion, reward delivery or the next available conversation. To verify the effect of a tier, capture the same unmodified playthrough immediately before and after the associated interaction, compare all tier bytes and the related award, then reload to check the available dialogue. Do not copy a later chapter’s flags as a group.

## Help topics share story records

These are the same saved bytes used by the Help references and the named reward targets. A topic title alone does not describe the consequences of changing one. A matching title does not prove a mission has completed. For example, the Vehicle key cloner topic uses Randy tier 3. The actual Key Cloner access flag is a different record, 80718941.

| Help topic | Record | Reward lookup | 999% state |
| --- | --- | --- | ---: |
| Bank accounts and ATMs | ac89b6e5 | unlock_flow_chapter_001_bank | 6 |
| Combat focus | eaf13728 | unlock_flow_intro_plane_dinner_date | 6 |
| Pay ’n’ Spray | ce0da2ba | unlock_flow_keys_boss_car_collateral_completed | 6 |
| Teamwork and switching | 82f3759e | unlock_flow_robbery_montage | 6 |
| Hunting | bf441acf | unlock_flow_story000_hunting | 2 |
| Treasure hunting | e0a9593a | unlock_flow_story000_kenton_treasure_charter | 15 |
| Meditation | 64b18256 | unlock_flow_story000_meditation | 0 |
| Relationship level | 2b6320a2 | unlock_motel_wake_up | 6 |
| Vehicle management | e698e437 | unlock_mo_tier_1 | 6 |
| Vehicle key cloner | 05be160e | unlock_randy_tier_3 | 6 |
| Selling goods to fences | a91daa7f | unlock_shop_rent_and_motel | 6 |

To isolate a trigger, compare a save before the event, one after the event before opening Help and one after reading the topic. Compare the next available task as well as the Help entry. Do not equate the reference state with an unlock-all value.

## Bank and airport preparation

The indexed-ids dataset links 18,988 nonzero references across 1,002 PSIN source labels to 3,774 distinct pairs. For these files, check the type 22 table length, 8-byte entries and a 16-byte reference with a field type, 32-bit ID, zero-based index and tag 261. The heist unlock table uses field type 459292749. Read the 64-bit entry at that index. Matching spellings exist for both IDs in 1,347 pairs. Another 88 have only a 32-bit lookup. Preserve the other 2,339 without guessed names.

The ordered unlock blocks in 647569357738eafc.zmt and 44bb20d095a4f029.zmt match all 17 bank and nine airport unlocks in heistprep. Monty’s intel at bank index 48 links fa0ce8b8 to 4110d858d709a89c. The label describes a game observation. It is not a recovered internal name. Three airport tasks have paired names for recruited bodybuilders, bags delivered and TSA hacked.

Check ScriptHeist e9bcf3c7 for one active bank board and an unfinished finale. Hidden Charges must have one or two towers already. Each additional tower requires both the global and bank entry. Insert intel only after The Missing Link d27a069b when the existing board permits it. Leave Company Property, finale, airport, chapter and task records alone. Completion never requires writing every possible unlock.

The early save has neither board active. Company Cars has the bank complete and airport pending. Both are complete on the 999% reference. Use a disposable synthetic board to exercise eligible writes. For in-game verification save with one tower after Hidden Charges and with missing intel after The Missing Link, then check the planning board and next mission after each isolated change.

## Encounter cooldowns

Across 14 Chapter 1 checkpoints, an early save, the reference and a modded Chapter 4 checkpoint, 266 encounter families appeared. Of these, 173 have script names whose hashes reproduce the stored family ID. The remaining 93 are unidentified. Human labels are summaries. Use the family, variation, category and original row when addressing an expiry. Cooldown groups and engagement counters are independent.

Kingfishers ambush (0455c0fd) was absent through C01-008. After the reported attack and Donny call, C01-009 contained 3561196 on variation 0 / category 0, plus 4294967295 on 2 / 2 and 3 / 1. The first fell to 2060449 by C01-014. The other two remained at the sentinel. This distinguishes a running timer from permanent records without assigning a reward or replay outcome.

Check one expiry reset on a spare copy, reload and repeat the same approach in the same conditions. Compare family engagement and new expiry records against an untouched control. A reset does not guarantee a repeat encounter or reward. Do not equate switch scenes with chapter selection.

## Story-linked Help records

In uiHelpDataset, field 11 is UnlockId. All 30 populated references lead to distinct English label keys and 11 unique saved IDs. Match each ID in the paired unlock arrays in 6df5d2cf and 7f587594 and require a unique occurrence. The dataset Help unlocks table gives the source offsets, labels and observed values.

All 11 were zero through C01-011. Selling goods to fences became 6 between the 02h05 car repair and 02h18 Lab Fees checkpoints and stayed 6 through Pipework. Separate the lockbox, Brian call and acid deposit in a repeat playthrough to identify the trigger. Pay ’n’ Spray remained zero after the repair despite mod shops becoming available. Treat these as distinct systems.

The 999% save uses 6 on eight records, 2 on Hunting, 15 on Treasure hunting and 0 on Meditation. The modded Chapter 4 checkpoint differs on Meditation only. These are stored byte patterns, with no universal enabled value. Copying an observed state may affect gameplay outside Help. For a console check change one entry in a spare slot, compare Help before and after reload, then test the linked activity independently.

## Replay text and branch identity

The replay table contains 145 distinct mission IDs. All 115 distinct aliases in the Story Recap catalogue have an exact replay text match. Branch review covers 143 rows with 142 distinct members. Of those members, 124 have an exact description, including nine outside the recap aliases. The same member occurs twice in the branch matrix, so 125 rows can have text.

Match the member ID directly. A shared title, a parent mission or a results owner does not establish which alternative ran. A description explains a possible replay. Only a separate saved record can establish completion. Continue collecting controlled Chapter 1 checkpoints before changing story state, housing or choice-dependent follow-up missions.

[Read the metadata evidence](mission-evidence.md) · [mission-keys](mission-keys.tsv) · [story-links](story-links.tsv)

[All topics](../README.md) · [AI file list](index.json)

Check prerequisites before writing progression or rewards.

[Mission and stage playbook](../../06-completion-dead-angles.md#mission-playbook-for-batches-of-up-to-15-manual-saves) · Plan a separate playthrough and verify chapter transitions.

## Guides and data

- [mission_totals.py](../../../app/mission_totals.py)
- [field-guide.md](../../sections/story/field-guide.md)
- [06-completion-dead-angles.md](../../06-completion-dead-angles.md)
- [story-recap-fields.tsv](../../sections/story/story-recap-fields.tsv)

## Catalogs

- [story-order.json](../../sections/story/story-order.json)
- [heistprep-catalog.json](../../generated/heistprep-catalog.json)
- [sidemissions-catalog.json](../../generated/sidemissions-catalog.json)
- [storyblock-catalog.json](../../generated/storyblock-catalog.json)
- [storyfixes-catalog.json](../../generated/storyfixes-catalog.json)
- [storyhair-catalog.json](../../generated/storyhair-catalog.json)
- [tasks-catalog.json](../../generated/tasks-catalog.json)

## Reference logic

- [heistprep.py](../../engine/heistprep.py)
- [sidemissions.py](../../engine/sidemissions.py)
- [sidemissionsdata.py](../../engine/sidemissionsdata.py)
- [storyblock.py](../../engine/storyblock.py)
- [storyfixes.py](../../engine/storyfixes.py)
- [storyhair.py](../../engine/storyhair.py)
- [tasks.py](../../engine/tasks.py)

## Constants

- [heistprep__CHARGES.json](../../generated/named/full/heistprep__CHARGES.json)
- [heistprep__TOWERS.json](../../generated/named/full/heistprep__TOWERS.json)
- [sidemissions__OFFERED_STATES.json](../../generated/named/full/sidemissions__OFFERED_STATES.json)
- [sidemissions__OPTIONAL_TYPES.json](../../generated/named/full/sidemissions__OPTIONAL_TYPES.json)
- [sidemissionsdata__REFUSED.json](../../generated/named/full/sidemissionsdata__REFUSED.json)
- [sidemissionsdata__TASKS.json](../../generated/named/full/sidemissionsdata__TASKS.json)
- [storyblock__CHARACTERS.json](../../generated/named/full/storyblock__CHARACTERS.json)
- [storyblock__GEARUP_GUNS.json](../../generated/named/full/storyblock__GEARUP_GUNS.json)
- [storyhair__BEARDS.json](../../generated/named/full/storyhair__BEARDS.json)
- [storyhair__BROWS.json](../../generated/named/full/storyhair__BROWS.json)
- [storyhair__COLOURS.json](../../generated/named/full/storyhair__COLOURS.json)
- [storyhair__JASON_STYLES.json](../../generated/named/full/storyhair__JASON_STYLES.json)
- [storyhair__LASHES.json](../../generated/named/full/storyhair__LASHES.json)
- [storyhair__NPC_STYLES.json](../../generated/named/full/storyhair__NPC_STYLES.json)
- [storyhair__REASONS.json](../../generated/named/full/storyhair__REASONS.json)
- [storyhair__STYLES.json](../../generated/named/full/storyhair__STYLES.json)
- [storyhair__WHO.json](../../generated/named/full/storyhair__WHO.json)
- [tasks__COUNTER.json](../../generated/named/full/tasks__COUNTER.json)
- [tasks__KNOWN_OPTIONAL.json](../../generated/named/full/tasks__KNOWN_OPTIONAL.json)
- [tasks__PCT.json](../../generated/named/full/tasks__PCT.json)
- [tasks__SEEN_IN.json](../../generated/named/full/tasks__SEEN_IN.json)
- [tasks__SIDE_MISSIONS.json](../../generated/named/full/tasks__SIDE_MISSIONS.json)
- [tasks__STORY_TITLES.json](../../generated/named/full/tasks__STORY_TITLES.json)
- [tasks__TYPES.json](../../generated/named/full/tasks__TYPES.json)

## Additional references

- [mission-layout-leads.tsv](mission-layout-leads.tsv)

## Review saved replay results by chapter

Expand a title to inspect its saved results. Choose a chapter, use the current filters or pick individual results. Review proposed best times, medal codes or challenge bits before applying. These edits affect replay results. They do not rewind the story, select alternate choices or change a safehouse.

Three fixtures each exposed 143 result records and 429 individual editable values. The released v1.0.2 save lists 442 mission and task rows across seven tabs. The 143 replay results contain 129 positive times and 14 zero times. Medal codes are numeric. Grades and the gameplay meaning of individual bits need controlled before and after comparisons.

## Inspect story state and re-offer eligible events

Open **Story Recap → Story state & events** to check the saved chapter tags, last title, story completion records and script activity. Expand an available event, read what it changes and stage it for Apply. The 1010 x Grotti Collab action marks Lucia’s existing post as read. It does not award the car or garage. No Paws Clause and Raul’s call are experimental and require explicit opt-in. Bad Driver shows status only.

A chapter tag, highest completed chapter tag and recorded mission result are distinct. Commands can represent conditions or timers. Their count cannot establish which mission will start next. No general chapter rewind is established. Use the [capture guide](capture-guide.md) and [15-row worksheet](mission-captures.tsv) to isolate transitions.

## Follow heist progress and compare mission results

Choose **Story Recap → Story state & events → Heist preparation** to see both heists, Hidden Charges tower progress and Monty’s intel. Use the chapter picker to jump to a title in the current filter. Compare opens the changed time, medal code or first changed challenge bit.

A replay time, medal code and challenge mask can exist without a completion entry. Slam Dunk in the Moses baseline and Lawyer Up in Company Cars now appear in their verified chapters 2 and 4. Unknown chapters stay Unassigned. Three fixtures exposed all 429 controls exactly once. Heist evidence comes from one ScriptHeist section. Recorded requirements do not prove that a particular mission can launch. No change to heist flags or story progression is made by viewing this panel.

## Mission branches and evidence

[Save Garage mission grouping by NotHGM](https://github.com/NotHGM/save-garage/blob/d0eb3fda972e5bd9cd8600da6db3a061d503a198/engine/missions.py#L91-L204) covers 115 distinct completion IDs including all 99 in our Preview 11 chapter index. The difference is 16 records, not 16 new missions. Seven occur in the 999% reference. See the table below. Presence confirms the record, while grouping follows the external catalogue.

Read ScriptGameCompletion per mission part. Any listed alternative can satisfy a part. Require all parts for a whole title. Keep all observed IDs and show positive highestmedal evidence separately at qualifier zero for the part's stats owner. Do not infer player decisions from an edited reference or generate every mutually exclusive branch.

| Reference | All parts evidenced by records | Additional titles relying on stats | Total under this catalogue |
|---|---:|---:|---:|
| Genesis | 2 | 0 | 2/101 |
| 999% v1.0.3 | 98 | 3 | 101/101 |

Ambulance Chaser, Play Nurse and Daily Driver use the stats fallback in 999%. Ocean Beach has only the autolaunch record there. Both prologue IDs occur in Genesis. These counts do not measure vanilla completion percentage. [Garage dependencies](../garage/README.md#safehouses-and-parking) require separate checks before any chapter change.

| ID outside chapter index | Proposed title | 999% v1.0.3 |
|---|---|---|
| `030b538d` | Play Nurse | Absent |
| `03cdad54` | Thrillbillies | Present |
| `11609837` | Spin on This | Present |
| `2625203a` | Ocean Beach | Absent |
| `32367abd` | Ocean Beach | Present |
| `4f235ee9` | Tyrone | Present |
| `69804b7d` | Delivery Day | Present |
| `7e930962` | Coming Home | Absent |
| `8d56c37d` | Crosstown Traffic | Absent |
| `94e786df` | Twist Wrist, Smash, Grab | Present |
| `9d45afc5` | Overnight Charges | Absent |
| `ab5b5242` | Gear Up | Present |
| `d87e30f8` | Behind on Payments | Absent |
| `de5b4ebf` | Dubious Provenance | Absent |
| `e0f59574` | Checking Out | Absent |
| `ea21629b` | Play Nurse | Absent |

## Chapter presentation

The 101-title catalogue preserves distinct editable result owners. Keep the 99-ID chapter order as a historical placement index, then resolve aliases through the catalogue. Respect existing side mission placements when they differ from reference chapter numbers. Treat a positive medal without a matching completion record as inferred progress. A zero result is not a pass. Editing replay stats can change the inference but does not advance the story.
