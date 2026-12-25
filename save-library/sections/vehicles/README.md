# Vehicles and Standouts

## Vehicle performance maps from OpenSix

The XML root CVehiclePerformanceMaps supplies 285 stock model records with ten parameters per model. The two retained files are VehiclePerformanceData_nonWater.meta and VehiclePerformanceData_water.meta. All 251 non-water IDs match the stock rating table. The 34 water IDs add performance data where that table has none. 275 IDs match the model ordering list. The garage control offers 144 exact matches for selection, with all 34 water records available for comparison only. Keep catalogue-only models separate.

Join by the exact model ID. Never derive performance from the model name, handling bars, tuning or standout label. Source units are undocumented. Zero is a recorded value and can occur for inapplicable parameters. These are comparison values, independent of stored modifications. No ownership or availability follows from the XML.

## Standout families

The 281 compendium presets map to 143 model families. Match the complete model token after `vehiclepreset_` against the base catalogue and require a matching `vehiclespec_<model>_base_spec` or `vehiclespec_<model>_base_spec_item` definition. Verify the catalogue hashes before joining. The Police Maverick has a family label but no row in the 277 base entries.

Use this relationship for filtering only. The garage can use a different model identifier, including for the Boomazoom and SuperVolito. Never copy a compendium ID into a garage record. Keep discovery, driving, kit collection and physical storage independent.

[All topics](../README.md) · [AI file list](index.json)

Use the compendium key for discovery and the model hash for the vehicle. Check Driven independently. Keep Standout preset evidence with each name. Driving history includes paynsprayed u32 counters by category and owner. Total, Jason and Lucia are separate. Zero denotes all resprays. Keep fa9776a4 unidentified until verified.

## Guides and data

- [discovery-keys.tsv](../../sections/vehicles/discovery-keys.tsv)
- [field-guide.md](../../sections/vehicles/field-guide.md)
- [upstream-1.65.md](../../sections/vehicles/upstream-1.65.md)
- [15-vehicles.md](../../15-vehicles.md)
- [35-base-vehicles.md](../../35-base-vehicles.md)
- [standout-pairings.tsv](../../generated/standout-pairings.tsv)
- [driving-fields.tsv](../../sections/vehicles/driving-fields.tsv)
- [vehicles-fields.tsv](../../sections/vehicles/vehicles-fields.tsv)

## Catalogs

- [standout-pages.json](../../sections/vehicles/standout-pages.json)
- [vehicle-order.json](../../sections/vehicles/vehicle-order.json)
- [progress-counts.json](../../sections/vehicles/progress-counts.json)
- [vehicle-rename-words.json](../../generated/named/vehicle-rename-words.json)
- [vehicles.json](../../generated/named/vehicles.json)
- [ref-base-vehicles.json](../../generated/ref-base-vehicles.json)
- [ref-unique-vehicles.json](../../generated/ref-unique-vehicles.json)
- [vehicles_compendium-catalog.json](../../generated/vehicles_compendium-catalog.json)

## Reference logic

- [driving_records.py](../../../app/driving_records.py)
- [vehicle_kit_records.py](../../../app/vehicle_kit_records.py)
- [vehicles_compendium.py](../../engine/vehicles_compendium.py)
- [vehiclenames.py](../../engine/vehiclenames.py)
- [vehstats.py](../../engine/vehstats.py)
- [standout.py](../../engine/standout.py)
- [standoutdata.py](../../engine/standoutdata.py)

## Constants

- [standout__RECIPE_NOTES.json](../../generated/named/full/standout__RECIPE_NOTES.json)
- [standoutdata__RECIPES.json](../../generated/named/full/standoutdata__RECIPES.json)
- [vehiclenames__GERMAN.json](../../generated/named/full/vehiclenames__GERMAN.json)
- [vehiclenames__NAMES.json](../../generated/named/full/vehiclenames__NAMES.json)
- [vehicles_compendium__CAPS.json](../../generated/named/full/vehicles_compendium__CAPS.json)
- [vehicles_compendium__EXTRA_PAGES.json](../../generated/named/full/vehicles_compendium__EXTRA_PAGES.json)
- [vehicles_compendium__FLAGS.json](../../generated/named/full/vehicles_compendium__FLAGS.json)
- [vehicles_compendium__GAME_NAMES.json](../../generated/named/full/vehicles_compendium__GAME_NAMES.json)
- [vehicles_compendium__OTHER_PAGES.json](../../generated/named/full/vehicles_compendium__OTHER_PAGES.json)
- [vehicles_compendium__PAGES.json](../../generated/named/full/vehicles_compendium__PAGES.json)
- [vehicles_compendium__PCT.json](../../generated/named/full/vehicles_compendium__PCT.json)
- [vehicles_compendium__UNCOUNTED_KEYS.json](../../generated/named/full/vehicles_compendium__UNCOUNTED_KEYS.json)
- [vehicles_compendium__UNCOUNTED_PAGES.json](../../generated/named/full/vehicles_compendium__UNCOUNTED_PAGES.json)
- [vehstats__DAMAGE_TAGS.json](../../generated/named/full/vehstats__DAMAGE_TAGS.json)

## Vehicle progress and bulk editing

The six vehicle lists cover 157 cars, 29 bikes, 28 watercraft, 16 aircraft, 47 service vehicles and 281 standouts. A discovery flag of 1 means seen and 3 records Driven as well. Driving statistics and physical garage records are separate.

A base discovery uses the verified vehicle model and updates the linked page and total counters. The preview subtracts pending discoveries from the available page capacity. Missing counter evidence, uncertain mappings and full pages are reasons to skip an addition. A verified standout discovery appends the preset key with flag 1 or 3. It leaves totals and kits alone. Check the standalone collection counters separately.

Four save copies each exposed 254 standout kit flags, six vinyl controls, 8,093 driving fields, 237 respray values and 16 stunt fields. Kit edits use the exact story-owned Boolean record once per qualifier, rejecting duplicates, ambiguous paths and stale values. Extra kit groups are outside the 281 standouts. Vinyl flags remain experimental.

On the early test save 526 new discoveries applied together, including 280 standouts. The other 32 comprised 17 existing records, 14 unsupported base additions and one limited by its page counter. Undo restored the original bytes. A chapter 4 test added 255 missing standouts and reopened all 281 without altering any other section. These are file checks. Console display and persistence still need testing.

## Vehicle discovery evidence

Transport matched all six underlying vehicle keys across 80 related snapshots from 36 sessions. Taxi already had a working key. Rental Bus uses 0df7de53 and Furrow uses 35d92731 on the Industrial page. Preserve existing legacy entries and reject conflicting counter updates. The Off-road page still needs before and after saves for natural scans seven and eight.

Transport advanced from 1 to 6 on an early save and from 3 to 6 on Company Cars. The released 999% save needed zero additional Discover or Driven records. Garage and inventory stayed unchanged.

## Restore missing Sedan records at full count

If Sedans shows 29 but a verified entry is missing, choose Discover or Driven on that row to restore it. The preview identifies repairs that leave totals unchanged.

Only the exact full Sedan counter b34a29b2 with the known 29-model catalog and unique valid saved flags qualifies. A repair restores the missing compendium key without adding to totals. In mixed batches only normal additions increase totals. Off-road and Transport retain their separate checks.
