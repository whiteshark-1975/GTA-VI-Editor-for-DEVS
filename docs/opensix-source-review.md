# OpenSix source review · 25 December 2026

## Retained source audit

This review covers 10,654 export entries and 43 distinct save snapshots. The local ledger assigns every entry a source family and a use or evidence gap. All 6,766 metadata paths have a digest link to research tables. Those paths represent 6,577 unique payloads. Of the other entries, 2,347 are English tables, 746 are script indexes and 795 have names only. A matching digest proves a file was accounted for. It does not mean every field is understood.

### What changed after the first review

- A 672,576-byte DATB contained 4,454 distinct 16-byte identifiers. Each identifier precedes the four-byte record ID and type. Reading it after the type attached it to the next record. The corrected layout independently links all 293 noninteractive events. One apparent aftermath ID belonged to repeated eight-byte pairs and was excluded.
- Using the first 64-bit lane of MurmurHash3 x64 128 over the little-endian UUID matched all 1,489 distinct UnlockedWorldEvents members and all 125 ContentIds observed in activity pools. The other 2,840 source IDs have no demonstrated membership in those arrays. They are excluded from the grant list. A literal search of UUID text or halves missed this relationship.
- The previous range map paired a sorted pool list with a separately ordered course list. All 12 labels were wrong. Rebuilding by ID and difficulty reproduced all 42 tier relationships. The 999% reference contains all four milestones on each tier plus two DNF records and one failed attempt. Historical attempts are preserved.
- Of 41 racing entries, 39 have exact Stats qualifiers. Two retain their own pool identity without a verified Stats course. The three Gellhorn pools stay distinct. Fourteen drone launch hubs match three route letters each. All samples have either every milestone or none. Test an individual flight before linking writes.
- All 4,076 LSCH documents yielded structure records. A scan of 3,801,737 hash fields against inventory and saved unlocks found 12,600 distinct relationships grouped by source, structure, field and ID. This overlaps the earlier four-family scan. Values that appeared in edited saves remain examples. For money, a stack of wallets is separate from the ordinary per-wallet limit.
- Mission planning trees contain nine exact links among 13 ContentId attributes. The retained files do not establish complete branch conditions, character moves or later rewards. No chapter rewind is implied.

### How to check these findings

Start in the dataset with datb-identities, datb-save-links and world-unlock-links. Compare activity-content-stat-joins with range-pool-corrections, drone-route-joins and the library's generated/contentpools-race-range-map.json. For physical builds use preset-coverage and preset-parts. For other items use schema-item-matches, weapon-missing-item-slot-leads and garment-shop-links. The save history includes modded snapshots. Repeat observations in related saves are not independent game tests.

## Drone route comparisons

Use Top Fun to find differences between a route result and saved finish or par records. The catalogue pairs 14 named launch hubs with route letters A, B and C. All 43 saves had all or none of the milestones. An isolated flight is still needed to verify the individual pairings in game. Editing Stats preserves the milestone history.

## World event unlocks

Story Recap offers 1,489 world event unlocks observed across 43 snapshots. Filter by type, search and presence. Review the visible page before bulk changes. Entries without verified names use numbered labels. Membership can affect which events appear and does not complete a mission or reset an encounter timer.

## Race and range results

Racing identifies 39 course qualifiers and separates three Gellhorn result pools. Two pool entries lack a verified Stats course. Shooting ranges compare all 42 tiers with their own saved milestones. Match adds missing milestones up to the saved medal for an existing, verified pool. Apply a changed medal first. Existing results, scores, attempts and unrelated courses are preserved. No new pool is created.

## Story record types

Story Recap shows the source type for 113 of 115 grouped completion IDs and 130 of 143 branch members. Combine the record type and result filters. A group can contain several types. Unmapped records remain visible. Editing a result does not replay a mission or restore earlier world conditions.

## Observed unlock states

In Progression review, open the advanced saved unlock list. For 2,045 exact catalogue identities, observed values and counts show how that item appeared across 43 snapshots, including modified saves. A click fills the input. You can still type a different byte. Missing entries are excluded. Observed values do not guarantee an effect.

## Wardrobe shop references

Use Shop reference in Wardrobe to narrow the garment list, select individual items or grant the filtered group. The catalogue links 31 Lucia garments and 32 Jason garments to nine shop labels. Changing stores excludes previous selections from other stores. The reference does not guarantee current stock. Saved availability is separate from inventory.

## Vehicle builds and compatible parts

In Garage choose a destination and search source configurations by model and preset. Of 3,514 structurally verified builds, 2,094 pass the ordinary garage picker checks. Comparison entries explain what is missing. Choosing a preset applies the source build, not later changes made to a donor car. Official standout discovery remains independent. Parts are scoped to model, base specification and slot. The combined catalogue contains 468 additional mods on 267 models, including 237 stitching colours. Source conditions and in-game appearance still require console testing.

## Vehicle source reconciliation

All 1,941 resources passed the typed vehicle extraction. The repeated definitions collapse to 367 specs and 3,879 explicit presets. 17,946 of 61,439 mod IDs have multiple source definitions. Independent catalogue evidence confirms 13,826 mod-item relationships. Preserve variant and condition information for the remainder. Procedural recipe variants are separate from explicit builds.

