# Jason and Lucia

[All topics](../README.md) · [AI file list](index.json)

Read each character separately. Capacity, current health and armour are different values. Check mirrored growth fields. Displayed training levels start at one. Top strength sets weight level 1. Professional uses score +4 and zero breaking points.

## Guides and data

- [character-fields.tsv](../../sections/characters/character-fields.tsv)
- [21-gym-player-news.md](../../21-gym-player-news.md)

## Catalogs

- [player-catalog.json](../../generated/player-catalog.json)
- [growth-catalog.json](../../generated/growth-catalog.json)
- [gyms-catalog.json](../../generated/gyms-catalog.json)
- [gyms.json](../../generated/gyms.json)
- [levels-catalog.json](../../generated/levels-catalog.json)
- [mmchar-catalog.json](../../generated/mmchar-catalog.json)

## Reference logic

- [character_fields.py](../../../app/character_fields.py)
- [player.py](../../engine/player.py)
- [growth.py](../../engine/growth.py)
- [levels.py](../../engine/levels.py)
- [mmchar.py](../../engine/mmchar.py)
- [gyms.py](../../engine/gyms.py)

## Constants

- [growth__CAPACITY.json](../../generated/named/full/growth__CAPACITY.json)
- [growth__LABEL.json](../../generated/named/full/growth__LABEL.json)
- [levels__NAME.json](../../generated/named/full/levels__NAME.json)
- [gyms__COUNTER.json](../../generated/named/full/gyms__COUNTER.json)
- [gyms__FREE_GYMS.json](../../generated/named/full/gyms__FREE_GYMS.json)
- [gyms__GYMS.json](../../generated/named/full/gyms__GYMS.json)
- [levels__ATTRS.json](../../generated/named/full/levels__ATTRS.json)
- [levels__KEEP_COUNTS.json](../../generated/named/full/levels__KEEP_COUNTS.json)
- [levels__LABEL.json](../../generated/named/full/levels__LABEL.json)
- [levels__LEVEL.json](../../generated/named/full/levels__LEVEL.json)
- [levels__LEVEL_MAX.json](../../generated/named/full/levels__LEVEL_MAX.json)
- [levels__METER.json](../../generated/named/full/levels__METER.json)
- [levels__MUSCLE_LOOK.json](../../generated/named/full/levels__MUSCLE_LOOK.json)
- [levels__OWNER.json](../../generated/named/full/levels__OWNER.json)
- [levels__POINTS.json](../../generated/named/full/levels__POINTS.json)
- [levels__RECORD.json](../../generated/named/full/levels__RECORD.json)
- [levels__WEIGHT_LOOK.json](../../generated/named/full/levels__WEIGHT_LOOK.json)
- [mmchar__MODELS.json](../../generated/named/full/mmchar__MODELS.json)
- [mmchar__REPLACES.json](../../generated/named/full/mmchar__REPLACES.json)
- [mmchar__WHO.json](../../generated/named/full/mmchar__WHO.json)
- [mmchar__WORKING.json](../../generated/named/full/mmchar__WORKING.json)
- [player__BODY_SLOTS.json](../../generated/named/full/player__BODY_SLOTS.json)
- [player__CHAR_KEYS.json](../../generated/named/full/player__CHAR_KEYS.json)
- [player__CHARACTERS.json](../../generated/named/full/player__CHARACTERS.json)
- [guns__INVENTORY_ID.json](../../generated/named/full/guns__INVENTORY_ID.json)
- [player__KEYS.json](../../generated/named/full/player__KEYS.json)
- [player__SKILL_CHOICES.json](../../generated/named/full/player__SKILL_CHOICES.json)
- [player__SKILL_SLOTS.json](../../generated/named/full/player__SKILL_SLOTS.json)

## Character editing and evidence

In **Vitals**, check who is active before changing current health. A stored vest can hold 150 armour while the character wears something else. Edit either stored amount independently. Wearing the vest is a separate outfit change.

In **Skills**, choose **Auto Set skills**, select one or both characters and pick a target from 1 to 99. Review each increase before adding it to your changes. Higher scores and pending edits stay intact.

Only offer amount edits for an unambiguous supported vest record. An absent vest has no stored reading. Never use action defaults as values. Across five saves the character view returned 54 to 59 paths, with zero, one or two editable vests. The single-vest test wrote 104.123456 for Lucia and preserved Jason. The seven skill names remain unverified.
