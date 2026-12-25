# Garage, parts and paint

## Base-spec option and dependency checks

The consolidated spec table contains 478,315 relationships. There are 51,787 additional verified slot relationships from directly linked modsets on 266 base models, covering 368 distinct mods. These require the same mod in every applicable variant, one unconditional enabled path, an exact slot with existing editor support and a catalogue-confirmed engine item. Preserve separate spec-level conditions. The 48,899 stitching relationships describe 237 colours reused on multiple models.

The direct spec list contains 104 model links for 103 distinct mods. Three IDs occur in both lists on different models. Across both sources there are 468 distinct mods on 267 models. This is catalogue coverage. Installed configuration and editor support still determine which choices appear for an individual car.

## Direct vehicle construction and compatibility evidence

The 1,941 0DRP payloads contain 367 unique specs and 3,879 explicit presets after matching both copies of every definition. All 184 prior standout constructions reproduce the same ordered parts after status and tracker exclusions. The engine stock child builder matches the wear and trunk tuples of all 184, including the 56 empty tuples.

Of 3,879 presets, 256 already have standout identities, 104 have different item identities and five need special handling. Of the 3,514 additional constructions, 1,598 have an identical prior child layout on the same model. The remaining 1,916 use stock child layouts. These include 66 requiring aircraft_tracker or military_tracker removal under the existing tracker policy. Passing structural checks does not prove a vehicle survives a console reload.

Model-set links now have 802 exact preset matches, 11 missing and three conflicts. Coquette2 links 19d4d1ae and abf1aaf5 target Coquette4 specs. V-STR link ae6205f0 targets Phoenix. All 25 recipe model references resolve. Two observed Comet presets use the same source spec but their saved child inventories differ. Never transplant those child lists to pristine source builds.

The mod index reconciles 61,439 IDs. 13,826 mod-item pairs have independent matching catalogue evidence. 104 additional direct spec options in existing slots across 71 models have a matching item. They include 98 liveries, three rim sizes, two towing options and one aerial. 36 have source conditions. Preserve these conditions and do not assume game availability. For the other sources, the 59 PMAP resources index descriptor layouts and the ZASD records include 279 exact vehicle model IDs. Neither directly grants additional player inventory.

## Vehicle handling and model-set evidence

The four model-set families contain 3,505 sets and 7,039 model rows. Among 816 unambiguous preset-to-model links, 198 match prior standout labels and 618 establish only the associated model. A further 25 unique recipe links identify one model each.

There are 1,097 handling definitions with 1,096 unique names. Resolve each parameter independently through its parent and retain the source ID. The 340 reference rows include 281 exact performance matches. Independent checks agreed on all 325 mass, 263 brake and 263 steering values compared. A missing value is distinct from zero.

Across 43 snapshots, 70 saved observations match model-set references. The extra matches include two Comet S2 race presets (6996f73d and 4b45d516, model 440851d8). Keep full saved parts separate from a reference to a preset. Never promote a model-set reference to a standout reward.

## Vehicle style and part associations

The 324 model groups in compressedRecipeTints.meta have 3,739 combinations and 1,762 distinct secondary names. Matching both the lowercase model ID and secondary name ID to the model and brand columns in the livery rules gives 2,009 rows across 90 models and 307 names. This is a new relationship between previously known names, not a discovery of new hashes.

All 783 matched model and part pairs exist in the decal reference index. Of these, 130 pairs on 42 models occur in existing replacement lists. Keep exact model and slot restrictions. A name match cannot establish that the saved vehicle has an entire style or that a palette value is a saved paint colour. Preserve required and blocked conditions.

## Conditional shop prices

Join catalog_price_sp /83866adb item links to /855decc8 modifiers, /93a312c3 conditions and /11f28028 costs by item, tier and currency. Keep both modifiers when present. The dataset table conditional-prices contains 23,036 matches. Eight garage costs use 2591437d at 0.8 with condition 4bb51682 referencing 00fc0216. Use the listing ID and the editor's verified address. For example, 1d2920c4 is Bonita Court, with a base price of $42,500 and a conditional estimate of $34,000.

