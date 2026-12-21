# Gangs, hideouts and loot

[All topics](../README.md) · [AI file list](index.json)

Identify loot by hideout and label. Taken, task progress, Resolved, map disclosure and inventory are separate. Never join tasks by array order.

## Guides and data

- [records.md](../../sections/gangs/records.md)
- [GANG-LOOT.md](../../sections/gangs/GANG-LOOT.md)
- [GANG-HIDEOUTS.md](../../sections/gangs/GANG-HIDEOUTS.md)
- [GANG-BITFLIPS.md](../../sections/gangs/GANG-BITFLIPS.md)
- [gang-loot-pairings.tsv](../../generated/gang-loot-pairings.tsv)
- [gangs-fields.tsv](../../sections/gangs/gangs-fields.tsv)

## Catalogs

- [gang-loot-tasks.json](../../generated/gang-loot-tasks.json)
- [progress-counts.json](../../sections/gangs/progress-counts.json)
- [gangs-catalog.json](../../generated/gangs-catalog.json)
- [gangs-engine.json](../../generated/gangs-engine.json)
- [hideoutwatches-catalog.json](../../generated/hideoutwatches-catalog.json)
- [leonida-loot.json](../../generated/leonida-loot.json)

## Reference logic

- [gang_fields.py](../../../app/gang_fields.py)
- [gang_task_names.py](../../../app/gang_task_names.py)
- [gang_rewards.py](../../../app/gang_rewards.py)
- [gangs.py](../../engine/gangs.py)
- [gangloot.py](../../engine/gangloot.py)
- [hideoutwatches.py](../../engine/hideoutwatches.py)

## Constants

- [gangs__CRACKED.json](../../generated/named/full/gangs__CRACKED.json)
- [gangs__GANG_STAT.json](../../generated/named/full/gangs__GANG_STAT.json)
- [gangs__ITEM_LABELS.json](../../generated/named/full/gangs__ITEM_LABELS.json)
- [gangs__LOCATIONS.json](../../generated/named/full/gangs__LOCATIONS.json)
- [gangs__MAP_NAMES.json](../../generated/named/full/gangs__MAP_NAMES.json)
- [gangs__NOT_COUNTED.json](../../generated/named/full/gangs__NOT_COUNTED.json)
- [gangs__PER_GANG.json](../../generated/named/full/gangs__PER_GANG.json)
- [gangs__SLOTS.json](../../generated/named/full/gangs__SLOTS.json)
- [gangs__WATCH_LABELS.json](../../generated/named/full/gangs__WATCH_LABELS.json)
- [hideoutwatches__BRANDS.json](../../generated/named/full/hideoutwatches__BRANDS.json)
- [hideoutwatches__COLLECTIBLE_GARMENT.json](../../generated/named/full/hideoutwatches__COLLECTIBLE_GARMENT.json)
- [hideoutwatches__LOCATION_GARMENT.json](../../generated/named/full/hideoutwatches__LOCATION_GARMENT.json)
- [hideoutwatches__STORY_WATCHES.json](../../generated/named/full/hideoutwatches__STORY_WATCHES.json)
- [items__WHO_CODE.json](../../generated/named/full/items__WHO_CODE.json)

## Review hideout edits by location

Jump to hideouts using a photo or map thumbnail. Edit hideouts in bulk lets you select the current filter, one gang, all gangs or individual locations. Setting a discovery flag changes Stats only. Taking identified loot updates linked tasks and counters. Clearing an eligible location also changes completion progress. Review the skips and any linked rewards before applying.

The early fixture proposed loot changes at three locations, clearance at five and discovery at 33 when previewed separately. The verified v1.0.2 fixture required no changes. Its 39 standard hideouts have 94 taken slots. The Ultimate Edition Illegal Goods Store contributes one additional cleared record and three taken slots outside the standard list. A pickup flag alone does not establish ownership, respawn or removal of the world object.

## Find loot across all gangs

Choose **Gangs → Find loot** to search all nine groups and the bonus hideout by item, location or gang. Filter by kind or saved status. **Not taken** includes only recorded untaken items. Choose **All** for locations without records. Select an item to open its checkbox or the corresponding hideout. Pending edits are shown separately.

The early fixture showed five taken and five untaken items plus 34 locations without loot records. The verified 999% v1.0.2 copy showed 97 taken slots, including the three bonus slots. Browser checks covered search, focus, pending flags, discovery isolation, linked edits, export and Undo. Recovery recorded requires a positive verified hit count, both recovery timestamps, no active hit and no clearance. Observed on Gas Station Meth Front. Neither timer activity nor world respawn is inferred.
