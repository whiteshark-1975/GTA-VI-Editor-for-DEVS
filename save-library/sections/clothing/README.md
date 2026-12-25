# Wardrobe, appearance and tattoos

## Wardrobe shop references

69 item nodes reference 63 distinct garments at nine named shops. Require a unique clothing shop label in the document and an exact catalogue ID. Forty references use the item attribute and 29 use attribute 45194460. They describe location associations only. Two additional garment state IDs and five tattoo state IDs are separate from shop items. Ownership is determined by the inventory of the loaded save.

## Native shop colours and encoded clothing groups

The shop swatch definitions match 5,636 existing editor items. 5,252 have a nontransparent primary value. Read packed colour from the low bytes in red, green, blue order. Red ff1b3dc2 yields #c23d1b and Blue Glossy ffcc9769 yields #6997cc. Never turn a transparent primary into a black chip. Textures and material tints can change the rendered result.

The typed garment definitions corroborate all 1,927 prior clothing states on 726 kits. Out of 1,425 composites, 57 pass the initial piece and state checks. Removing 31 existing base packs and one saved outfit leaves 25 more combinations. Four are named sets with different states and 21 have no native display name. Preserve unlisted slots and present partial combinations as pieces rather than complete costumes.

## Player body shapes from kit settings

The game defines 486 shape kits in 38 groups. This includes nine Jason RPG choices, eleven Lucia RPG choices and 466 generic entries in 36 groups. 432 of 438 IDs from the earlier external table match. Keep distinct choices with the same weight. Avoid interpreting the suffix on a kit name as a percentage.

The comparison found 204 appearance rows in 43 snapshots. Both owners have an RPG kit on the base look (3db5f65a). Other looks may use a different kit. Preserve each independently. KitName 65121749 stores the choice and StateName 3eaddcd7 uses base 44e21c90. None of the 86 owner caches contain those shape IDs. No update to training, inventory or progression follows.

One modified Lucia save has seven extra categories on looks 13cbed55, 2750d0b2 and 3db5f65a, supporting 82 game-defined values across those groups. The modified file demonstrates layout only. The other generic groups have no matching saved example here. Do not equate body shapes with surface records. The two material sources contain 25,000 records and 49,008 texture references. All 1,154 earlier weapon-build surface references match, without a direct saved colour mapping.

## Wardrobe budget eligibility

Match modifier 10058d87, condition d6a24f9e, tier c96fec6b and currency 7c407083 with the same base amount and item ID. The condition references unlock_gtaplus and unlock_gtaplus_rewards. The matching factor is 0.9 on 4,529 items. The other 106 keep their original price. Three items also have a rule at another tier. Never stack them.

The optional planner rounds each estimated charge up to whole dollars. A $35 item therefore counts as $32. This is a conservative planning convention. The actual shop rounding and account eligibility need in-game evidence. Neither ownership nor wallet rows establish eligibility.

## Ownership comparison · 43 snapshots

Across 458 varying garment unlock IDs, 123 have at least one identical flag value (14 or 15) both with and without the matching item in either playable inventory. There are 6,365 observations of 15 without the item and 2,743 with it. These include related and modified files. Retain the independent ownership check. No shop access rule follows from bit 0.

## Outfit templates and garment sets

The item template catalogue contains 107 costumes and five garment sets with 380 garment references. Compare exact item IDs against the wardrobe menu for each wearer. Sixty complete sets belong to Jason and 50 to Lucia. Nine duplicate existing reward combinations by exact item membership. The 101 other complete combinations add 53 for Jason and 48 for Lucia.

Two additional mannequin looks contain three normal garments each and a Motocross Chest Guard. The women’s guard 6ef3077f is Black, Red & Yellow. The men’s guard c07229a3 is Black & Lime Green. Both are vest entries. Keep them outside wardrobe grants. The remaining wearable items across all 112 templates reduce to 138 distinct items for Lucia and 181 for Jason.

Early SARC0003 has the pieces for 14 of Jason’s 60 complete combinations and none of Lucia’s 50. The 999% save has all 319 eligible items. The template equipped field is true across 60 templates and false across 52. This describes the template payload. It does not establish a saved outfit, current appearance or award history. Verify a new mannequin look by purchasing its pieces in game and comparing the wardrobe and worn slots separately.

## Clothing shop availability