All 71 liveries linked to 475b9dfc also reference 2071fce8. The first references shop 67237dcb and condition 3e63fbe0 with item db44180c. Stacking, rounding and actual eligibility need a purchase comparison. Five food fees use 1825e077 with four garment references. Three charging fees use 9f974d26 with two unlock references. Zero multipliers alone do not prove a free purchase. Never change wallet balances from these rules.

## Link a vehicle record to Standouts

The Standout garage links table matches 233 verified discovery IDs to a model and saved preset. Confirm the full vehiclepreset_ name against the compendium key, remove the prefix to match the saved preset, then require an exact model match and a recipe that retains that same preset. The one blank Emerus reference uses the hash-verified vehiclepreset_emerus_cmp_cartheftring_preset1. Keep names and photos out of the matching logic.

Across 25 files, 102 rows match 26 distinct designs. The Gold Rush Tempesta in the Chapter 4 Company Cars checkpoint has a linked vehicle record with the parked flag off and no corresponding discovery entry. This is a legitimate difference. An explicit discovery action may add only the compendium entry. Leave vehicle configuration, parking, driving history, acquisition flags, kit progress and world pickups alone.

## Apartment parking

The 25-file comparison includes one example of property_apartment_key (16aaabe0), distinct from property_apartment_bayside. Under property_storage (bad2e902), the property uses slot e99f1e83. Its ambient container 29a5f3a0 uses bbaa729f and contains garage_01 (b614395b) at 48c26615. All three are quantity-one, unequipped list 1 records. The extracted item template confirms the child IDs and slots.

The editor adds this single parking space only by explicit choice. Keep the purchase counter, real estate history and story state untouched. The location name in the UI is descriptive. To identify the address, park a recognisable vehicle there, save and reload, then check its exact parent and whether the space remains accessible.

## Pay ’n’ Spray vehicle sales

Award 9081d91e sets the first two availability flags on 9dea54fb. Fifteen snapshots had zero and four had 6. This is separate from ce0da2ba for the Pay ’n’ Spray Help topic and e698e437 for Vehicle management. The record carries no sale price, vehicle identity or wallet adjustment. Compare the Sell option on the same eligible vehicle before and after the service becomes available, without selling the vehicle.

## Property reward flags

These records describe catalogue or storage availability. Count ownership from the inventory. Activating a property record alone does not establish a parking space, an accessible interior or a change of chapter. All counts below cover the same 19 snapshots, including modified saves.

| Property | Record | Award | Observed states |
| --- | --- | --- | --- |
| Salton | 242f09fb and container f8639559 | 7b074d46 | Both zero in 16, both 15 in three |
| Scuttlebutt Drive | 5f5294a6 | 1c785ee2 | Zero in 16, 15 in three |
| McClane | 54b80379 | f6ddebf4 | Zero in 16, 15 in three |
| Shore Court | 82398b06 | 9d9482eb | Zero in 15, 15 in four |
| Thompson Court | 72254fb4 | b6a273e0 | Zero in 15, 15 in four |
| NE 15th Street | bb1c2bf6 | b8197af2 | Zero in 16, 14 in three |
| Big house stash | 398a64a7 | b46f2f67 and 466f53d9 | Zero in 15, one in three, 15 in one |

Salton is a descriptive name from the property and container lookups. Keep the two records paired. McClane’s award also references Blazin’ Phoenix 2ef0fa20, absent from the unlock lists in all 19 snapshots. Shore Court has separate conditional and removal rules. Keep the story flow and vehicles unchanged. To test the partial stash state, compare the storage prompt and contents on the same chapter with state one and state 15, then save after using it.

## Garage catalogue flags

The 13 shared property records are 03a8c82a, 1d285cdb, 1d2920c4, 25797657, 3bb3ec12, 4035403b, 6a1e2fa5, 7223969a, 846ae545, ba1ca319, d11302f8, 4b6dc92f and 3ce76600. Fifteen of 19 distinct snapshots had zero on all 13. Four had 15 on all 13, with 11, 11, 11 and 9 owned respectively. These include related checkpoints and modified saves.

