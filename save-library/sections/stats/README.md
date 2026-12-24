# Stats and completion

## Visits and group membership

The stats catalogue defines 335 groups. Of these, 309 list 3,837 entries in order, 20 use a separate selection rule without direct entries and six have neither. In the member list, 3,415 names reproduce the stored ID. Keep 396 display labels, seven zero entries and 19 unresolved values separate from verified names.

The shopstovisit group has 651 distinct qualifiers for numvisits under story000. The original Shops & venues index handles 616. Another 35 have a Robberies editor entry, including 16 drive-throughs, 13 pawn shops and six fast food locations. Eighteen additional venue records remain outside the group. A visit never implies a robbery or a map completion.

Genesis has one food truck visit. The first new qualifiers in the controlled sequence appear after the rifle purchase at C01-009, car work at C01-011 and Pipework at C01-013. The respective records are ammunation_ky_34_sg11004, modshop_ky_24_sg23838 and bar_ky_51_sg12404. The last capture has four total visits. These are checkpoint observations. To distinguish an entrance from a transaction, save just outside, just inside and after one purchase.

[All topics](../README.md) · [AI file list](index.json)

Use the stat and qualifier together. Menu totals describe the interface. Read actual values from the save.

## Guides and data

- [All Stats fields](all-stats-fields.tsv)
- [favorite_catalog.py](../../../app/favorite_catalog.py)
- [favorite_records.py](../../../app/favorite_records.py)
- [additional_stats.py](../../../app/additional_stats.py)

- [field-index.tsv](../../sections/stats/field-index.tsv)
- [field-guide.md](../../sections/stats/field-guide.md)
- [07-completion-lines.md](../../07-completion-lines.md)
- [20-records-and-stats.md](../../20-records-and-stats.md)
- [combat-fields.tsv](../../sections/stats/combat-fields.tsv)
- [shops-venues-fields.tsv](../../sections/stats/shops-venues-fields.tsv)
- [stats-fields.tsv](../../sections/stats/stats-fields.tsv)
- [travel-fields.tsv](../../sections/stats/travel-fields.tsv)
- [unmatched-fields.tsv](../../sections/stats/unmatched-fields.tsv)
- [wanted-fields.tsv](../../sections/stats/wanted-fields.tsv)
- [category-results.csv](../../sections/stats/category-results.csv)

## Catalogs

- [shop_categories.json](../../sections/stats/shop_categories.json)
- [menu-totals.json](../../sections/stats/menu-totals.json)
- [checklist-catalog.json](../../generated/checklist-catalog.json)
- [compendium-catalog.json](../../generated/compendium-catalog.json)
- [completion-world-totals.json](../../generated/completion-world-totals.json)
- [completiondata-catalog.json](../../generated/completiondata-catalog.json)
- [game-stat-labels.json](../../generated/named/game-stat-labels.json)
- [qualifier-labels.json](../../generated/named/qualifier-labels.json)
- [stat-field-names.json](../../generated/named/stat-field-names.json)
- [records-stats-catalog.json](../../generated/records-stats-catalog.json)

## Reference logic

- [menu_counts.py](../../../app/menu_counts.py)
- [progress_fields.py](../../../app/progress_fields.py)
- [category_views.py](../../../app/category_views.py)
- [shop_records.py](../../../app/shop_records.py)
- [travel_history.py](../../../app/travel_history.py)
- [combat_history.py](../../../app/combat_history.py)
- [wanted_history.py](../../../app/wanted_history.py)
- [consumption_records.py](../../../app/consumption_records.py)
- [time_catalog.py](../../../app/time_catalog.py)
- [time_records.py](../../../app/time_records.py)
- [checklist.py](../../engine/checklist.py)
- [compendium.py](../../engine/compendium.py)
- [completiondata.py](../../engine/completiondata.py)
- [statnames.py](../../engine/statnames.py)

## Constants

- [compendium__FOR_100.json](../../generated/named/full/compendium__FOR_100.json)
- [compendium__UNNAMED.json](../../generated/named/full/compendium__UNNAMED.json)
- [completiondata__BASE_JUMPS.json](../../generated/named/full/completiondata__BASE_JUMPS.json)
- [completiondata__BRIDGES_AND_KNIFE_FLIGHTS.json](../../generated/named/full/completiondata__BRIDGES_AND_KNIFE_FLIGHTS.json)
- [completiondata__KNIFE_FLIGHTS.json](../../generated/named/full/completiondata__KNIFE_FLIGHTS.json)
- [completiondata__STUNT_JUMPS.json](../../generated/named/full/completiondata__STUNT_JUMPS.json)
- [statnames__BASE_NAMES.json](../../generated/named/full/statnames__BASE_NAMES.json)
- [statnames__INFERRED_BASE.json](../../generated/named/full/statnames__INFERRED_BASE.json)
- [statnames__OWNER_LABELS.json](../../generated/named/full/statnames__OWNER_LABELS.json)
- [statnames__OWNER_NAMES.json](../../generated/named/full/statnames__OWNER_NAMES.json)
- [statnames__QUALIFIER_NAMES.json](../../generated/named/full/statnames__QUALIFIER_NAMES.json)

## Deaths by cause

Choose **Stats → All Stats → Edit deaths by cause**, or **Combat → Deaths**. Search for **Deaths by combat** to go straight to that row. Total deaths, causes and character values are independent. Changing a cause leaves every other count as saved. Mission deaths and suicides share their edits with All Stats.

Combat now shows 699 table controls plus 30 additional history controls. Deaths contains 32 controls in 12 original rows plus four aliases in two rows from All Stats. Counts overlap and cannot be summed. The four-save combat cause totals were 2, 78, 1 and 0, each with zero recorded for Jason and Lucia. Preserve those values. Weapon-specific causes remain with weapon history and sports gear. No story owner has been established for the extra unsigned overall death row.

## Identify 31 additional Stats fields

Find 31 newly named fields in Stats and Driving History. Review lethal and nonlethal gradings in Combat, water timers in Travel, and golf and pool records in All Stats. Restore a single edited value without clearing the rest of the draft.

The 96 additional controls retain their original identities and storage types. Combat has 30, Money history 22, All Stats 13, Wanted 9, Travel 7, Driving history 7, Fishing 6 and Favorites 2. Six developer controls retain numbers. Check 06 against a clean trash interaction and a separate doubloon pickup. Compare 07 and 08 around isolated cardio and strength sessions. For 15 and 16 compare studied fish and vehicle scans separately. No gameplay meaning has been verified for 28.

Keep water timers independent. Full plus partial equals the total on an early sample, but differences of −5,477 to +1,499 occurred elsewhere. A timed swim is needed for units. The game-time seconds counter rose 23,632 when the world clock advanced 23,637 seconds and the playtime counter advanced 1,397,856 ms. Keep these records separate.
