# 12 — Animals (DiscoverableMemory)

## Confirmed progress associations

[Animal study and variant evidence](sections/animals/README.md) supersedes the older grouping hypotheses below. The game metadata now confirms 29 animal aliases. Each saved variant has its own Examined flag. Neither a parent flag nor an alias flag establishes a photograph.

## Individual sightings and examination

An empty species row offers two choices. The portrait adds a sighting (flag 1). Examined stages a single combined addition (flag 3). Clearing Examined keeps the pending sighting. Clearing the sighting cancels both. Existing direct sightings can switch between 1 and 3. Variant evidence alone never supplies a writable parent flag. A Seen record alone cannot prove a particular age or sex.

The modified editor accepts one animal_discovery operation per new ID at /animals/<id> or /animals-examined/<id>. Both count once toward discovery using the standard and Other rules below. The group preset remains Seen only. Saved filters use recorded flags until Apply.

The eight pages show 255 species. Two reviewed saves each exposed 1,461 matching per-species values across 12 metrics. Hunting shows sold and kills, fishing shows caught, largest catch (kg) and lost, cats and dogs show petted, praised, fed and scolded. Other pages lead with photos and attacks on the player. More stats shows additional matching counters including hunting income. Only the two counters documented below support experimental creation. Duplicate records remain protected. Browser export and Undo verified a mixed selection. In-game persistence remains untested.


## How to

- Section: DiscoverableMemory, **type = 1**
- Flag **`3`** = examined; **`1`** = seen
- Checklist: `totalprogressmade.animalsdiscovered` / `studied.animals` → **100**
- Seven main tabs contain 232 distinct keys. Other adds 23 for **255** in Progress.
  The reference memory contains 277 records. Preserve the 22 additional records
  separately. Memory size alone cannot establish menu membership.