Award d8a0b3e4 references eleven of these properties plus 6b73f22b, Port Gellhorn Station Garage, absent in all 19. Store n' Bolt and Mitchel Auto Center have separate targets. Changing listings alone cannot establish that the group award fired. Ocean Beach and Big Pine are non-vanilla. Check the real estate site before and after toggling one unowned property, then purchase it separately to compare parking and ledger changes.

## Garage shop services

Award 7e6fb4fa pairs the vehicle registration fee 4e3a9baf with service c5148b35. Award a2e37de1 enables standard tracker removal 9e77f306. Each rule sets visible, purchasable and unlocked. All three are in the shared unlock list 7f587594 on the comparison saves. The observed available byte is 15. Preserve 14 when its three availability bits are already present.

The paired-awards table compares 19 distinct saves, including related checkpoints and modified examples. Fifteen had all three values at zero and neither award. Four had all three at 15 with one matching entry in each character’s award history. Recording history is optional. These controls do not pay fees, register specific vehicles or remove trackers. One of the four lacked advanced service 74113c00 and its award a54e82b7. Keep that story path separate.

To confirm in-game, check the shop menu with an unregistered vehicle before and after the availability edit. Compare a separate save after purchasing the service. Test the menu with and without the optional history to identify its role.

## Part name table

The dataset’s vehicle-part-names table pairs eight internal strings at offset 816 with eight 40-byte records at offset 960 in 2e730c8ac8406f39.zdatb. Each record starts with a little-endian 32-bit ID and 16-bit display length. All eight lowercase names reproduce the stored ID. This supplies bumper_front (43e2e4c9) and unknownmod (17c256d9) and confirms the existing candidate spellings wing and suspension. Keep unknownmod as a generic label.

The garage options table has 181 chassis entries and 69 boot entries labelled Trunk. No other ID in this table identifies an existing fitment there. Compare a stored car before and after a single front bumper swap to find its specific attachment and parent. Do not write a part name as a vehicle recipe.

## Mod shop tutorials

Read section `7459c1a4`, list `0328bf05`, shop ID `94c33bd6` and seen count `36671760`. All 13 known workshop names match their IDs. Preserve retained rows in their original order. Seen rows use count one. When the last row is cleared, restore the single zero ID and zero count placeholder. Never combine this placeholder with real rows. Reject duplicate IDs or unsupported counts.

The early save had no seen rows. The modded Chapter 4 checkpoint had four and the reference had eight. Unlocking shops in the Chapter 1 comparison did not add tutorial rows. To test replay, remove a seen row on a copy, visit that same unlocked shop and save after the introduction. Compare against an untouched visit.

## Comparing stock vehicles

Use the model key from CVehicleBaseRatingsAndEstimatesMap. Lowercase the key before joining by model ID. There are 252 distinct records, 234 exact base discovery matches and 144 normal garage choices with ratings. An unmatched model or a rating does not establish a valid parking recipe.

Keep road and off-road overall, speed, handling, acceleration and brakes separate. Read overall straight from the supplied rating. Strength has its own scale. These are stock points. Current upgrades, presets and a saved vehicle's condition can change the driving experience. To measure changes from upgrades, compare the same car before and after a single upgrade, keeping tyres and the surface fixed.

## Finding a property

All 28 editor locations have a matching property definition in the extracted catalogue. Use the locality to find a property even when its displayed garage name differs. For example, Stockyard identifies NE 15th Street and Starlet identifies Mitchel Auto Center. Salton occurs on several properties, so use the individual property ID when staging a change.

A matching definition does not show that the location is active. Read the actual property and parking records. A garage edit at a former safehouse does not restore that chapter’s story state.

[All topics](../README.md) · [AI file list](index.json)

A vehicle discovery or hideout pickup alone cannot establish garage ownership. Inspect the saved garage entry.

