# Equipment, items and slots

## Typed inventory and saved unlock evidence

The 4,076 LSCH documents contain 2,837,534 parsed structure records. Of 3,801,737 hash fields compared with inventory and saved unlock IDs, 20,702 occurrences matched. Grouping by document, structure, field and ID yields 12,600 relationships for 8,258 distinct IDs across 183 documents. This scan overlaps the earlier four-family comparison.

All 2,045 saved unlock identities agree with the progression catalogue by ID and internal name. Across 43 distinct snapshots, 657 had one observed byte, 1,200 had two and 188 had three. Missing records are counted separately from zero. These snapshots include edited saves and related checkpoints. A byte is evidence for its own record only. Neither frequency nor a nonzero byte proves ownership or an effect. All 18 physique gain and loss award entries remained zero across this sample, even with differing training levels. Retain the independently editable training fields.

## Pocket catalogue cross-check

The 76 distinct Pocket IDs in slot-quantities divide into 14 standard supplies, 45 previously supported optional items, 12 special valuables, three document additions and two independently managed rewards (Rosebud’s Crystal and Old Dossier). Gold Doubloon and Meteorite are separate observed stacks outside these 76.

The document rows 33d398af, 8352c629 and ad3b127e target slot dfb35a06 with limit one. The first is a Bottled Note, numbered six by its lookup. The other two lack verified English labels. The treasure map description follows its internal name. Neither holding a document nor possessing jewelry should be used to infer discovery or quest completion.

## OpenSix valuables and bag contexts

OpenSix loot tables contain 1,962 entry references. Twelve additional valuables match type 5 entries and the Pocket slot dfb35a06 with a catalogue limit of ten. Eleven have labels. Keep the two Fuego Necklace IDs separate. The twelfth uses the generic description of special jewelry 011. None of the twelve appeared in the 43 snapshots. Inventory edits need in-game verification and do not imply a world pickup, mission change or a watch collection flag.

In the same pool, slot e2f17c38 occurs under four bag models. Looking two levels above each item distinguishes 194 trunk rows (23c538be), two carried rows (5e21b84f) and one other row (efae1e3a). Never equate the catalogue slot quantity of 99 with a tested capacity. Neither cash nor pocket ownership follows from a bag row.

## Wasteland Off-Road Voucher

Award 11eed6a4 specifies one decf76cb (voucher_ie_broken_vehicle_mod_shop_gift_001). One of 25 saves has both the award count of one and one physical voucher for Lucia. All 24 other files have neither. Jason has neither record in the sample. The observed inventory is list 1 directly under Lucia's root at df364e47, quantity one, unequipped, without children. Use the actual saved slot rather than the generic catalogue slot.

Keep this recovery independent of award history and money. The item could already have been spent. Compare a save immediately before and after redeeming it at the shop to identify any separate redemption state.

## Shared safehouse stock

All 25 byte-distinct files contain character_safehouse (7b3e590a) under sp_player in Lucia’s inventory. The container uses slot 28e5e6dc. Its 343 observed stock rows are unequipped list 1 leaves at d140c7b7. Keep the parent in the item identity. Eleven IDs may also occur in personal pockets. A matching pocket item is no reason to skip a missing safehouse row or to change its quantity.

The safehouse-stock table covers 35 drinks, 21 foods and 11 supplies. Quantities of one appeared 259 times and two appeared 21 times. A single potentially modified save had 63 rows at 999. Never use 999 as a suggested amount. Limit bulk fill to missing examples among the 28 items seen at one or two. The other 39 remain individual. Protein Shake, both Blitz smoothies and CBD Soda use a conservative one-item limit. The two smoothies and CBD Soda have a generic catalogue slot but verified safehouse placement. The catalogue’s unrestricted quantity marker does not establish a gameplay maximum.

Two of five minifridge restock IDs occur in this storage in the additional example. The dedicated restock slot and quantities differ. Do not equate this storage with a physical fridge. Save before taking a drink, after taking it and immediately after a restock to establish the connection.

## Optional tool inventory

The expanded comparison covers 25 distinct files and 400 root tool rows. Both characters have examples of 23 of the 24 catalogue items. The mobile phone tool has no matching row. Treat the SIM and phone mod container separately.