The earlier 816 model-set references resolve to 802 matching models, three conflicting models and eleven missing presets. The two Coquette2 links reference Coquette4 specs and one V-STR link references Phoenix. All 25 procedural recipe links now resolve. The Comet samples share the source spec but contain different installed parts. The editor uses the ordered source builds and preserves the distinction between an identified saved preset and its actual current equipment.

Across 4,076 LSCH files the targeted comparison checked 4,168,523 field values, including repeated occurrences. All 9,936 prior matches now have dispositions. Among 45 candidate weapon items, 33 occur only as zero-valued unlocks and 12 are absent across 43 snapshots. No item was present as a fitted inventory record. A valid equipped example would establish the missing data.

## Active content flags

In Story Recap open Active content flags to review or edit one tag at a time. The 437 named flags come from saved membership and verified name lookups. Of these, 21 also have direct TagId references in the typed game resources. A chapter or safehouse flag alone does not reconstruct the associated missions, move the player or restore dependent records.

## Watch world records

In Collections → Exploration → Luxury Watches, open Watch world records. The 13 sites come from 38 saved observations. Use a nearby landmark and coordinates to identify the site. Recording a site copies its observed expiration data. Clearing a site removes the associated record. Neither action changes inventory. Respawn timing and in-game effects remain unverified.

## Coverage and remaining evidence

The local source ledger has 10,654 rows. All 6,766 metadata paths join to at least one table by digest, including structural inventories. The English sources supplied 579,495 rows from 2,347 files. The 746 script indexes include 176,019 references, with 31,262 matches to the four targeted lists. The remaining 795 archive or media entries have no retained payload. Some inputs contribute through names or earlier aggregates. The digest count is a lower bound on provenance, not a percent decoded. The 21-family review covers 22 additional payloads and distinguishes 9,936 typed ID overlaps from confirmed save relationships. See the dataset tables remaining-family-disposition and typed-family-identity-joins.

| Area | What still needs evidence |
| --- | --- |
| Missions, contacts and schedules | The retained script indexes expose names and offsets without branch logic. Capture adjacent saves for both choices, including follow-up calls, rewards, safehouses and chapter transitions. A death record alone does not establish a branch. |
| Kit definitions, stickers, skin and decals | Match a change to an individual saved slot and owner. Runtime layouts and texture coordinates alone do not identify a write target. |
| Item interactions, gang layouts, ATMs, door and drop definitions | Compare arrival, opening and pickup separately. No new persistent object write follows from the template IDs alone. |
| Watch locations | Record a pickup and return visit to establish respawn behaviour. Confirm the associated inventory item separately. |
| Garage recipes and weapons | Obtain installed parts for unmatched builds and acquired examples for missing items. Compatibility of a model or slot does not imply a complete saved item. |
| Source formats | The 0DRP reader now covers all 1,941 resources. The 59 PMAP resources have indexed descriptors. The RBF0 help dataset confirms all 11 existing unlock IDs. Its other UI and motion resources have no additional verified saved relationship. |
| Rendering and AI | Dispatch, behaviour graphs, animation, lighting and materials supply runtime references. No additional persistent field is verified. |

### Regression scope

The final discovery run passed 690 of 691 tests. A remaining test expected numbered race labels. Its replacement checks all 205 edit paths by exact identity and passed separately. Both affected browser checks passed. The packaged editor read 90 views and exported its sample unchanged. The local gallery verified 108 sections and 115 images. The 999% reference and original library sample retained their baseline checksums. No PS5 behaviour is implied by these checks.

Focused tests supplement the full suite. Body, gun, handling, named death records and outfit groups passed export and Undo checks on working copies. The shop regression group passed 33 tests and the 25 encoded clothing groups each rebuilt and parsed on the reference copy. Console behaviour remains a separate check.

## Shop colours and clothing combinations

In Wardrobe, filter by the game's primary shop colour. The catalogue has 5,252 usable chips and 384 transparent entries. Chips also appear on matching barber, manicure, tattoo, gun and phone case choices. A chip represents a colour, not the finished texture. Choose a clothing combination to stage its pieces on an eligible look. Unlisted layers and existing outfit names stay in place. The 25 groups include four variations of named packs. A group can be a partial outfit.

## Persistent character death records

Story Recap shows the 18 people identified in persistent death records. Search or filter, mark or clear matching records, then use Apply changes. The early test save had none and the 999% reference had 17. These records are independent of mission flags. Clearing an entry has no verified effect on character revival or quest availability.

## Vehicle model sets and handling

The four PSIN families contain 3,505 sets with 7,039 vehicle rows. Of 816 single-model preset links, 198 confirm earlier standout identities and 618 establish other relationships. Another 25 recipe IDs identify a single model. Across 43 snapshots, 70 saved rows match. Two distinct Comet S2 race builds appear in the donor saves.

Handling inheritance resolves 340 reference rows. Of the 285 performance entries, 281 have a direct name match. The existing values agree on 325 mass, 263 brake and 263 steering comparisons. Missing reference values stay blank.