## Catalogs

- [garage-catalog.json](../../generated/garage-catalog.json)
- [garage-modules-index.json](../../generated/garage-modules-index.json)
- [garagearmed-catalog.json](../../generated/garagearmed-catalog.json)
- [garagedata-catalog.json](../../generated/garagedata-catalog.json)
- [garagelooks-catalog.json](../../generated/garagelooks-catalog.json)
- [garagemods-catalog.json](../../generated/garagemods-catalog.json)
- [garagepaint-catalog.json](../../generated/garagepaint-catalog.json)
- [garagepartswap-catalog.json](../../generated/garagepartswap-catalog.json)
- [garageplatedesigns-catalog.json](../../generated/garageplatedesigns-catalog.json)
- [garageplates-catalog.json](../../generated/garageplates-catalog.json)
- [garagepolice-catalog.json](../../generated/garagepolice-catalog.json)
- [garagepolicekit-catalog.json](../../generated/garagepolicekit-catalog.json)
- [garagepolicevariants-catalog.json](../../generated/garagepolicevariants-catalog.json)
- [garagestock-catalog.json](../../generated/garagestock-catalog.json)
- [garagetracker-catalog.json](../../generated/garagetracker-catalog.json)
- [garagetrunks-catalog.json](../../generated/garagetrunks-catalog.json)
- [garagevariants-catalog.json](../../generated/garagevariants-catalog.json)

## Reference logic

- [garage_audit.py](../../../app/garage_audit.py)
- [garage_components.py](../../../app/garage_components.py)
- [garage_direct.py](../../../app/garage_direct.py)
- [garage_fields.py](../../../app/garage_fields.py)
- [garage_part_names.py](../../../app/garage_part_names.py)
- [garage_records.py](../../../app/garage_records.py)
- [garage_studio_engine.py.txt](../../sections/garage/garage_studio_engine.py.txt)
- [studio_garagedata.py](../../../app/studio_garagedata.py)
- [studio_garagemods.py](../../../app/studio_garagemods.py)
- [vehicle_parts.py](../../../app/vehicle_parts.py)
- [wyman_cars.py](../../../app/wyman_cars.py)
- [vehicleshare.py](../../engine/vehicleshare.py)
- [vehicleshare_data.py](../../engine/vehicleshare_data.py)
- [shopintros.py](../../engine/shopintros.py)
- [garage.py](../../engine/garage.py)
- [garagearmed.py](../../engine/garagearmed.py)
- [garagedata.py](../../engine/garagedata.py)
- [garagelooks.py](../../engine/garagelooks.py)
- [garagemods.py](../../engine/garagemods.py)
- [garagepaint.py](../../engine/garagepaint.py)
- [garagepartswap.py](../../engine/garagepartswap.py)
- [garageplatedesigns.py](../../engine/garageplatedesigns.py)
- [garageplates.py](../../engine/garageplates.py)
- [garagepolice.py](../../engine/garagepolice.py)
- [garagepolicekit.py](../../engine/garagepolicekit.py)
- [garagepolicevariants.py](../../engine/garagepolicevariants.py)
- [garagestock.py](../../engine/garagestock.py)
- [garagetracker.py](../../engine/garagetracker.py)
- [garagetrunks.py](../../engine/garagetrunks.py)
- [garagevariants.py](../../engine/garagevariants.py)
- [mm_gmods154.py](../../engine/mm_gmods154.py)

## Constants