All 208 garment identifiers match their lookup names, English labels and award rules for visibility, availability and purchase. Each was present in all 19 snapshots and appeared with and without the full mask 14. Of these, 197 match the wardrobe inventory catalogue by wearer. Ten are dental accessories and one is a manicure. The catalogue contains 110 Lucia targets and 98 Jason targets. Compare availability-evidence in the dataset.

Set only the three availability bits and retain the low bit. Of the 208 targets, 168 have a single availability award source and 40 have multiple sources. An enabled item cannot identify which award fired. Keep purchase, equipped state, worn appearance and balances separate. Check a locked shop item before and after the edit, then purchase it and compare inventory and money in the third save.

## Wardrobe budget

The base price uses a single unit in tier c96fec6b, type 537ee473, with a single currency 7c407083 and no secondary cost. The catalogue key must agree with the item field. All 28 weapon variants with separate shop and award prices match. The 23,985 matching catalogue items include 4,635 clothing rows in the engine, of which 80 have alternative offers. No price means unknown. Never infer a zero price or charge the player.

The Wardrobe lists 2,374 priced items for Lucia and 2,251 for Jason. Eight body armour colours across the two characters and two motocross guards use the torso slot. They remain outside bulk clothing grants. The budget limits a grant selection using base prices. Shop modifiers, unlock eligibility and actual purchase history are independent. Compare the same garment on the store screen before and after a discount to establish a transaction price.

## Nail salon

The inventory catalogue contains 111 Lucia manicure and five pedicure entries. Their kit names match all 116 IDs. The English table names 108. For the other eight, show the model design number without inferring the colour.

On the reference save the equipped e73f6963 manicure has a quantity-one wardrobe row and four matching appearance kits. Switching must preserve the row identity, parent, quantity, equipped flag and layout of each matching look. Natural toenails 70dae552 have four appearances and no corresponding purchased row. The early save has no purchased polish or matching manicure kit. A plain inventory grant produced an unequipped item and cannot serve as a salon purchase.

Compare a first manicure and first pedicure on separate branches from the same natural save, then remove each through the salon and reload. Record the inventory parent, equipped flag and exact kit substitutions before adding first-purchase support.

## Barber services

The engine offers 197 choices for Lucia and 216 for Jason. The 413 character and service combinations include shared colours and story looks. The item table provides 348 direct text joins and 46 offers also match the independent strand preset table. Separate catalogue choice, row item, model and worn appearance. For example, Jason’s Heavy Stubble uses shop item 43987b75 and appearance 6ce0ddaa. Light Brown beard colour 0a583c2e maps to 7e926c2d and four supporting shade kits.

Use the barber writer to update linked inventory and appearance. Use the independent colour control to preserve different story hairstyles. Verify a salon change after switching characters and reloading. Check beard and hair colour separately, especially when another saved look has different facial hair.

## Tattoo ownership and appearance

The parlour catalogue and character pools expose 380 Lucia and 392 Jason entries. A finish counts separately. Exact English label joins confirmed all 687 previously named entries and supplied the remaining 85. Of the 772 items, 355 are listed and three are retired Wreath finishes. The rest are pool entries without a shelf listing. There are 289 body area hints from a hash-verified kit name. No placement is inferred from a design title.

Check the wardrobe inventory row, base appearance, other appearance records and last-purchase flag separately. An alternate appearance alone cannot establish ownership. Use tattoos.apply for coordinated changes and retain the original inventory order. For an in-game check add one design, switch outfits, visit the parlour, reload and verify that the design can still be removed.

## Independent hair colour

The strand preset database has 483 distinct named keys. Require the exact key and repeated UniqueName to agree, then match the lowercase suffix of a hash-verified groomcolor_s01_hair_ kit in the known hair colour family. This yields 37 exact matches. Counting component names instead would give 47 and mix ingredient shades into the picker. Story dark remains a separate choice. Lucia can also reuse her existing unambiguous colours.

Select one look or all eligible looks. Preserve each hairstyle and its state, other characters and inventory. Test persistence by recolouring one secondary look, equipping it, saving and reloading, then visiting a barber and checking both the base and secondary looks. Preset membership alone cannot establish that the barber retains a change.

## Exact garment states