| Item | ID | Files with both owners | Catalogue capacity |
| --- | --- | ---: | ---: |
| Advanced Jammer | 00829e1b | 1 | 1 |
| Bolt Cutters | 291f11d3 | 1 | 1 |
| Cable Tie | ad4c3faf | 2 | 10 |
| Flash Drive | ddfaae18 | 1 | 5 |
| Lockpick | 54e65fba | 1 | 1 |
| Plate Changer | 2dec0628 | 1 | 1 |
| Tracker Jammer | 311b5b76 | 1 | 1 |
| Candy Cane Lure | 4ffa2a05 | 1 | 1 |

All examples above use list 1 under the character root, slot c4de1c03, quantity one and unequipped. These saves may be modified. Do not infer use in gameplay or write the catalogue capacity as a default. Keep the seven tools separate from normal bulk additions and the lure separate from both. To verify each, reload a copy after adding one item and check the corresponding action prompt or lure menu. Save again to check persistence.

## Five linked equipment grants

Seven two-entry awards each specify an unlock and a physical item with the same ID. The following masks describe the bits requested by the award. They do not replace the entire byte.

| Tool | Item and access ID | Award IDs | Mask | Observed when carried |
| --- | --- | --- | ---: | ---: |
| Slim Jim | b1a3c751 | c904a78e | 6 | 6 |
| Snap Gun | ee916660 | 38da323f | 6 | 6 |
| Cut-Off Tool | 4585125a | 069b6cdc, c4d40232 | 6 | 6 |
| Key Cloner | 80718941 | 21f8ed6f, fd519322 | 2 | 2 |
| Dye Pack Jammer | 8642d967 | ce885c01 | 14 | 15 |

All five were absent with zero access in 15 snapshots. Four had one copy per character and the values above. These related checkpoints and edited examples do not prove that the game always grants both characters a copy. Apply shared access once and only add absent items for the requested characters. The jammer uses the existing shop offer entry. Preserve its low bit. A zero value becomes 14, even though the reference has 15. To distinguish an acquisition indicator from a later status change, save before purchase, immediately after purchase and after using the tool once. Check the other character separately.

## Key Cloner access and possession

Award `fd519322` sets the shared unlock mask `0x02` for `80718941` and supplies the physical item with the same ID. Award `d066f6c4` supplies the item alone. An existing item does not justify adding a duplicate. Select the recipient explicitly when supplying the tool. A shared unlock has no individual recipient.

Across 19 distinct snapshots, 15 had the flag clear and neither character carrying the item. Four had it set and one tool each. These include related checkpoints and edited saves. The Help topic, discovery and usage counter are separate. To test the in-game effect, compare a tool-only copy against a tool plus access copy at the same vehicle, with the same character and story progress.

## Individual reward flags

These actions request only the bits specified by the source rule. A zero value becomes 14 for the three availability bits. Reference copies frequently show 15, which includes a separate low bit. Keep that bit as found.

| Record | Evidence | What remains independent |
| --- | --- | --- |
| Hawk & Little Morgan standard kit 0c7ed785 | fb6b7132 enables all three bits. 370622cb clears them and three other grants use conditions. | Neither the base gun nor fitted parts change. Compare the shop before and after the story grant to identify repeat resets. |
| Advanced tracker removal fee 74113c00 | a54e82b7 sets three bits. Three snapshots showed 15, sixteen showed zero. | The full mission also touches contacts and other flags. Check service access before and after the mission on the same car. |
| ’55 Stanier 381809f8 and Daisy Stanier 58aa0cbe | 4fb82a98 sets the base availability and only visibility on the preset. 0ac23631 sets the remaining preset bits separately. | Leave the preorder flow marker 554f73c6, Shore Court and vehicle storage untouched. Check the listing and the actual garage separately. |
| Kenton charter e0a9593a | b1610384 enables all three bits on the same record as the Treasure hunting Help topic. Four snapshots showed 15. One of those had no detector upgrade. | Never infer a payout from the raw award quantity 400. Compare the charter, Help topic, sites and pending payments on both sides of the charter event. |

The editor area and scope columns in the availability table identify a primary route for all 585 varying targets. A route is a lookup aid. Availability depends on each save’s actual rows and eligible owners.

## Linked shop availability