- [garage__CALL_CLASSES_EXP.json](../../generated/named/full/garage__CALL_CLASSES_EXP.json)
- [garage__CALLED_TRACKER_WORDS.json](../../generated/named/full/garage__CALLED_TRACKER_WORDS.json)
- [garage__EXPERIMENTAL_KINDS.json](../../generated/named/full/garage__EXPERIMENTAL_KINDS.json)
- [garage__INSTALLED_PART_SLOTS.json](../../generated/named/full/garage__INSTALLED_PART_SLOTS.json)
- [garage__PLATE_EDIT.json](../../generated/named/full/garage__PLATE_EDIT.json)
- [garage__POLICE_GROUPS.json](../../generated/named/full/garage__POLICE_GROUPS.json)
- [garage__PSPEC_CLASH.json](../../generated/named/full/garage__PSPEC_CLASH.json)
- [garage__SIREN_KEYS.json](../../generated/named/full/garage__SIREN_KEYS.json)
- [garage__SPECIAL_VEHICLES.json](../../generated/named/full/garage__SPECIAL_VEHICLES.json)
- [garage__SPOT_ORDER.json](../../generated/named/full/garage__SPOT_ORDER.json)
- [garage__STANDOUT_SPOT_WHY.json](../../generated/named/full/garage__STANDOUT_SPOT_WHY.json)
- [garage__SWAP_ROW_SLOTS.json](../../generated/named/full/garage__SWAP_ROW_SLOTS.json)
- [garage__TRACKER_ITEMS.json](../../generated/named/full/garage__TRACKER_ITEMS.json)
- [garage__TRUNK_BAGS.json](../../generated/named/full/garage__TRUNK_BAGS.json)
- [garage__TRUNK_COMMODITIES.json](../../generated/named/full/garage__TRUNK_COMMODITIES.json)
- [garage__UNOWN_ORIGIN_WHY.json](../../generated/named/full/garage__UNOWN_ORIGIN_WHY.json)
- [garage__UNOWN_WHY.json](../../generated/named/full/garage__UNOWN_WHY.json)
- [garage__UPGRADE_ORDER.json](../../generated/named/full/garage__UPGRADE_ORDER.json)
- [garage__WEAR_ROWS.json](../../generated/named/full/garage__WEAR_ROWS.json)
- [garagearmed__ARMED.json](../../generated/named/full/garagearmed__ARMED.json)
- [garagedata__DONORS.json](../../generated/named/full/garagedata__DONORS.json)
- [garagedata__EDITION_CARS.json](../../generated/named/full/garagedata__EDITION_CARS.json)
- [garagedata__MODELS.json](../../generated/named/full/garagedata__MODELS.json)
- [garagedata__PROPERTIES.json](../../generated/named/full/garagedata__PROPERTIES.json)
- [garagelooks__BODY_KIT.json](../../generated/named/full/garagelooks__BODY_KIT.json)
- [garagelooks__CONFIG.json](../../generated/named/full/garagelooks__CONFIG.json)
- [garagelooks__LOOKS.json](../../generated/named/full/garagelooks__LOOKS.json)
- [garagelooks__NOTE.json](../../generated/named/full/garagelooks__NOTE.json)
- [garagemods__GROUPS.json](../../generated/named/full/garagemods__GROUPS.json)
- [garagemods__LISTS.json](../../generated/named/full/garagemods__LISTS.json)
- [garagemods__LOOSE.json](../../generated/named/full/garagemods__LOOSE.json)
- [garagemods__MODS.json](../../generated/named/full/garagemods__MODS.json)
- [garagemods__NAMES.json](../../generated/named/full/garagemods__NAMES.json)
- [garagemods__NEW.json](../../generated/named/full/garagemods__NEW.json)
- [garagemods__NEW_157.json](../../generated/named/full/garagemods__NEW_157.json)
- [garagemods__NOT_3D.json](../../generated/named/full/garagemods__NOT_3D.json)
- [garagemods__SHARED.json](../../generated/named/full/garagemods__SHARED.json)
- [garagemods__SLOTS.json](../../generated/named/full/garagemods__SLOTS.json)
- [garagepaint__FINISHES.json](../../generated/named/full/garagepaint__FINISHES.json)
- [garagepaint__LAYERS.json](../../generated/named/full/garagepaint__LAYERS.json)
- [garagepaint__OFFER.json](../../generated/named/full/garagepaint__OFFER.json)
- [garagepaint__PART_ITEM.json](../../generated/named/full/garagepaint__PART_ITEM.json)
- [garagepaint__SEEN.json](../../generated/named/full/garagepaint__SEEN.json)
- [garagepartswap__MOUNTS.json](../../generated/named/full/garagepartswap__MOUNTS.json)
- [garagepartswap__SKELETON.json](../../generated/named/full/garagepartswap__SKELETON.json)
- [garagepartswap__SLOTS.json](../../generated/named/full/garagepartswap__SLOTS.json)
- [garageplatedesigns__DESIGNS.json](../../generated/named/full/garageplatedesigns__DESIGNS.json)
- [garageplatedesigns__GROUPS.json](../../generated/named/full/garageplatedesigns__GROUPS.json)
- [garagepolice__POLICE_MARKERS.json](../../generated/named/full/garagepolice__POLICE_MARKERS.json)
- [garagepolice__POLICE_MODELS.json](../../generated/named/full/garagepolice__POLICE_MODELS.json)
- [garagepolice__ROOF_BARS.json](../../generated/named/full/garagepolice__ROOF_BARS.json)
- [garagepolicekit__DEPARTMENTS.json](../../generated/named/full/garagepolicekit__DEPARTMENTS.json)
- [garagepolicekit__MODELS.json](../../generated/named/full/garagepolicekit__MODELS.json)
- [garagepolicevariants__TRACKER_ITEMS.json](../../generated/named/full/garagepolicevariants__TRACKER_ITEMS.json)
- [garagepolicevariants__VARIANTS.json](../../generated/named/full/garagepolicevariants__VARIANTS.json)
- [garagetracker__SCP_BOOLS.json](../../generated/named/full/garagetracker__SCP_BOOLS.json)
- [garagetracker__UNLOCK_OR.json](../../generated/named/full/garagetracker__UNLOCK_OR.json)
- [garagetracker__UNLOCK_SET.json](../../generated/named/full/garagetracker__UNLOCK_SET.json)
- [garagetrunks__ESTIMATE.json](../../generated/named/full/garagetrunks__ESTIMATE.json)
- [garagetrunks__GAME.json](../../generated/named/full/garagetrunks__GAME.json)
- [garagetrunks__GAME_DIFFERS.json](../../generated/named/full/garagetrunks__GAME_DIFFERS.json)
- [garagetrunks__SEEN.json](../../generated/named/full/garagetrunks__SEEN.json)
- [garagetrunks__TYPE.json](../../generated/named/full/garagetrunks__TYPE.json)
- [garagetrunks__TYPES.json](../../generated/named/full/garagetrunks__TYPES.json)
- [garagevariants__CALLED.json](../../generated/named/full/garagevariants__CALLED.json)
- [garagevariants__CONFIG.json](../../generated/named/full/garagevariants__CONFIG.json)
- [garagevariants__DROPPED.json](../../generated/named/full/garagevariants__DROPPED.json)
- [garagevariants__FROM_SAVE.json](../../generated/named/full/garagevariants__FROM_SAVE.json)
- [garagevariants__GAME_STOCK.json](../../generated/named/full/garagevariants__GAME_STOCK.json)
- [garagevariants__LOOKS.json](../../generated/named/full/garagevariants__LOOKS.json)
- [garagevariants__MISSION.json](../../generated/named/full/garagevariants__MISSION.json)
- [garagevariants__MODEL3D.json](../../generated/named/full/garagevariants__MODEL3D.json)
- [garagevariants__NOTE.json](../../generated/named/full/garagevariants__NOTE.json)
- [garagevariants__POLICE_SPEC.json](../../generated/named/full/garagevariants__POLICE_SPEC.json)
- [garagevariants__STANDOUTS.json](../../generated/named/full/garagevariants__STANDOUTS.json)
- [mm_gmods154__LOOSE.json](../../generated/named/full/mm_gmods154__LOOSE.json)
- [mm_gmods154__MODS.json](../../generated/named/full/mm_gmods154__MODS.json)
- [mm_gmods154__SLOTS.json](../../generated/named/full/mm_gmods154__SLOTS.json)

