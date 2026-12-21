# Animals and hunting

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
