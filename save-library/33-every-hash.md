# 33 — Every hash

Use Hash lookup ([part 1](generated/hashes-and-pairings-1.tsv) and [part 2](generated/hashes-and-pairings-2.tsv)) or run `python save-library/join_hashes.py` from the repository root for one file. [Column guide](sections/hashes/lookup.md). The raw merged index is the input to this export.

The docs. Each file under `generated/named/` is the full list. A hash with a name has `label` and `grade: named`. A hash we have and have not named is still in the file, `label: null`, `grade: unknown`. Nothing is shortened to a count or a sample.

The merged list includes [race reward unlocks](generated/race-rewards.tsv) and [Standout preset pairings](generated/standout-pairings.tsv). [Typhoon Squalo](15-vehicles.md#standouts-and-wymans-collection) is verified by model elimination.

The merged list keeps source names and local labels side by side. Inferred means a provisional match based on clues such as catalog order. Random means a placeholder assignment. Both appear under Unverified suggestions. Matching IDs alone cannot prove display names. Index rows are decimal mission indexes. Hash64 includes activity ContentIds.

[Kenton catalog](generated/kenton-treasures.json) includes 41 pickups, two site keys and two search tasks. See [Collections](10-collectibles.md#kenton).

[Gang loot label pairings](generated/gang-loot-pairings.tsv) and [task hashes](generated/gang-loot-tasks.json) are separate catalogs. See [chapter 18](18-gangs-robberies-radio.md#key-loot).

## Hashmap import 2ec8c3ffa709

The source contains 538,241 distinct entries. Compared with the previous merged index, 85,275 IDs were new and 859 previously indexed IDs gained a source name. The [import report](generated/hashmap-2ec8c3ffa709-additions.tsv) classifies 419 of the new IDs as existing because the refreshed project scan independently references them. Three radio category names kept their spelling and gained a more specific type. Their previous types are in the report.

The combined table preserves 466 alternate names in Review notes. The portable pairing ZIP also includes a source-tagged alternate table. At `0x3f1ad693`, both `kellyartpuzzle` and `murderislandtranq` reproduce the exact hash. Resolve the name using the event context. At `0x552dcc09` only `PrespawnedMaxRate` reproduces the exact hash. Keep `CurrentTrackPlaybackFraction` as a contextual alternative. The 13 newly named open racing stats do not establish venue assignments.

## Hashmap import 07bcec962e7d

The [additions report](generated/hashmap-07bcec962e7d-additions.tsv) contains 17,945 new IDs and 139 existing IDs with new source names. The remaining 428,552 entries matched existing source names and types. All 446,636 incoming entries were checked against the merged catalog using lowercase hexadecimal IDs. Both Mill Station task names match chapter 18. Leonida label IDs `fd6b9053` and `39a9bae8` are paired from save evidence in chapter 18.

Import a new three-column list with `python save-library/tools/merge_hashlists.py --import-list Hashmap.txt`. A filename plus the first 12 SHA-256 digits identifies each import in Lists. Duplicate IDs or conflicting incoming names and types stop the import before replacement.

## Hashmap import 2c7ba216ab9d · 17 December 2026

All 451,626 incoming rows matched after import. The [77 additions](generated/hashmap-2c7ba216ab9d-additions.tsv) include 73 new IDs and four existing IDs newly named for three county basketball records and a Thrax neon slot. None changed the [192 open pairings](generated/open-pairings-20261217.tsv).

The [26 world event candidates](generated/world-event-candidates-20261217.tsv) join 32-bit event IDs to 64-bit content IDs by identical source labels. Preserve their candidate status until independently verified. The other 25 additions cover 22 vehicle slots and three basketball records.

## Hashmap import c8a55d75cd52

The [change report](generated/hashmap-c8a55d75cd52-additions.tsv) records 4,905 new IDs, eight new names for existing IDs and one reviewed type change. The name of `0x50bee929` remained `light_tint_rear_purple_01`. The previous type is retained in the report. All 451,549 source rows matched the merged index. Use `--update-type 0x50bee929` when repeating this import against the previous version.

## Files

| File | What | Rows | Named | Unnamed |
|------|------|-----:|------:|--------:|
| `qualifier-labels.json` | Game text on a qualifier hash (shops, animals, stunts, vehicles) | 2843 | 2843 | 0 |
| `owner-labels.json` | Stat owner hash → mission or place title | 134 | 134 | 0 |
| `game-stat-labels.json` | Every stats-screen line (base, qualifier, owner, label) | 393 | 393 | 0 |
| `item-labels.json` | Game text keyed by item hash | 221 | 221 | 0 |
| `item-internal-names.json` | Every recovered item internal name, hashed | 965 | 965 | 0 |
| `slot-names.json` | Every inventory slot name, hashed | 554 | 554 | 0 |
| `stat-field-names.json` | Every stat child-field name, hashed | 340 | 340 | 0 |
| `clothing.json` | Every wardrobe hash in garmentnames, with its display name | 5722 | 5722 | 0 |
| `items.json` | Every wardrobe and gear item row, fields included | 7045 | 4691 | 2354 |
| `game-item-names.json` | Game item-database names | 6973 | 6973 | 0 |
| `vehicles.json` | Game vehicle model names | 1 | 1 | 0 |
| `colourways.json` | Game colour and print names on a garment hash | 20 | 20 | 0 |
| `guns.json` | Every gun hash, name when the catalogue has one, full recipe | 96 | 96 | 0 |
| `gun-recipes.json` | Every verified gun recipe, every part | 18 | 18 | 0 |
| `stunt-jumps.json` | All 130 stunt-jump hashes with place name, pin, challenge, county | 130 | 130 | 0 |
| `base-jumps.json` | BASE jumps and confirmed pin matches | 25 | 25 | 0 |
| `knife-flights.json` | All 40 knife-flight hashes | 40 | 0 | 40 |
| `under-the-bridge.json` | All under-the-bridge hashes | 202 | 0 | 202 |
| `tattoos.json` | Every parlour tattoo hash, name when the game has one | 772 | 687 | 85 |
| `cards.json` | All 480 collectible cards | 480 | 480 | 0 |
| `vehicle-rename-words.json` | Every phone vehicle-rename word | 119 | 119 | 0 |
| `outfit-internal-names.json` | Every outfit piece internal name | 54 | 54 | 0 |
| `outfits.json` | Every bundled outfit, full piece list | 443 | 443 | 0 |
| `barberdata-names.json` | Barber styles | 397 | 397 | 0 |
| `hairdata-names.json` | Hair names | 2394 | 2394 | 0 |
| `gunvariants-recipes.json` | Gun variant recipes | 23 | 23 | 0 |
| `gamekits-labels.json` | Game kit labels | 15 | 15 | 0 |
| `gamekits-recipes.json` | Game kit recipes | 14 | 14 | 0 |
| [race-challenges.json](generated/named/race-challenges.json) | Race Challenge qualifiers in map order | 13 | 13 | 0 |


## Fields on a jump hash

The hash is the parent. The card reads these children on that same hash.

| Child | Meaning |
|-------|---------|
| `found` | The jump is known |
| `completionstate` | `1` landed. `3` landed plus the stunt-jump challenge, or a base jump under par |
| `numtimescompleted` | Repeat count |
| `partimecompleted` | Base jumps only. The par tick |
| `fastesttime` | Base jumps. Best time in milliseconds |
| `farthestdist`, `fastestspeed`, `maxairtime`, `mostheightgained` | The run |
| `mostflips`, `mostrolls` | On the stunt jumps that have them |

Under-the-bridge and knife flights stay at `completionstate` 1.

## Every other engine table

`generated/named/full/` is every plain table in `engine/*.py`, whole, not a sample. Index: `generated/named/full/_index.json`. A table that calls a function at load time is listed there as skipped. It is still in the engine file.