## Editor update · 21 December 2026

The parts picker uses 505 model and slot groups across 169 models. It appears when exactly one saved word matches that slot and has named alternatives. An option replaces that word through the existing ordered component edit. Names and slots come from garage-options.tsv and remain experimental. The 2,924 decal references link by model, part and slot. Remove part clears the component, including its decal. Re-read the ordered list after removal because later positions shift. Tested the Carbonizzare sun strip and caliper sticker together on an exported copy. Console fit remains unverified.

## Additional references

- [garage-livery-references.json](garage-livery-references.json)
- [garage-options.tsv](garage-options.tsv)
- [garage-tyre-model-options.json](garage-tyre-model-options.json)
- [livery-rules.tsv](livery-rules.tsv)
- [tyre-evidence.tsv](tyre-evidence.tsv)

## Fleet maintenance and garage unlocks

A selection refers to individual vehicle records. Current view respects the category, search and owner filter. All owned vehicles uses the whole garage list. A selection can include vehicles outside the current view. Review the list before staging changes.

Repair, clean, refuel and tracker removal use the same verified operations as single edits. Repair includes the saved repair cost when supported. A missing condition record provides no fuel value. Never treat it as an empty tank. Only garages with an offered unlock can be added. Discovery does not grant property ownership.

The Preview 10 browser check on v1.0.2 refueled two vehicles and unlocked one location. The smaller three-vehicle test save allowed one refuel and eleven unlocks. Exported records retained vehicle identity, parts, cargo, owner, plate, tracker and space. Undo restored the original bytes. Console behavior remains untested.