- For Karkinos use `discoverable_name_crab_mutated`. Resolve the duplicate label
  by key. The [animal catalog](https://www.leonidapedia.wiki/animals/) supplies
  internal names to check against the saved hashes.

## Catalog and identity

[Animal pages](sections/animals/animal-pages.json) holds the eight ordered lists. [Animal reference](generated/ref-animals.json) contains 255 named Progress items with page, hash, internal name, label and original evidence grade. The hash lookup ([part 1](generated/hashes-and-pairings-1.tsv) and [part 2](generated/hashes-and-pairings-2.tsv)) contains all 255 internal names. Grade describes the original evidence. Read the actual flag from the loaded save.

The original 245 qualifiers include 232 standard entries, eight Other entries and five qualifiers outside Progress. The engine includes 15 additional verified Other names. The five lookup-only qualifiers remain in `nonMenu` for identification. Never append them as Progress items. All five are present among the 22 extra memory records in both the project and packaged SARC0001 samples. The other 17 extra records are outside this five-name list. Preserve all 22. Membership varies by save. The five are Two-Headed Gator, Tabby, House Cat, Frankenfish and the second Karkinos. They have real memory flags. Their individual counter effects have not been isolated.

## Discovery edits

| New record | studied.animals | studied.0x4fa68fa3 |
| --- | ---: | ---: |
| Standard, any of the first seven pages | +1 | +1 |
| Other | +1 | unchanged |
| Existing Seen changed to Examined | unchanged | unchanged |

Pass explicit nonempty IDs and `flag: 1` to `compendium.apply` for discovery. An omitted or empty filter selects the whole group. Omitting the flag defaults animals to 3 and can promote existing Seen records. The editor validates each ID and rejects stale or inconsistent selections. It updates `totalprogressmade.animalsdiscovered` using the main count capped at 100 and refreshes overall checklist progress. It preserves other records, flags, individual species statistics and original files. No individual page counters are synthesized.

The 255/232 split agrees with the complete SARC0001 and 5/5 on Company Cars. The Other-only delta is the editor rule derived from those counts. A controlled in-game before/after pickup of a single Other animal would independently confirm that delta. Browser tests on a disposable empty copy produced 23/0 for Other alone and 4/2 for Patriot Cat, Dodo, American Alligator and American Eel. These are export and reload tests, not console validation.

## Cross-save checks

Of 140 distinct readable saves checked, 135 matched both menu counts. Ten had 112 overall and 109 standard, including Cartoon Labrador, Mutated American Crocodile and Polar Bear. Seven had 20 overall and 19 standard, including Patriot Cat. These observations support counting Other separately.

Five copies had 241 mapped sightings and a stored overall animal counter of 240. All had 232 standard and nine Other, including Cartoon Labrador. The discrepancy does not identify a faulty pairing. The editor displays both values and pauses new discovery on these copies. It leaves the counters intact.

## Moses Run 14 | In-game cross-check

The Run 13 SARC0013 baseline had 20 visible matches. The Run 14 test added 20 type-1 records from SARC0001, preserving Cheddar Biscuit and Peaches, all existing entries and the 20/19 counters. Only DiscoverableMemory changed. The in-game report contained all 20 original matches and seven additional animals. The editor's direct menu-key count still returned 20 on the exported file. An absent parent key alone cannot establish that its Progress row is missing in-game.

| Progress page | Before by direct keys | Reported in game | Additional entries |
| --- | ---: | ---: | --- |
| Hunting | 0 | 6 | Albino American Alligator, American Alligator, American Crocodile, Green Iguana, Leonida Wild Turkey, Whitetail Deer |
| Fishing | 5 | 5 | |
| Mammals | 0 | 1 | Holstein Cattle |
| Cats & Dogs | 11 | 11 | |
| Reptiles & Amphibians | 0 | 0 | |
| Birds | 2 | 2 | |
| Aquatic | 1 | 1 | |
| Other | 1 | 1 | Patriot Cat only, unchanged |

Six species have matching age or sex names below. This group test cannot establish which individual variants suffice, whether a combination is needed or what counters the game writes after loading. The later player discovery metadata explicitly links the golf-course variant to the albino entry. The imported name csc_eco_finale reproduces the numeric ID but does not establish an animal identity. A fresh save after loading and isolated tests should precede changes to automatic counting. Keep variant records separate from the 255 visible slots.

| Added ID | Imported name checked against hash | Flag |
| --- | --- | ---: |
| `0x007e2424` | `discoverable_name_deer_whitetailed_male` | 3 |
| `0x14a7b0c8` | `discoverable_name_alligator_legendary_golfcourse` | 3 |
| `0x2a11e41c` | `discoverable_name_crocodile_american_adolescent` | 3 |
| `0x39f29f10` | `discoverable_name_deer_whitetailed_female` | 3 |
| `0x3c910496` | `discoverable_name_alligator_american_adult` | 1 |
| `0x42c1fe07` | `csc_eco_finale` | 3 |
| `0x4800420d` | `discoverable_name_iguana_green_adult` | 3 |
| `0x55734002` | `discoverable_name_turkey_floridawild_male` | 3 |
| `0x6db22e99` | `discoverable_name_frankenfish_standard` | 3 |
| `0x7a6fcdab` | `discoverable_name_cattle_holstein_female` | 3 |
| `0x7f371b8d` | `discoverable_name_iguana_green_juvenile` | 3 |
| `0x857c0438` | `discoverable_name_alligator_twoheaded` | 3 |
| `0x8c58fbc2` | `discoverable_name_crocodile_american_adult` | 1 |
| `0x910bd0a3` | `discoverable_name_alligator_american_juvenile` | 3 |
| `0x9fa41c79` | `discoverable_name_crab_secrearo` | 3 |
| `0xc73975fe` | `discoverable_name_alligator_american_adolescent` | 3 |
| `0xc8b62bda` | `discoverable_name_group_cat` | 3 |
| `0xd44d8182` | `discoverable_name_cat_feral` | 3 |
| `0xe9712689` | `discoverable_name_turkey_floridawild_female` | 3 |
| `0xeaa5dec2` | `discoverable_name_crocodile_american_juvenile` | 3 |

## R425 | Animal tests, 19 December

The [15-slot observations](sections/animals/animal-matrix.tsv) supersede the earlier single group test for display evidence. Inputs and flags were reread from all 15 cash-marked files. Room 1 messages 393 and 394 supplied the player's observations. Match by Jason's cash and save time. The 07:45 report had no cash reading and is matched by time alone. The empty control was 07:37.

Each of 20 IDs appears once in a row, column and diagonal. Intersect the reported species across those three tests. Thirteen IDs each have exactly one consistent species, covering seven distinct Progress entries. The [mapping](sections/animals/animal-variants.json) goes from a variant record to its Progress key. The golf-course alligator tracked the albino entry at 07:35, 07:43 and 07:48. This is grouped evidence at the tested flags. The game did not write the parent key into the test inputs.

Count the union of direct and supported variant sightings once per Progress entry. Keep the actual stored counters and direct flags separate. A variant sighting alone does not establish a parent Examined flag or a new saved counter. The edited test sessions deliberately retained their original counters.

The mapping matches 14 screens exactly. At 07:45 the player also reported Leonida Wild Turkey. Female turkey `e9712689` occurred at 07:36 alongside the male, 07:42 without a reported turkey and 07:45 with one. Leave it unresolved. The male `55734002` matched all three appearances. The remaining six inputs had no consistent positive match. An isolated female-only test or a recheck at 07:42 would distinguish the possibilities.

## Per-species statistics

The [field inventory](sections/animals/animals-fields.tsv) lists saved paths by species. The editor matches the Total owner (story000), stat base and species qualifier. Only unique matches of the expected type are editable. Absent Photos and Attacks counters show 0 without adding a record. The editor keeps common controls visible and puts the rest under More stats on that species.

On the project SARC0001, 240 menu species have five fields each. They are kills (int32), huntinganimalssold (u32), huntingcashcollected (int64 dollars), photographed (u32) and attackedby (int32). Thirty-nine species also have four interaction counters, including Alpine Goat, Horse, Yorkshire Pig, Gulf Coast Sheep and Holstein Cattle alongside Cats & Dogs. Thirty-five fish have catch count, largest catch and lost count. The species groups overlap. Together they account for 1,461 stat paths, separate from discovery flags. Cash is passed as an exact decimal string. Changing cash alone leaves number sold intact.

## Maintenance

From the repository root, regenerate with `python save-library/tools/regen_catalogs.py --animals-only`. Run `python -m unittest discover -s demo -p 'test_animal*.py' -v` to check the writer, both page lists, reference catalog, shared hash file and edit behavior. The browser check is `python demo/check_animal_discovery.py`.

## Animal history and extra records

Open Animal history from any Animals category. The panel under Other groups photography, hunting, fishing and non-menu records. The reference save exposes 38 additional editable values including signed 64-bit hunting earnings, fish lost, unique catches and largest catch in kg. These records do not extend the 255 discovery slots. The five additional rows are Frankenfish, Two-Headed Gator, a separate Karkinos record, Tabby and House Cat. The sample has two distinct Karkinos identifiers. Keep their counters separate.

The three saved species references identify most sold, most profitable and largest catch. Their relationship to individual species counters is unverified, so they are read-only here. Zero indicates no recorded species. The unmatched int32 base 933144c4 remains unidentified. See [field addresses](sections/animals/animals-fields.tsv).

## Other sightings with a counter one below the recorded total

Two saves had 241 direct sightings, 232 standard animals, no variant-only sightings, 14 missing Other animals and a stored overall animal counter of 240. The Animal and overall completion percentages agreed with the underlying checklist. The cause of the one-entry difference is unknown.

Preview 08 accepts that specific pattern and subsequent additions with the same offset. Selecting Examined on an absent animal adds it with flag 3. Seen alone uses flag 1. Adding all 14 produces 255 direct records and a saved counter of 254. The standard count stays 232. The editor reports the difference under Other and during review. Mismatches outside this case still require investigation. Checked by export, readback and Undo on copies. Console persistence remains unverified.

## Uniform animal counters in Preview 09

All 23 Other cards show Examined, Photos and Attacks on player in the same order. More stats opens below those rows in Gallery. On the reference save the 1,461 existing counters are joined by 30 empty controls for 15 Other entries. The editor displays 0 for each absent field without counting it as a saved record. Leaving it alone or reverting a draft to zero creates nothing.

A positive value explicitly requests creation. For a unique verified menu identity, use the Total owner (story000) and the animal ID as qualifier. Append photographed as u32 or attackedby as nonnegative int32 to the existing typed group. Reuse an existing qualifier index or append the new qualifier once. Reopen and verify the resulting values and all unaffected data before committing. Once saved, zeroing that counter stores zero in the existing row. Discovery and examination are independent of these numeric edits.

This is an experimental extension of the structure observed on 240 animals. No game-written example establishes that the game retains new rows for the other 15. Check by importing a disposable export, saving again in game and comparing the resulting records.
