# Equipment, items and slots

[All topics](../README.md) · [AI file list](index.json)

Preserve owner, parent, slot and row identity. Use the inventory engine on a working copy.

## Guides and data

- [25-inventory-slots.md](../../25-inventory-slots.md)
- [equipment.tsv](../../sections/inventory/equipment.tsv)
- [equipment-fields.tsv](../../sections/inventory/equipment-fields.tsv)

## Catalogs

- [consumables-catalog.json](../../generated/consumables-catalog.json)
- [equip-catalog.json](../../generated/equip-catalog.json)
- [inventory-slot-names.json](../../generated/inventory-slot-names.json)
- [invrepair-catalog.json](../../generated/invrepair-catalog.json)
- [invslots-catalog.json](../../generated/invslots-catalog.json)
- [items-catalog.json](../../generated/items-catalog.json)
- [magstyleunlocks-catalog.json](../../generated/magstyleunlocks-catalog.json)
- [game-item-names.json](../../generated/named/game-item-names.json)
- [item-internal-names.json](../../generated/named/item-internal-names.json)
- [item-labels.json](../../generated/named/item-labels.json)
- [items.json](../../generated/named/items.json)
- [owner-labels.json](../../generated/named/owner-labels.json)
- [slot-names.json](../../generated/named/slot-names.json)

## Reference logic

- [assetgrant.py](../../engine/assetgrant.py)
- [consumables.py](../../engine/consumables.py)
- [equip.py](../../engine/equip.py)
- [invrepair.py](../../engine/invrepair.py)
- [invslots.py](../../engine/invslots.py)
- [itemcatalog.py](../../engine/itemcatalog.py)
- [itemcode.py](../../engine/itemcode.py)
- [itemnames.py](../../engine/itemnames.py)
- [items.py](../../engine/items.py)
- [magstyleunlocks.py](../../engine/magstyleunlocks.py)
- [slotnotes.py](../../engine/slotnotes.py)
- [slotreuse.py](../../engine/slotreuse.py)

## Constants

- [assetgrant__STATES.json](../../generated/named/full/assetgrant__STATES.json)
- [consumables__GAME_TEXT.json](../../generated/named/full/consumables__GAME_TEXT.json)
- [equip__EXTRA_SLOTS.json](../../generated/named/full/equip__EXTRA_SLOTS.json)
- [equip__HIDES.json](../../generated/named/full/equip__HIDES.json)
- [equip__STATE_WORDS.json](../../generated/named/full/equip__STATE_WORDS.json)
- [equip__WHO.json](../../generated/named/full/equip__WHO.json)
- [invrepair__BUSY.json](../../generated/named/full/invrepair__BUSY.json)
- [invrepair__FIXED.json](../../generated/named/full/invrepair__FIXED.json)
- [levels__NAME.json](../../generated/named/full/levels__NAME.json)
- [invrepair__NTH.json](../../generated/named/full/invrepair__NTH.json)
- [invrepair__UNFIXED.json](../../generated/named/full/invrepair__UNFIXED.json)
- [invrepair__VMOD_SUFFIXES.json](../../generated/named/full/invrepair__VMOD_SUFFIXES.json)
- [invslots__GROUPS.json](../../generated/named/full/invslots__GROUPS.json)
- [itemcatalog__GUNS.json](../../generated/named/full/itemcatalog__GUNS.json)
- [itemcatalog__ITEMS.json](../../generated/named/full/itemcatalog__ITEMS.json)
- [itemcatalog__TAGS.json](../../generated/named/full/itemcatalog__TAGS.json)
- [itemcatalog__TYPES.json](../../generated/named/full/itemcatalog__TYPES.json)
- [itemcode__GEAR.json](../../generated/named/full/itemcode__GEAR.json)
- [itemcode__ROUTES.json](../../generated/named/full/itemcode__ROUTES.json)
- [itemcode__WHO.json](../../generated/named/full/itemcode__WHO.json)
- [itemnames__ITEM_LABELS.json](../../generated/named/full/itemnames__ITEM_LABELS.json)
- [itemnames__ITEM_NAMES.json](../../generated/named/full/itemnames__ITEM_NAMES.json)
- [itemnames__SLOT_NAMES.json](../../generated/named/full/itemnames__SLOT_NAMES.json)
- [itemnames__VEHICLE_MODELS.json](../../generated/named/full/itemnames__VEHICLE_MODELS.json)
- [items__ORDER.json](../../generated/named/full/items__ORDER.json)
- [items__PART_KINDS.json](../../generated/named/full/items__PART_KINDS.json)
- [items__PHONE_KINDS.json](../../generated/named/full/items__PHONE_KINDS.json)
- [items__SHOP_SLOTS.json](../../generated/named/full/items__SHOP_SLOTS.json)
- [items__SLOT_NAMES.json](../../generated/named/full/items__SLOT_NAMES.json)
- [items__TRY_ON.json](../../generated/named/full/items__TRY_ON.json)
- [items__WHO_CODE.json](../../generated/named/full/items__WHO_CODE.json)
- [magstyleunlocks__GROUP_ITEMS.json](../../generated/named/full/magstyleunlocks__GROUP_ITEMS.json)
- [magstyleunlocks__GROUPS_NOT_WRITTEN.json](../../generated/named/full/magstyleunlocks__GROUPS_NOT_WRITTEN.json)
- [magstyleunlocks__TATTOOS_KNOWN.json](../../generated/named/full/magstyleunlocks__TATTOOS_KNOWN.json)
- [slotnotes__SCOPES.json](../../generated/named/full/slotnotes__SCOPES.json)