## Trunk records and component identifiers

The Trunk tab uses the vehicle inventory row, its trunk and each nested item. The visible space number is the saved slot index plus one. Capacity choices exclude any size that would strand an occupied slot. A model with no supported trunk does not gain a fabricated capacity. An installed trunk and a vehicle eligible for a trunk are distinct. A quantity is a whole number from 1 to 99. Only empty bags or leaf items may be removed. Additions use compatible catalog items starting at one. Use the existing row identity when adjusting a quantity. Keep cargo edits separate from other edits on the same vehicle.

In the 999% v1.0.2 file, 22 trunks are installed. 24 vehicles offer capacity controls. The 118 cargo controls consist of 24 capacities, 60 empty spaces, 17 quantities, 10 removals and 7 bag-content selectors. The three-vehicle test file exposes 15 cargo controls. This measures controls on specific files, not a universal maximum.

The component lookup contains 165,263 names, 57,968 more than the previous build. All ten previously unresolved component IDs across the four reference saves now have names. The model-specific replacement picker still requires an installed match. A known component name alone does not establish a safe replacement. Feature references ending in _feature, _feature1, _feature01 or _ft remain inspectable outside the standard part selectors. Rechecking four saves preserved every prior option, path and value. The cargo lookup also recognizes 56 exact consumable IDs, including 0x0c6e5db4 (Patriot 6-Pack). A display label gives no permission to add a new item type.

Two additional saves have 20 unresolved component occurrences across 16 distinct IDs. Still to identify: de0bb16d, d114c808, b622019b, b8ce8194, e9cb37af, ddce0e56, 14511492, 3864d236, a66d34ef, 9ccd770e, a8864ed1, 197f4ed5, 71fc2204, 701436fd, 9fb1a796, 925ef94d. A match to an engine preset is insufficient to identify the individual part.

## Edit fuel and dirt, recognize stock rims and explain trackers

The saved no-scale components are front `74151025`, middle `5131ca5f` and rear `866734bd`. Read each at its actual component index. A middle setting does not imply the car has a third physical axle. Six snapshot checks found 28 front, 25 middle and 28 rear occurrences, across 28 of 122 vehicle records. The Hellfire example uses indices 18, 19 and 20. A scale edit replaces the corresponding word without appending a competing one.