The character kit metadata contains explicit state arrays for 726 catalogue garments. Of those, 561 have at least one state other than base. The 1,927 distinct pairs include 56 also present in bundled outfits and 1,871 additional pairs. All 52 overlapping exact-item wear pairs agreed. The 115 states include 80 with hash-matched names. An array proves the garment defines the state. Some states depend on another piece, pose or animation.

For the retained character_kits_streamed payload, read block type `f795e8ba` in 88-byte records. The first word is the kit ID. Require matching nonzero count and capacity at offsets 8 and 12. The 64-bit reference at 16 uses the low 20 bits as the one-based block index. The remaining bits are a byte offset. Require target type `37e52277`, 184-byte alignment and enough room for every entry. Read state ID at entry offset 44. Reject inconsistent arrays for the same kit. Join the exact kit first and preserve any state saved by the game.

The early and reference appearances matched seven and 14 known pairs respectively. A modded Chapter 4 checkpoint matched eight. For a persistence check, change one garment state in a spare outfit, equip it from the wardrobe, save and reload, then equip it from a vehicle. Test the same garment with overlapping outerwear separately.

## Complete a reward set

Group the 95 single-player awards with multiple distinct direct garments by their exact piece IDs. Keep only unit grants and reject mixed rewards. This gives 89 different sets. The Wardrobe picker matches 85 sets to inventory, including 55 spanning both characters and 15 exclusive to each. Four military torso groups require separate vest evidence. Compare a save immediately before and after earning a vest to locate its storage before treating it as clothing.

Add only missing eligible pieces for the selected character or both. Preserve equipped outfits and award history. In the early save one set is partial, one is complete and 83 are empty. All 85 are complete in the reference save.

## Award items and saved rows

Of 4,996 garment definitions, 439 occur as direct award items and 4,941 occur in unlock rules. These sets overlap. Check the character inventory for ownership and the outfit for what is worn.

In the single-player award table, read the target ID at `e9806307` inside each direct `c53812ff` item or `d7010b19` unlock entry under `Item.f64f10f4`. Nested items can represent fitted parts. The outer award ID identifies the award itself. In the dataset, search **Award targets** by target ID to find all occurrences.

The unlock flags identify Unlocked (`02589ef2`), Visible (`d86924b3`) and Purchasable (`74e82225`). The fourth flag (`b9549da8`) remains unnamed. These IDs do not establish bit positions in a saved byte. In the early save, 279 of 471 unique garment rows were zero. In the reference save, 9 of 472 were zero. Preserve the difference between absent, zero and nonzero records.