## Equipment progress, use and saved inventory

12 acquisition flags, nine item use counts, three raw time values, two summary use counts and one stored acquisition count were present on all four checked saves. The flag totals and stored counts were 3, 12, 11 and 12 respectively. **Match stored count** explicitly stages the number of selected flags, including hidden rows when the full set is loaded. It leaves individual usage alone. A partial search result cannot safely supply that count.

Usage counts are unsigned 32-bit integers. The three time fields use nonnegative signed 64-bit values. The unit is unverified. Keep exact decimal strings. The stored count is an unsigned byte. A normal complete set is 12. Slim Jim thefts use the same field as Travel and are separate from uses. The v1.0.2 save has 48 uses and 46 thefts.

Check Lucia and Jason separately. Binoculars and Flashlight use inventory list 3. Pry Bar, Slim Jim, Snap Gun, Cut-Off Tool, Key Cloner and Dye Pack Jammer use list 1. Count exact item matches only. Unexpected lists are unknown. No physical inventory pairing is established here for Duffel Bag, Headphones, Masks or Metal Detector. Metal Detector compendium evidence uses the type 6 equipment list separately from acquisition. No inventory grant is implied by a progress edit.

The early save changed only nine Boolean values when all missing acquisition flags were selected. Its stored count remained 3 until separately matched. The browser test exported and restored the original bytes with Undo.

## Preview equipment totals and check Pry Bar inventory

Bulk acquisition previews the total across all 12 flags, including pending edits. Select Match stored count to stage that number with the acquisition changes. Empty filters return to All after Apply. Each tool shows its own measure, such as crates opened or locks cut.

Pry Bar maps to tool_crowbar (7f0af9fe) in list 1 under slotid_tool. Six saves each showed one row per character. Eight equipment items now have verified inventory identities. A physical row alone cannot establish usage. No inventory changes are made by acquisition edits.

PROG_EQUIP_*_STAT1 distinguishes Binoculars time used from Flashlight and Headphones time equipped. Keep all three exact raw values until a timed comparison establishes their unit. Duffel Bag counts uses, Pry Bar crates opened, Masks masks equipped, Metal Detector items found, Slim Jim vehicle doors opened, Snap Gun locks opened, Cut-Off Tool locks cut, Key Cloner keys cloned and Dye Pack Jammer dye packs disabled. Record a before and after pickup for each of the four unpaired tools with no other inventory changes.
