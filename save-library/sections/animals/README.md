# Animals and hunting

## Hunting sale history

Use the hunting-prices table to join a progress species to its sale items. The discovery collection links 69 species to 176 aliases. The 156 priced commodities cover 65 species. Do not assign arbitrary prices to the remaining four. On the 999% reference all 54 species with recorded sales admit a combination of the listed prices at the saved quantity. Multiple combinations may fit the same proceeds.

For each selected species add the integer quantity to huntinganimalssold and quantity times unit price to huntingcashcollected. Apply the same deltas to the animal and cs_bret_vogel totals, preserving any pre-existing differences. Increment unique species only on a first sale and legendary only for a qualifying first sale. Keep a tied record holder unchanged. The reference has 54 unique and five legendary species, with ten whitetail deer and $34,500 from polar bear sales leading the two rankings. No money or inventory is transferred.

Deck progress is separate. The game reports 15 decks. Searching English strings for Target Deck found 12 titles, insufficient to identify their order or completion flags. Compare saves immediately before and after a hand-in and after the next assignment, without selling anything unrelated. Compare both a49f352b counters and isolate changes outside sales and rewards before adding individual deck controls.

## Animal loot paths

The dataset's animal-loot table follows 417 type 12 links across 603 tables. Of 206 tables that point to another, 186 are roots and 20 are nested. The terminal entries include 505 type 5 and 535 type 11 paths. All 624 distinct commodity IDs have display text. A path identifies a possible item, without establishing a guaranteed drop, its quality or an inventory position.

The hash library names 183 roots. These three further lookup candidates reproduce the exact source ID from the commodity name with prefix and quality removed. Retain the game's spelling. They remain derived names until independently confirmed.

| Source ID | Derived lookup | Display text without quality |
|---|---|---|
| 330c53fd | crm_dog_carolina_f_00 | Gloriana Dog |
| 6011e8de | crm_cattle_holsetin_f_00 | Holstein Heifer |
| a4d5c19e | crm_dog_retrieverlabrador_f_00 | Labrador Retriever |

No source ID equals any of the 255 menu records. None of the 624 IDs appeared in the two owner inventories examined in the early, Chapter 4 or 999% saves. Save before taking one known animal, after carrying it and after stowing it in a vehicle. Compare item, owner, quality, slot and parent identity separately from examination and hunting statistics.

## When XML and in-game observations disagree

Keep the 13 mappings in `animal-variants.json` as the original three-screen evidence. The player discovery table contains 16 more associations. Female Leonida Wild Turkey (`e9712689`) links to the turkey entry (`2e92cfed`) in metadata, yet the 07:42 screen did not show that turkey. Recheck a save containing only the female, with the direct and male entries absent, before treating it as independent proof that the menu counter changed.

## Study references and alternate records

The player discovery metadata supplies 29 explicit aliases to 17 animal entries. These confirm the original 13 associations and add 16. The golf-course alligator maps to the rare albino entry. The two-headed alligator maps to the American crocodile. These are explicit progress links, even where the source name differs. Count the union of direct and alternate sightings once per menu entry. The Examined flag belongs to the individual stored record. An edit must not add another encounter, overwrite a sibling or change the totals for a sighting already credited.

The dataset's Animal progress and study table covers 92 matches including 78 study entries for 65 progress animals. Fourteen study entries specify a weapon without a habitat or value. Preserve those blanks and never treat the value tier as a cash price.

The ordered discoverable collection agrees with 254 of 255 menu positions. Other entry seven uses `csc_eco_finale` where the editor uses `discoverable_name_dodo`. Both appear in the reference memory. Neither is an explicit alias of the other. Compare before the encounter, after examining the Dodo and after completing Dodo, Rise! to isolate each effect.

[All topics](../README.md) · [AI file list](index.json)

Use the Progress page grouping. Check discovery and activity statistics separately.

## Guides and data

- [Experimental animal counter creation](../../../app/animal_stat_creation.py)

- [12-animals.md](../../12-animals.md)
- [animal-matrix.tsv](../../sections/animals/animal-matrix.tsv)
- [animals-fields.tsv](../../sections/animals/animals-fields.tsv)

## Catalogs

- [animal-pages.json](../../sections/animals/animal-pages.json)
- [animal-variants.json](../../sections/animals/animal-variants.json)
- [ref-animals.json](../../generated/ref-animals.json)
- [animals-aquatic-subset.json](../../generated/animals-aquatic-subset.json)

## Reference logic

- [animal_discovery.py](../../../app/animal_discovery.py)

## Discover and examine animals in bulk

Open **Animals → Bulk animal progress**. Choose **Discover as seen**, **Discover and examine**, or **Examine seen animals**. Target the current filters, all eight groups or a hand-picked list. Review skipped entries and add your choices to the global changes.

A photo badge shows the saved sighting. The checkbox previews your edit. For supported missing Photos and Attacks on player counters, zero leaves the file untouched. A positive entry creates the counter.

Verified 255 images and 1,491 metric controls, comprising 1,461 existing counters and 30 supported creation controls across 15 entries in Other. The browser test on SARC0003 wrote 255 examined records with value 3, exported the result and restored the original bytes with Undo. An existing sighting can be examined without increasing discovery totals. Variant-only evidence does not grant an unverified parent. Console persistence of newly created counters remains experimental.

## Filter animal history and edit three shared totals

Open **Animals → Animal history** to filter photography, hunting, fishing and extra records. Edit total photos, fish caught or unique species sold alongside their related counters. The same value shares a draft with its other editor views. Peaches and Cheddar Biscuit appear under **Named sightings** when the save records them.

The SARC0001 development fixture shows 41 editable history fields and two named sightings. SARC0003 has neither named sighting. Only a verified Seen value of 1 in the animal list qualifies. Neither changes the 255 catalogue entries or any Examined flag. The three shared totals retain their original types (unsigned 32-bit photos and unique species sold, signed 32-bit fish caught). Duplicate edits through aliases are rejected. Verified export, Compare and Undo on copies. The female wild turkey variant remains unresolved.

Contacts resolves Species sold to Bret Vogel. Animals shows the same saved value in Hunting totals. The two controls share one draft and produce identical saved bytes.