[Style group evidence](../challenges/progression-evidence.md#collectibles) includes six facial-hair definitions beyond watches and magazine styles.

[All topics](../README.md) · [AI file list](index.json)

Keep unlock records separate from equipped clothing.

## Guides and data

- [field-guide.md](../../sections/clothing/field-guide.md)
- [upstream-1.65.md](../../sections/clothing/upstream-1.65.md)
- [22-outfits-tattoos-styles.md](../../22-outfits-tattoos-styles.md)

## Catalogs

- [barber-catalog.json](../../generated/barber-catalog.json)
- [charlooks-catalog.json](../../generated/charlooks-catalog.json)
- [lookrepair-catalog.json](../../generated/lookrepair-catalog.json)
- [nails-catalog.json](../../generated/nails-catalog.json)
- [barberdata-names.json](../../generated/named/barberdata-names.json)
- [clothing.json](../../generated/named/clothing.json)
- [colourways.json](../../generated/named/colourways.json)
- [hairdata-names.json](../../generated/named/hairdata-names.json)
- [outfit-internal-names.json](../../generated/named/outfit-internal-names.json)
- [outfits.json](../../generated/named/outfits.json)
- [tattoos.json](../../generated/named/tattoos.json)
- [outfiteditor-catalog.json](../../generated/outfiteditor-catalog.json)
- [outfits-catalog.json](../../generated/outfits-catalog.json)
- [removeclothes-catalog.json](../../generated/removeclothes-catalog.json)
- [tattoos-catalog.json](../../generated/tattoos-catalog.json)
- [tattoos-pools.json](../../generated/tattoos-pools.json)
- [tattoos-styles.json](../../generated/tattoos-styles.json)
- [tattoos-tattoos.json](../../generated/tattoos-tattoos.json)
- [tattoos-unnamed.json](../../generated/tattoos-unnamed.json)

## Reference logic

- [wardrobe_fields.py](../../../app/wardrobe_fields.py)
- [body_fields.py](../../../app/body_fields.py)
- [alien_reference.py](../../../app/alien_reference.py)
- [alien_swap.py](../../../app/alien_swap.py)
- [outfit_browser.py](../../../app/outfit_browser.py)
- [outfit_index.py](../../../app/outfit_index.py)
- [npc_pool.py](../../../app/npc_pool.py)
- [style_rewards.py](../../../app/style_rewards.py)
- [watch_rewards.py](../../../app/watch_rewards.py)
- [tryonpieces.py](../../engine/tryonpieces.py)
- [sharecode2.py](../../engine/sharecode2.py)
- [sharecode2_data.py](../../engine/sharecode2_data.py)
- [barber.py](../../engine/barber.py)
- [barberdata.py](../../engine/barberdata.py)
- [charlooks.py](../../engine/charlooks.py)
- [charlookscache.py](../../engine/charlookscache.py)
- [charlooksdata.py](../../engine/charlooksdata.py)
- [charlooksnpc.py](../../engine/charlooksnpc.py)
- [charlooksworn.py](../../engine/charlooksworn.py)
- [gamewardrobeitems.py](../../engine/gamewardrobeitems.py)
- [garmentdata.py](../../engine/garmentdata.py)
- [garmentdrops.py](../../engine/garmentdrops.py)
- [garmentfamilies.py](../../engine/garmentfamilies.py)
- [garmentnames.py](../../engine/garmentnames.py)
- [garmentnames_i18n.py](../../engine/garmentnames_i18n.py)
- [garments.py](../../engine/garments.py)
- [hairdata.py](../../engine/hairdata.py)
- [lookrepair.py](../../engine/lookrepair.py)
- [moddedlooks.py](../../engine/moddedlooks.py)
- [nails.py](../../engine/nails.py)
- [npcgarments.py](../../engine/npcgarments.py)
- [outfitdata.py](../../engine/outfitdata.py)
- [outfiteditor.py](../../engine/outfiteditor.py)
- [outfits.py](../../engine/outfits.py)
- [removeclothes.py](../../engine/removeclothes.py)
- [tattoodata.py](../../engine/tattoodata.py)
- [tattoos.py](../../engine/tattoos.py)
- [wardrobecheck.py](../../engine/wardrobecheck.py)
- [wearstates.py](../../engine/wearstates.py)

## Constants

- [barber__BEARD_COLOUR_WORN.json](../../generated/named/full/barber__BEARD_COLOUR_WORN.json)
- [barber__BEARD_WORN.json](../../generated/named/full/barber__BEARD_WORN.json)
- [barber__DOUBLED.json](../../generated/named/full/barber__DOUBLED.json)
- [barber__KINDS.json](../../generated/named/full/barber__KINDS.json)
- [barber__LABEL.json](../../generated/named/full/barber__LABEL.json)
- [barber__NAME_TONES.json](../../generated/named/full/barber__NAME_TONES.json)
- [barber__PLURAL.json](../../generated/named/full/barber__PLURAL.json)
- [barber__SLOT.json](../../generated/named/full/barber__SLOT.json)
- [barber__TONES.json](../../generated/named/full/barber__TONES.json)
- [barber__WHO.json](../../generated/named/full/barber__WHO.json)
- [barberdata__BEARD_COLOURS.json](../../generated/named/full/barberdata__BEARD_COLOURS.json)
- [barberdata__BEARDS.json](../../generated/named/full/barberdata__BEARDS.json)
- [barberdata__COLOURS.json](../../generated/named/full/barberdata__COLOURS.json)
- [barberdata__NAMES.json](../../generated/named/full/barberdata__NAMES.json)
- [barberdata__STYLES.json](../../generated/named/full/barberdata__STYLES.json)
- [charlooks__CACHE_SKIP.json](../../generated/named/full/charlooks__CACHE_SKIP.json)
- [charlooks__GROOMING.json](../../generated/named/full/charlooks__GROOMING.json)
- [charlooks__GROUP.json](../../generated/named/full/charlooks__GROUP.json)
- [charlooks__GROUPS.json](../../generated/named/full/charlooks__GROUPS.json)
- [charlooks__HEAD_ROLES.json](../../generated/named/full/charlooks__HEAD_ROLES.json)
- [charlooks__OWN_LOOK.json](../../generated/named/full/charlooks__OWN_LOOK.json)
- [charlooks__WHO.json](../../generated/named/full/charlooks__WHO.json)
- [charlooks__WORN_ROLES.json](../../generated/named/full/charlooks__WORN_ROLES.json)
- [charlooks__ZONE_ROLES.json](../../generated/named/full/charlooks__ZONE_ROLES.json)
- [charlooksdata__OWN.json](../../generated/named/full/charlooksdata__OWN.json)
- [charlooksdata__PRESETS.json](../../generated/named/full/charlooksdata__PRESETS.json)
- [charlooksdata__ROLES.json](../../generated/named/full/charlooksdata__ROLES.json)
- [charlooksdata__SKIPPED.json](../../generated/named/full/charlooksdata__SKIPPED.json)
- [charlooksnpc__LOOKS.json](../../generated/named/full/charlooksnpc__LOOKS.json)
- [charlooksnpc__ROLES.json](../../generated/named/full/charlooksnpc__ROLES.json)
- [charlooksworn__LOOKS.json](../../generated/named/full/charlooksworn__LOOKS.json)
- [gamewardrobeitems__NOT_OFFERED.json](../../generated/named/full/gamewardrobeitems__NOT_OFFERED.json)
- [garmentdata__FOUND.json](../../generated/named/full/garmentdata__FOUND.json)
- [garmentdata__TYPES.json](../../generated/named/full/garmentdata__TYPES.json)
- [garmentfamilies__FAMILIES.json](../../generated/named/full/garmentfamilies__FAMILIES.json)
- [garmentfamilies__VARIANTS.json](../../generated/named/full/garmentfamilies__VARIANTS.json)
- [garmentnames__ALSO.json](../../generated/named/full/garmentnames__ALSO.json)
- [garmentnames__LABELS.json](../../generated/named/full/garmentnames__LABELS.json)
- [garmentnames_i18n__DESC.json](../../generated/named/full/garmentnames_i18n__DESC.json)
- [garmentnames_i18n__ITEMS.json](../../generated/named/full/garmentnames_i18n__ITEMS.json)
- [garmentnames_i18n__LANGS.json](../../generated/named/full/garmentnames_i18n__LANGS.json)
- [garmentnames_i18n__OWN.json](../../generated/named/full/garmentnames_i18n__OWN.json)
- [garmentnames_i18n__TEXT.json](../../generated/named/full/garmentnames_i18n__TEXT.json)
- [garments__BODY_WHO.json](../../generated/named/full/garments__BODY_WHO.json)
- [garments__CATEGORIES.json](../../generated/named/full/garments__CATEGORIES.json)
- [garments__EVIDENCE.json](../../generated/named/full/garments__EVIDENCE.json)
- [garments__TYPE_RULES.json](../../generated/named/full/garments__TYPE_RULES.json)
- [hairdata__NAMES.json](../../generated/named/full/hairdata__NAMES.json)
- [moddedlooks__COMBOS.json](../../generated/named/full/moddedlooks__COMBOS.json)
- [nails__KINDS.json](../../generated/named/full/nails__KINDS.json)
- [nails__LABEL.json](../../generated/named/full/nails__LABEL.json)
- [nails__WHO.json](../../generated/named/full/nails__WHO.json)
- [npcgarments__COUNTS.json](../../generated/named/full/npcgarments__COUNTS.json)
- [npcgarments__PEOPLE.json](../../generated/named/full/npcgarments__PEOPLE.json)
- [npcgarments__SAME_MODEL.json](../../generated/named/full/npcgarments__SAME_MODEL.json)
- [npcgarments__SWAPPED_LOOKS.json](../../generated/named/full/npcgarments__SWAPPED_LOOKS.json)
- [npcgarments__WORN_BY.json](../../generated/named/full/npcgarments__WORN_BY.json)
- [outfitdata__NAMES.json](../../generated/named/full/outfitdata__NAMES.json)
- [outfitdata__OUTFIT_SLOTS.json](../../generated/named/full/outfitdata__OUTFIT_SLOTS.json)
- [outfitdata__SHOWN_LABELS.json](../../generated/named/full/outfitdata__SHOWN_LABELS.json)
- [outfitdata__SLOTS.json](../../generated/named/full/outfitdata__SLOTS.json)
- [outfitdata__TYPES.json](../../generated/named/full/outfitdata__TYPES.json)
- [outfiteditor__ACK_CODES.json](../../generated/named/full/outfiteditor__ACK_CODES.json)
- [outfiteditor__ALLOWED_CODES.json](../../generated/named/full/outfiteditor__ALLOWED_CODES.json)
- [outfiteditor__HARD_CODES.json](../../generated/named/full/outfiteditor__HARD_CODES.json)
- [outfiteditor__PS5_SEEN.json](../../generated/named/full/outfiteditor__PS5_SEEN.json)
- [outfiteditor__WHO.json](../../generated/named/full/outfiteditor__WHO.json)
- [outfits__ENTRIES.json](../../generated/named/full/outfits__ENTRIES.json)
- [outfits__RETIRED.json](../../generated/named/full/outfits__RETIRED.json)
- [removeclothes__KEPT_WHY.json](../../generated/named/full/removeclothes__KEPT_WHY.json)
- [tattoodata__POOLS.json](../../generated/named/full/tattoodata__POOLS.json)
- [tattoodata__TATTOOS.json](../../generated/named/full/tattoodata__TATTOOS.json)
- [tattoodata__UNNAMED.json](../../generated/named/full/tattoodata__UNNAMED.json)
- [tattoos__LOOK_RECORDS.json](../../generated/named/full/tattoos__LOOK_RECORDS.json)
- [tattoos__WHO.json](../../generated/named/full/tattoos__WHO.json)
- [wearstates__GAME.json](../../generated/named/full/wearstates__GAME.json)

## Editor update · 21 December 2026

Compare styles groups named garments within the same character, category and slot. The 4,798 display labels match the existing full names exactly or up to the technical suffix. Each tick still edits one item. NPC pieces can also be found by model. The 54 compiled references match item, pack, gender and drawable. Fitting a piece to an outfit uses the existing outfit operation. Check clipping and persistence on console.

## Additional references

- [clothing-display-names.json](clothing-display-names.json)
- [kit-drawable-evidence.tsv](kit-drawable-evidence.tsv)
- [npc-drawables.tsv](npc-drawables.tsv)
- [wardrobe-npc-references.json](wardrobe-npc-references.json)

## Clothing ownership review

Choose **Give clothing in bulk** for Lucia, Jason or both. Add missing clothing across the catalogue, use the current category and filter, or pick individual styles. Review skipped items and add the selection to your changes. Apply once.

Mission clothing and luxury watches have separate opt-ins because they can affect progress. Extra database items require an individual selection, one per batch. Changing ownership keeps current and saved outfits intact. More owned pieces can make additional styling options available.

The four-save audit counted 2,489 entries in 14 categories for Lucia and 2,339 in 15 for Jason. Owned counts were 0/42, 2,437/2,334 (release v1.0.2), 179/171 and 1,106/1,345 respectively. Counts include experimental entries. The early save gained 4,054 garments across both owners. A second save gained 1,963 while retaining all 20 filled outfits. Jason’s fifth outfit gained choices for two pieces. Both exports reopened, and Undo restored the original bytes. Console persistence remains untested.

Bulk additions use owner-specific inventory space and preserve pending edits. Only the matching garment unlocks may rise with these additions. Worn items without verified inventory rows, ambiguous ownership and pending body changes require separate review.

## Copy saved outfits between slots

In Saved outfits, open the destination menu and choose Copy from another slot for the same character. Check the name and piece count before Apply changes. Discard copy cancels just that edit. On phones, outfit actions and worn layer choices now have their own rows.

Direct copies use the applied source label, flag and ordered piece/state pairs. A source must be a filled, identified slot. Worn or unknown slots, conflicting drafts, removed items, stale revisions and invalid combinations are rejected. Pieces-only imports can reuse a matching state from the character’s saved outfits when it is missing from the picker. They still use the strict writer and do not transfer the source label and flag.

On the test fixture, Lucia's slot 5 Jumpsuit copied into slot 1 with all five pairs, including the Gold Large Hoop Earrings. Verified an additional nonzero flag on slot 10. Only the destination record changed. Export, source preservation and Undo passed. Verify clothing appearance and persistence after an in-game reload.