The day-one offer ef8feb56 includes nine garment entries, both outfits, two hairstyles, The OG weapon decoration and one face cosmetic. Its two flow markers 688d55f4 and 83a6f855 use separate single-bit rules. Leave them alone when editing shop availability. The engine’s English catalogue identifies the day-one cosmetic as 80s Soft Smoky Glam (747a2e80). Two separate awards enable 80s Pop Shimmer (1727eef9 → d7286217) and Lilac-Brown 90s Beachy Waves (6b066c06 → cdb118a2).

The Bathrobe e3c07ceb appears in four awards. The chapter 3 Lucia wardrobe entry 1d057a54 belongs to ef23ccc6. Editing the availability of either entry alone leaves the active outfit, chapter, house and wardrobe contents intact. Check the dressing menu before and after purchase to distinguish availability from wardrobe ownership.

Use the unlock rules in the award targets table, independently of direct inventory items. The following comparisons cover 19 distinct snapshots, including modified saves. The distribution establishes which flags occur together. It does not establish a mission trigger.

| Award | Offer | Saved values | Edit scope |
| --- | --- | --- | --- |
| 258a4c7e | Venturas BLVD Pro Racer e292c5e3 and Elegy fdc63d86 | 15 pairs at 0 and 11, four at 15 and 15 | The livery has three flags. The Elegy rule sets visibility alone, mask 4. Award b8aab2f3 handles its other two flags separately. |
| 29aec1fe | Signature hair 9a02c28a and Induction Cut cce8414e | 15 pairs at zero, four at 15 and either 14 or 15 | Link to the existing cut without applying it to the character. |
| 547e18eb | Hunting outfits 1acf881b and c43151db | 16 sets at zero, three with both costumes at 14 and all ten garments at 15 | Each wearer has a cap, windbreaker, top, cargos and boots. Preserve the opposite wearer when selecting one set. |
| ce885c01 | Dye Pack Jammer 8642d967 | 15 at zero and four at 15 | Availability is independent of the physical item in either inventory. |

Set only the requested bits. The three shop flags use mask 14. Preserve bit zero even if a later save has it set. Compare the shop before and after the edit, then acquire the item in game and save separately to identify any additional ownership effects.

## Physical tools and fishing tackle

The tool-slots dataset covers all 24 slotid_tool (c4de1c03) catalogue definitions. In 19 distinct saves, 232 rows representing 15 items use list 1 directly under the recipient’s root. Every quantity was one. One small saltwater lure was equipped. The other 231 were unequipped. A missing grant adds one unequipped row without changing current equipment, usage, catch history, unlocks or discovery. Check every inventory list for an existing copy first.

For the Candy Cane Lure (4ffa2a05) all six lure templates under /77378909 match after replacing item IDs. In /0622eda3/c53812ff all use the same tool slot and quantity one. Award bc41916e has two quantity-one entries with distinct ad8a7ab5 values 7249abf4 and 807f485f. They do not prove that one character gets two copies. The original 19 files had no positive example. The expanded comparison above adds one file. Keep the grant separate. Verify with a before and after of the actual reward, then compare both characters’ inventory and fishing selection after reload.

The eight other absent tools have no demonstrated save layout in these samples. For each, save before obtaining it, after receiving it and after using it to distinguish temporary mission items from persistent equipment. A catalogue quantity of three on the parachute does not justify adding three copies.

## Inventory space in Review changes

Count Items rows per owner with invslots.status before and after staging the whole selection. Clothing, looks, weapons, vehicles, money and other rows sum to the owner's total. Both characters’ vehicles use Lucia’s inventory. A new vehicle may consume several entries. Raising the quantity on one existing row can cost zero.

The largest observed loading inventory used 5,492 entries. The editor allows 300 additional entries and retains a larger starting allowance when present. Neither number establishes a console limit. On failure use the writer's owner, current usage, requested additions and allowance to calculate the shortfall. Removing one pending edit does not necessarily free one entry. Recalculate after revising the selection.

The early save uses 162 entries for Lucia and 123 for Jason. The modified Company Cars example uses 2,022 and 746. Its 693 money rows for Lucia include 666 extra bank rows. Retain them. Never run cleanup as a side effect of preview or export.

## Pocket quantities

Use the main inventory list under the character root. A pocket row has slot `dfb35a06`. Validate item, parent, row identity and current quantity together. Missing means zero for display. A new row needs a positive quantity and a fresh inventory identity. Leave cards, unrelated loot, usage history and storage untouched.

