# Jason and Lucia

## Extra Lucia styles

All 232 catalogue hairstyle IDs use slot 68146fbf. The existing barber offers cover 96 FR1 and 130 MR1 styles. Six remaining FR1 names hash exactly and specify a single item in the same slot. They can be written as matching Lucia wardrobe and appearance records. Keep them separate from the barber purchase list.

| ID | Display | Evidence |
| --- | --- | --- |
| 140a2f46 | Straight Lob & Wide Headband | Same active and wardrobe ID in one potentially modified file |
| 0ed3b80b | High Twin Buns | Catalogue |
| 1a13788b | Straight Side Ponytail | Catalogue |
| 7605d5ae | Straight Top Knot | Descriptive label from the model name |
| 8f9032d6 | Long Wavy Ponytail & Framing | Catalogue |
| f95f2035 | Curly Bun & Framing | Catalogue |

Verify appearance after loading, changing outfits and saving again. These examples do not establish shop availability. Shaped Stubble aa57d686 appears alongside two different worn kits in the extra saves, 1f9f4954 and 8580b9d6. Capture Jason before and immediately after buying only that beard to establish the worn kit.

## Tattoo shop rewards and history

Thirty-five OpenSix awards point to 66 unique tattoo offers. Each offer has one unlock rule source in the award table. Compare the three availability bits (mask 14) separately from the low bit. Zero on all targets coincided with no history. With the three bits on, ten awards appeared only for Lucia, eight only for Jason and seventeen for both in 19 distinct snapshots. These are observations across related checkpoints and modified saves. They cannot establish who earned the award in another playthrough.

The tattoo offer catalogue assigns 34 targets to Jason and 32 to Lucia. Nine Jason offers belong to awards recorded only for Lucia, and eight Lucia offers to awards recorded only for Jason. Use the catalogue for the wearer. Separate shop availability, recorded award history and wearing the tattoo. Check an untouched race reward by winning as the opposite character, comparing both histories and checking both shops. Keep Griffin award histories under their existing range requirements.

## Body armour colours

Four direct awards each pair a Lucia and a Jason vest. Award order differs between colours. Match the character stem and the wardrobe slot, never the numerical position within the award.

| Colour | Award | Lucia | Jason | Base price |
| --- | --- | --- | --- | ---: |
| Black | d00a03dd | aa9decef | 63eebfa8 | $250 |
| Earthy Green | fd4b5e5f | 39fc8baa | e11d3a03 | $250 |
| Brown | b098c4fb | 4f08b5c2 | cf6b169f | $250 |
| Brown Camo | de4aa05e | 5c535057 | 3cb0712c | $275 |

The missing Earthy Green item for Lucia matches the other military colours in the catalogue, torso slot and character-specific award. Her item ID also matches the named kit. Adding a first vest and wearing it on the early save yields one active kit, an equipped wardrobe row and 150 torso points. Storing a first vest gives the same capacity without adding a worn kit. The two motocross guards share a slot but are outside these four award pairs.

The reference save carries two Lucia torso rows and one Jason torso row plus three locker rows. Preserve row identity, stored spares and existing damage. To test game behaviour, change a single colour, save and reload, then check the locker, current outfit, armour points and an unchanged saved outfit.

## Lucia's story hair

Read appearance section `9653b39d` across Lucia's look records. Style slot `68146fbf` and colour slot `c428c925` are separate. The 35 story options do not match the ordinary labelled shop item IDs in the current export. Do not equate ownership with a fitted appearance. Only four choices carry the engine's prior test marker. To check a new style, change one look on a copy, reload a manual save, inspect both gameplay and a cutscene, then save again.

Display the number of affected records, every distinct style and colour and any skipped records. Preserve each record's own colour unless the user chooses Story dark (`b9691420`). A single style can replace multiple distinct styles. The early save has one record. The reference save has four with two different styles and two colours. Neither exposed piercing repair candidates. A piercing repair is a separate choice requiring a detected entry. Compare the same affected manual save before and after repair to establish which accessories it removes.

## Training levels and appearance

The character configuration has 17 visual states for Lucia and 16 for Jason. Every visual state matches the saved body formula `4 × stored strength + stored weight`. Displayed levels start at one. Character appearance slots 29 and 14 use the muscle and weight values respectively.

| Attribute | Lucia requirements by level | Jason requirements by level |
|---|---|---|
| Strength | 30, 60, 90, 90, 120 | 30, 60, 90, 90 |
| Cardio | 30, 60, 90, 100 | 30, 60, 90, 100 |
| Focus | 100, 200, 500, 0 | 100, 200, 500, 0 |
| Weight | 76, 76, 76, 76 | 76, 76, 76, 76 |

Read `nextLevelRequirement` from the configuration entry for the stored level. A nonzero value at the last level does not mean another level exists. Keep points, session meters and lifetime counts separate. The configuration provides maintenance values without a verified time unit. Do not infer a countdown.

Jason's visual states 13, 14 and 15 combine maximum strength with higher weights. The existing editor chooses state 12 at maximum strength because regular training has only been verified with the lowest weight at that strength. Lucia has only state 16 at maximum strength. Check in-game persistence before revising this rule.


[Story outcome checks](../story/mission-evidence.md) distinguish character state from replay entries.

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

## Choose individual character attributes

Choose individual attributes in Auto Set skills for Lucia, Jason or both. Review the projected changes before applying. Higher values and pending edits are preserved. The names are inferred, and raising a value may have unwanted effects.

The named 37-member attribute set lines up with the capacity and body anchors. Runtime symbols confirm the names exist but do not prove their array positions. The available examples have identical values across the seven entries per character, so they cannot distinguish permutations. Keep the existing paths. Attribute 24 is labelled HealthRegeneration by the named export, conflicting with the earlier special charge interpretation. The Max everything action still includes this field.

| Control | Array position | Candidate symbol |
|---|---:|---|
| Skill 1 | 9 | SA_Hunger |
| Skill 2 | 10 | SA_Fatigued |
| Skill 3 | 13 | SA_BodyHeat |
| Skill 4 | 15 | SA_Overfed |
| Skill 5 | 19 | MTR_Strength |
| Skill 6 | 20 | MTR_Grit |
| Skill 7 | 35 | PA_ShootingSkill |

Compare before and after a single measurable change per attribute, with the same active character. For position 24 compare separate pairs for health recovery and for ability use. Record the HUD and elapsed time. Training Strength remains independent.

## Wardrobe verification

Preserve all 11 candidate slots on read-back for each character, including hidden slots. An external implementation excludes group 20 (a1205245) from the ten visible positions. Confirm visibility in game before generalizing. Preserve the active look pointer and verify unchanged groups after additions. Eye colour research links a worn kit with its drawing cache. Check both before treating a change as persistent.

## Wardrobe preservation

Ordinary outfit writes check the saved appearance records of both characters, including the hidden position. Only the intended slot and legitimate worn-layer changes may differ. Preserve named looks with zero pieces. A full look restore can intentionally replace the selected character's appearance. Clothing inventory and appearance have separate section IDs. See the [outfit layout](../../22-outfits-tattoos-styles.md).