## Appearance and wardrobe

OpenSix kit_settings ties 486 kits to 38 groups and independently confirms 432 of 438 existing reference entries. The editor offers nine Jason and eleven Lucia body choices on individual looks. Seven additional Lucia categories with 82 values come from the modified donor. Their presence in a save establishes a separate editing case and does not prove normal gameplay availability.

The surface catalogue maps 25,000 entries to 49,008 texture references. It covers the 1,154 prior weapon surface IDs. No direct saved inventory match establishes a new editable texture slot.

## Typed weapon data

The 619 weapon specification and runtime slot pairs each connect to one inventory slot. The 45 additional item candidates lack a verified engine item representation. See the dataset tables weapon-runtime-slot-bridges and weapon-missing-item-slot-leads for the evidence.

The parser identified the structure of 4,076 PSIN payloads with LSCH descriptors. A further 59 use PMAP. Reading the structure is the first step. Each field still requires a verified meaning and an exact match to the editor.

The 112 weaponinfo files supplied 168 specifications, 825 presets, 256 recipes and 121 damage profiles. The 1,081 direct preset and recipe links agree with all 268 prior adjacency matches and add 813 associations. One indirect name refers to another loadout. Five names occur only in loadouts.meta without a retained preset or recipe definition.

Of 2,055 component references, 1,584 match the existing engine’s kit, part and slot checks. That includes 496 additional matches across 44 weapons. The 209 selected configurations describe 1,943 part entries across 41 specifications. No full variant or mission is awarded.

The 999% test fixture gained 1,224 available fitting actions across copies plus 11 additional choices for parts already owned. The early fixture gained 12 fitting actions. Those are available operations, not claims that every combination was tested on a console.

## What the archive supplied

| Source | Evidence | Editor consequence |
| --- | --- | --- |
| VehiclePerformanceData_water.meta and VehiclePerformanceData_nonWater.meta | 285 exact model IDs with ten parameters each | Compare current, selected and candidate models. 144 exact picker choices. All 34 watercraft are comparison references. |
| LocationNameLookups.meta | 2,280 interior rows, 1,653 distinct label and coordinate combinations, 1,137 with English labels | Search and focus interior points and open the nearest existing Atlas pin. No marker is auto-cleared. |
| Loot container and item catalogues | 12 special valuables and three additional pocket documents | Edit one or grant a filtered group for either character. The 76 Pocket IDs are accounted for. The catalogue establishes the slot and quantity limit. Game use still needs confirmation. |
| compressedRecipeTints.meta and livery rules | 307 secondary names linked by exact model and brand to 783 distinct model and part pairs | Identify related parts. Only the existing same-model and same-slot controls can replace them. The packed tint array does not establish a saved paint code. |

## Where the evidence came from

The full test run started after the livery changes and passed all 664 tests. Later weapon and body changes have separate regression and browser coverage. The packaged editor loaded 90 views and exported its sample unchanged after the body editor was added.

Bedroom paint choices and the repair sequence came from the player's Chapter 1 checkpoints. Playback state, message status, phone presets and schedule pairs came from saved records. They are separate from archive-derived improvements. Reusing an existing name in a newly established relationship does not count as a new hash.

## Inventory and limits

Of the 1,942 unique zero-prefix payloads, 1,941 share the 0DRP marker at offset 16, the value 122 at offset 20 and a valid internal reference at offset 8 relative to 0x50000000. One lacks that layout. Vehicle definitions from this family reconstruct all 184 existing engine standout builds. The remaining ZASD file contains 30,683 indexed records. One layout supplies 279 vehicle model matches. Another supplies moving-part names. No independent save edit follows from ZASD.

The source inventory includes 10,654 paths. They comprise 6,766 metadata files, 2,347 English resources, 746 scripts and 795 archive or media entries retained as inventory only. Repeated metadata accounts for the difference between 6,766 paths and 6,577 unique payloads.

| Retained metadata | Unique payloads | Scope |
| --- | ---: | --- |
| XML | 433 | 165 distinct roots. The dataset indexes all 433 by archive label, checksum and root. |
| PSIN | 4,135 | Structured binary. A file count alone does not demonstrate decoded coverage. |
| Zero prefix | 1,942 | Includes nonempty binary structures. A zero prefix does not indicate an empty resource. |
| RBF0 | 24 | Separate binary layout. |
| JSON | 20 | Export and entry manifests. |
| Other | 23 | Reviewed individually in other-payload-structure. The large DATB supplied activity, story and event identities. Rendering tables still have unknown fields. |

The retained decoded database contains 23 documents with 173,757 indexed entries across 21 populated documents. The other two contain empty loot arrays. See the dataset tables plain-xml-sources and decoded-sections. The private evidence ledger stays outside the release. No original archive is required to reproduce the XML comparison from the retained SQLite database.

The 43 distinct readable save snapshots include related checkpoints and modified saves. Of 197 observed bag contents, 194 belong to trunks and two to one carried bag. A third holder context contains the remaining row. Preserve all three contexts independently.