In the main item table match the key against `e9806307`, then read `bb4d7354` by slot `ac2f285c` and quantity `9ea8b8f4`. The dataset lists 76 positive pocket values and 30 bag loot values for `e2f17c38`. These are different slots. A bag or pocket limit does not give a trunk limit. Only the 14 supplies with existing pocket recipes are offered here.

| Supply | Conservative refill | Catalogue quantity |
|---|---:|---:|
| Adrenaline | 3 | 3 |
| Zombix | 5 | 5 |
| Cigarettes | 40 | 40 |
| Macizo Cigar | 3 | 3 |
| Driip Vape | 2 | 3 |
| Joint | 1 | 3 |
| Vitality and Pure Manifesticks, each | 5 | 10 |
| Coke Baggie | 1 | 5 |
| Trauma Kit, First Aid Kit, Energy Bar and Pet Snack, each | Manual only | 10 |
| Veterinary Pills | Manual only | 2 |

In the controlled Pipework and cigar saves Jason kept two Zombix and gained three Macizo Cigars. The reference save has two Joints and two Coke Baggies for Lucia. A refill must never lower either count. The five manual-only items lack game-written examples here. To verify retention, add one on a copy, save and reload in game and compare the same character's pocket with the export before trying a full stack.

## Shop unlock flags

Read single-player awards by award ID. Require every entry to be an unlock rule with Unlocked, Visible and Purchasable all on, no extra flag and no direct grants. Across the four supported families 224 distinct targets qualify. Two lack a plain English item label and one tattoo remained zero in both comparison saves. The 221 supported targets comprise 129 cosmetics, 71 vehicle modifications, 13 grooming items and eight grooming sets. The editor uses the display label from the item text table. It never substitutes the label for the internal ID.

Use the current save's unique paired unlock arrays. Apply the mask `old | 14` only to a selected target. Preserve the low bit and every higher bit. On SARC0003 the vehicle changes are 58 from 9 to 15, 12 from 13 to 15 and one from 0 to 14. The other 150 start at zero. All 221 already have the three bits in the reference save. These flags neither grant inventory nor fit modifications. Shop and story restrictions can still apply.

The rank table's first level links to 25,015 unlock rules. Of the 24,106 rules enabling exactly these three flags, none have unique editable rows on the early save. An absent row cannot safely be treated as locked. For a missing record, capture before and after the item becomes available in the shop, then after purchasing it, to distinguish a default from a new saved override.

## Extra tools and fishing gear

The Relay Box, Parachute Backpack and fishing lures use the same list 1 root tool slot as the Screwdriver and Police Scanner. Match the exact catalogue ID and require the expected parent and slot. Treat an unreadable inventory or misplaced item as unknown. These records sit outside the twelve equipment objectives. They do not establish which tool is currently equipped.

[Read the metadata evidence](catalogue-membership.md) · [catalogue-overlap](catalogue-overlap.tsv)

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

## Physical tools and carried loot

Read-only comparison of both characters in Genesis and 999% v1.0.3 found holder add53a2d in slot 5e21b84f in all four inventories, with zero children. Do not count the holder as a filled bag. The external carried-bag example places a bag under the holder and loot leaves in slot e2f17c38. A loaded local bag is still needed to verify that structure. Separate carried loot from pockets and trunks.

Both characters have c7b2d735 in both saves. Both have cbbc1170 only in 999%. These are list 1 entries in slot c4de1c03. Keep physical presence separate from checklist acquisition, compendium and award flags. Metal Detector spec d17e2826 is named in the lookup but absent from all four inventories. The proposed list 3 weapon-container pairing needs a controlled pickup comparison.

Research sources include [carried items](https://github.com/Whattaxes/Vice-Vault/blob/aebc902335db143ffd362676828d93ac79b413df/engine/carried.py#L36-L81) and [tool references](https://github.com/Joshhooger/twist-it-gta/blob/32a3fdd740a776972d2ff1ce411f16589dafc80c/app/tools-library.json).

## Equipment parent and slot checks

In Genesis, the 999% v1.0.3 save and the sample SARC0000, all 38 observed rows across eight checklist tool identities were direct children of the respective character root in slotid_tool (c4de1c03). Binoculars and Flashlight use list 3. The other six use list 1. Count exact structural matches. Treat unexpected parents, slots or lists as unknown. Do not equate an acquired flag with physical possession. Screwdriver and Police Scanner use the same parent and slot, outside the 12 objectives. Keep the empty carried holder separate from its bag and contents.