For linked street records, the validated TLV sequence has tags 2–9 and flags 0,1,1,1,0,0,0,0. Read little-endian float32 fuel at tag 5 offset 0 and dirt at tag 6 offset 8, subject to the engine length and range checks. Stored values are fractions in [0,1]. Present them as percentages and leave unedited bytes alone. All 20 fuel and 11 dirt readings in six saves have individual inputs. No field is created when a tag is absent. A conflicting typed value and its matching shortcut must be rejected.

The engine reports tracker eligibility independently of component editing. An impounded Tempesta and a Thrax with a mismatched tracker attachment remained protected. A military tracker on a Lazer could be removed independently. The six fixtures contained no eligible safehouse parking example. Test one with an occupied safehouse parking space, verify the vehicle and its tracker in-game after reload, and compare the other tracker records.

## Safehouses and parking

Keep safehouses under Garage. Their parking capacity matters when choosing where to store a vehicle. Report usable spaces, occupied spaces and property access independently. A parking record alone does not establish that a bed, wardrobe or other facilities work.

For Jason's Key Lento house, the player reports an intact safehouse during the prologue and Chapter 1. After the fire at the end of Chapter 1, the building remains burned and normal safehouse use ends for Chapters 2–5. This is expected story progression. Do not repair it automatically.

| Field in OpportunityDataStorage (e576e2f2) | Genesis | 999% v1.0.3 |
|---|---|---|
| Place safeh_st000_jasonkeysapt | 4fdf20e8 | 4fdf20e8 |
| flags (67d26872) | 1 | 0 |
| owner (8c060170) | 1 | 1 |

The two snapshots establish a changed flags value with the same owner. They do not prove a universal unlock bit, a visual repair or the exact transition trigger. Check property records, estate flags, parking containers and discovery separately. [Upstream investigation](https://github.com/NotHGM/save-garage/blob/d0eb3fda972e5bd9cd8600da6db3a061d503a198/engine/safehouse.py#L10-L41).

Treat reactivating previous homes, opening future garages and enabling the two player-reported non-vanilla mega garages as explicit overrides. Exclude these from normal completion actions. Verify each property's ID, prerequisites and usable parking independently before assigning a chapter rule. Do not infer the same lock sequence for every house.

For vehicle modifications, check whether a customization word also has an inventory child. The reported engine level 4 pair is e76c57be and 05f7b77f. Both IDs are known. Check them on the same vehicle before treating the relationship as established. Generated axle and tyre choices require per-model testing.

## Non-vanilla garages

Big Pine (3bb3ec12) and Salton (242f09fb) are working locations reported by the player outside normal progression. Non-vanilla describes access through modification. The layout source alone does not determine whether a garage works. Ocean Beach has a separate individual override described below. A matching layout tag alone does not classify an unnamed property.

The current inventory reader exposes one planned indoor position per location on Genesis. That measures addressable records in this reader, not the size of the building. A normal completion action must not change property ownership. Keep intentional garage unlocks available and review their scope before applying.

## Engine level 4 evidence

In 999% v1.0.3 one linked Thrax (3e3d1f59) carries inventory child e76c57be under slot e1beda02 (slotid_vmod_thrax_base_engine) and word 05f7b77f once each. The other 26 linked vehicles have neither. The same Thrax pattern appears in related reference files, so do not count those as independent vehicles. Report the observed pair on this model. A single record does not establish a general engine replacement rule.

## Individual parking records

A locked location can accept a parking record independently of story access. The editor offers those actions individually with confirmation and omits them from bulk unlocks. On a 999% v1.0.3 copy, Big Pine, Ocean Beach and Jason's parking records survived Apply and export together. The Key Lento estate flag stayed off and Undo restored the original bytes. Ocean Beach has no verified in-game parking access. Do not count this as restoring a building or unlocking story facilities.

## Non-vanilla unlock switches

Ocean Beach garage (1d285cdb) is explicitly classified as non-vanilla alongside Big Pine and Salton. Its individual Unlock switch requests the saved property record with a warning. In-game access remains unverified, so bulk unlocks skip it. Big Pine and Salton retain individual and non-vanilla bulk support. Switching off a staged unlock cancels that change.
