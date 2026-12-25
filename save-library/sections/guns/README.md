# Weapons, variants and ammo

## Nested mission loadout reference

LO_BIL_CONFR_GIORGIO_BASE uses LO_MISSION_DEFAULT_PISTOL_NO_EQUIP (34c4b39f) inside WeaponPreset with zero ammo. The named loadout lists WEAPONPRESET_PISTOL_POLYMER_STANDARD (25df60b3), a typed Klose K17 preset. Runtime expansion of the nested name is unverified. Keep it separate from loadouts that reference an actual preset directly. The five other unresolved IDs and names appear only in loadouts.meta among retained metadata. No corresponding definition is available.

## Weapon locations and component evidence

30 item nodes reference 28 actual gun specifications across 24 named shop labels. These associations appear with scene position records. They do not prove that the weapon is for sale, fitted or unlocked. The other 85 weapon references are state identifiers.

The additional 45 components comprise 41 decorations, three mods and one kit. Across 43 distinct snapshots, 33 only appear as zero-valued unlock records and twelve have no unlock record. None was found fitted. Preserve the underlying byte until an active value establishes its mask. Do not copy the mask of a different part. The dataset includes group and slot comparisons for follow-up.

## Weapon slot evidence and outstanding part IDs

All 619 observed pairs of specification and runtime slot map to one inventory slot each. The same mapping gives 45 catalogue items a candidate destination. These 45 have no item representation in the current engine. A slot alone does not establish an ownership record, capacity, part dependencies or a valid equip operation. Capture an acquired and fitted example before adding writes.

## Typed weapon specifications and part sets

The retained OpenSix weaponinfo files contain 112 primary definitions and 168 specifications. The 96 recognized editor specifications are a subset. The primary type is 454c2e3b and the specification type is bc92474a. Field 43ab621f lists component references. Preset field 8be4f909 lists individual items. The direct specification field replaces proximity as evidence for matching references. Of 1,081 links, 268 agree with previous adjacent pairs and 813 extend the table. Five reference definitions remain missing. One further reference names a nested loadout.

Across 2,055 references, 1,584 match the default kit, engine slot and item compatibility. The pre-import editor had 1,088 of those. The additional 496 include 495 attachments and one finish across 44 guns. Exclude 252 absent engine entries, 192 other item types, 23 slot or ownership disagreements and four default kit differences. A declared part is not necessarily owned or currently selectable.

The 209 new distinct preset sets contain only listed parts. Do not remove unlisted slots or infer a variant grant. Keep current owner, copy, capacity, stale and appearance checks. The 121 source damage profiles have no verified direct association with current saved tuning.

## Additional standard-kit fitting evidence

Compared 19 original files with six additional distinct saves. Of 329 extra modification combinations, seven were absent from the fitting catalogue. Six make a difference to the editor. Each line identifies the weapon, kit, slot and item in order.

```text
58a6daa2/c8a93ddc/548c62f1/a789560f
b371b958/5c7b1989/eb26e538/e6f7af55
b371b958/5c7b1989/f208c2f0/0b99700f
b371b958/5c7b1989/f208c2f0/d4bd8258
b371b958/5c7b1989/f208c2f0/f019b910
d20c3144/6b9f99fb/2dfe0234/57890374
```

Only the Klose K17 MCD Deever Tech Suppressor also has independent game-tagged shop evidence. The VF-G1 Aftermath Suppressor and three optics and the AdB FRA Brighthour Tactical remain existing-inventory options. Do not copy entire modified builds as factory settings.

The Duke 556 accessory 298d4e30/ca5732be/908fd4ae/77d431b1 produces no additional selectable field in these files. Of 149 new decoration combinations, 68 additional standard single-slot examples do not add a complete finish choice. Compare the same kit before and after a single attachment or finish change, preserving other fitted parts.

## Extra melee inventory

A scan of 25 distinct saves found 17 weapon rows outside the ordinary catalogue across two files. All 17 belong to the relevant character's weapon container in list 3. Count them separately from compendium discovery and variants.

| Item | Spec | Observed slot |
| --- | --- | --- |
| Golf club, putter | 1d1eabbb | 7a78c04d |
| Golf club, iron | 2b14d923 | 7a78c04d |
| Claw hammer | 3bb4edf6 | 7a78c04d |
| Wrench 04b | 535741a4 | 7a78c04d |
| Fillet knife | 1f1a340c | Lucia 1d2757a5, Jason 7a78c04d |
| Vegetable knife | 8a545ec9 | 1d2757a5 |
| Chef's knife | 98e79c22 | 1d2757a5 |

One modified file contains all seven for both characters. A second contains all three knives for Lucia. Only the knives have game-sourced recipes in the engine. Preserve existing copies even when their slots differ. To test gameplay availability, equip each on a disposable save, switch character, save and reload, then check both inventories. A physical row alone cannot establish equip behavior.

## Standard component sets

The populated slot defaults in the item template table give two independent paths to a standard component. One starts with the weapon and follows its child kit. The other starts at the kit itself. For 46 weapons, both lists and the engine agree on all 356 slot and item pairs. Use this exact intersection to offer standard fittings on a selected copy. Preserve optional parts outside these slots and the active variant. A custom build can legitimately differ from its defaults.

Of the remaining eight kits with default parts, two belong to the flashlight and fishing rod. The Morgan has a direct kit template only. Both hunter sniper versions differ between paths. The advanced version even has two different bolt choices. The military burst pistol, advanced marksman rifle and heavy GPMG differ from the engine list. Keep the existing manual choices for those guns. For each disagreement, capture a first purchase before fitting anything and compare its standard children with both template paths.

Shop materials must use the exact weapon, kit and material slots. A paired tint and finish form one operation. The six common colour bundles contain 75 decoration entries without weapon-specific slot assignments. A colour name alone cannot establish compatibility across guns. Compare a purchase of the same colourway on two standard kits to check material coverage before offering an entire colourway.

## Gun shop builds

Match the shop item to its /77378909 template, then follow the weapon, standard kit and part slots in that order. All 62 shop builds have different slot and item combinations across 41 standard kits. Each part has quantity one and is marked equipped in the template. The 573 modifications and 452 decoration entries use unique slots within each build. The editor adds 34 part choices beyond the existing observations and two earlier award suppressors. Each addition requires the engine to confirm the same gun and slot.

Preview one weapon copy at a time. A finish can affect several materials. Only use a whole finish operation when its pairs agree with the requested slots and it preserves other saved parts. Unsupported parts remain in the preview. Owning a gun with an active variant does not prove that the standard copy can accept every part.

On the reference save, 24 builds already matched at least one copy. With exact material pairs, 11 more builds can be matched completely, up from one. The remaining 27 have at least one unmatched slot. Across the saved copies, unsupported part comparisons fell from 901 to 642. A separate count found 55 builds with edits on at least one copy, including copies of builds already matched elsewhere. All 55 passed isolated preview, export, reparse and Undo. The early save offered four build previews across two weapons. For an unmatched finish, save before and after buying that finish on the same standard kit and compare the affected slots.

## Fitted reward configurations

The award contents table contains 101 nested weapon parts in 15 installations. Group by standard kit and the complete, ordered-by-slot list of slot and item pairs. Seven configurations remain. No installation repeats a slot. Use the award section /94f14fc3/awards explicitly because identifiers can recur in other sections.

| Weapon | Standard kit | Parts per configuration | Occurrences |
| --- | --- | --- | --- |
| Morgan | 0c7ed785 | 5, 6 | 2, 2 |
| Duke 1922 | 3ca840bd | 8 | 3 |
| K17 | 8926a49b | 6 | 4 |
| Girardi ES9 | c4eef685 | 7, 8, 8 | 1, 1, 2 |

Compare equipped children of the selected standard kit by slot and item. Inventory presence alone overcounts spare parts. Preserve any slots outside the recipe. Resolve the owner, weapon instance and kit separately. The reference save gives Lucia two Duke copies with different matches (2/8 and 5/8). The early Jason ES9 already matches all eight parts in one configuration. A match does not establish how the player acquired a gun.

Two suppressor pairs have direct award evidence beyond the observed parts list. Duke 1922 uses f7503ae7 → 91f589df and ES9 uses 386173cc → 42b2465f. Keep these scoped to the listed kit. For an in-game check, equip the standard version of each, inspect the muzzle at a workbench and reload after saving. Check that the selected muzzle persists and other copies retain their previous setup.

## Weapon shop availability

| Award | Weapon | Base kit | Ammo |
|---|---|---|---|
| 7d650c8c | Hauners H-AT 1fef3cbd | ba673de7 | 96a68870 |
| ce1670ce | Deever Tech GLR40 7115d13a | 8a61ac9b | 57bd498f |
| b41de164 | Goodwin LMG 6 f2fb85f4 | a1bf5c2b | 6aa1343f |

Each rule sets the three availability bits. In 19 snapshots the H-AT trio was off in 16 and enabled in three. The other weapons each had an ammo-only example. Machine gun ammunition was absent from 15 unlock lists. Keep an absent row absent. The broader award 08f523cb also sets a story completion flag and has no place in a shop-only edit.

Baseball Bat 29e48687 and Aluminum Bat a856495a have distinct variant rewards. The three reference copies with base flags at 14 had both linked kits at 15. Use the inventory grant separately. To check the shop in game, compare an untouched shop with the weapon, kit and ammo flags enabled on a copy, then purchase the weapon and compare inventory and money.

## Jason’s gun shop coupons

The OpenSix gun shop tutorial award 3242b90b grants one weapon coupon 5c299a4b and one modification coupon ac012f8a with the same recipient selector 5ba5bba2. Award 345b383b targets just the modification coupon. The item templates under /77378909 and /0622eda3/c53812ff match after substituting their item IDs. The generic catalogue slot d7e2d44a means slotid_any. Use the actual observed slotid_coupon 8966f3aa.

Across 19 distinct saves Jason has ten instances of tutorial history in 767f4a33. Nine retain the modification coupon and one has neither coupon. Lucia has neither the tutorial history nor either coupon. C01-008 has no coupon before the shop. C01-009 through C01-014 retain one unequipped modification coupon in Jason’s first list under the character root after the rifle purchase. Preserve the recorded history independently of current possession.

The weapon coupon uses the same layout by inference. To verify, capture the tutorial after the clerk grants the pair and before selecting a weapon if saving is possible. Otherwise inspect prices on a fresh copy with a restored coupon and compare inventory immediately after purchase. Check whether each coupon disappears separately. No price reduction is established by the internal name alone.

## Mission weapon loadouts

The inventory loadout XML contains 569 named sets. Normalize whitespace and case before resolving its 288 distinct weapon references. The weapon-reference table retains 268 preset or recipe pairs and 14 direct specifications covering 84 distinct weapons. The six other entries have no exact resolution. Inspect the missing club, double-barrel, putter and two modded recipes in a matching build's weapon definitions. One apparent weapon field names another loadout. Do not silently substitute a similar item.

To reproduce a pair, read two successive little-endian 32-bit values at the listed offset in the weapon metadata payload. The first is the preset or recipe ID. The second matches one known weapon specification. Require a single matching file and specification. Do not assume a default model from the filename. The bat in Cooties resolves to the metal bat and the pistol to the automatic model.

The 24 explicitly named Jason and Lucia sets contain 80 entries. All 28 distinct references resolve to 18 base specifications. Thirteen sets have mission code prefixes matching eight indexed titles. Keep raid and finale labels separate where the exact title is missing. Multiple entries can use one base. A scene's ammunition, selected hand, infinite ammo and attachment choices do not establish persistent inventory state. Compare before entering the scene, during a saveable checkpoint and after leaving to prove which changes persist.

## Variant awards and shop sources

For each of 130 kit IDs there is exactly one single-player award whose distinct direct items are the kit and its correct base weapon. Repeated entries in a definition do not prescribe how many times the award was earned. Validate both item IDs before using a recipe. The 66 engine-linked recipes agree with the catalogue. The other 64 have separate history. Of those, 28 have no unlock entries in that particular award, 29 reference ammunition as well as the base and kit, five reference only the base and kit and two include edition progression. Neither an award ID nor an ammunition rule proves which mission was played.

For the 28 shop-exclusive variants, the item quote under `11f28028` agrees with the award quote under `074b0bf3`. Require exactly one quote and one `currency_cash` amount per side. The item text of type 1807008700 identifies 24 stores. Prices range from $1,160 to $5,930 and total $79,010 for one of each. Use the quotes as reference amounts. They do not prove a specific player paid that price.

Award IDs and counts are paired arrays within each character inventory. Never flatten repeated counts. In the reference save Lucia owns all 64 independent kits and has 39 single counts, 11 double counts and 14 without an award entry. Jason has 48 single counts, four double counts and 12 without an entry. Inventory alone cannot establish entitlement, purchase or world pickup. For a gameplay comparison, save immediately before buying one shop variant and again after buying it. Compare each owner's history, equipped kit, ammo, shop state and cash.

## Variant collection

All 130 variant identities occur in both direct award item entries and unlock rules. These are configuration links. The saved **Kit collected** field is an independent shared boolean, separate from a character’s physical kit, fitted parts, award handling and compendium discovery.

Use the existing checked `kit_collected` writer for each distinct path. When combining edits, leave an already staged value alone. Never infer the collection state from a grant or manufacture a stat from the item catalogue.

[All topics](../README.md) · [AI file list](index.json)

Read menu.tsv for the Progress list. Variant rows include the parent and slot. The discovery flag, shared unlock, character inventory and equipped kit are four separate checks. Check duplicate parent rows and preserve the active kit. The 228 discovery records include additional entries outside the 196 menu rows.

## Guides and data

- [menu.tsv](../../sections/guns/menu.tsv)
- [additional.tsv](../../sections/guns/additional.tsv)
- [ownership.md](../../sections/guns/ownership.md)
- [kit-observations.md](../../sections/guns/kit-observations.md)
- [VARIANT-OWNERSHIP.md](../../VARIANT-OWNERSHIP.md)
- [ISLAND-POACHER-SARC0001.md](../../ISLAND-POACHER-SARC0001.md)
- [13-weapons-discovery.md](../../13-weapons-discovery.md)
- [weapons-fields.tsv](../../sections/guns/weapons-fields.tsv)

## Catalogs

- [progress-counts.json](../../sections/guns/progress-counts.json)
- [range-rewards.json](../../generated/range-rewards.json)
- [guns.json](../../generated/named/guns.json)
- [gunvariants-recipes.json](../../generated/named/gunvariants-recipes.json)
- [gun-recipes.json](../../generated/named/gun-recipes.json)
- [ammo-catalog.json](../../generated/ammo-catalog.json)
- [gundata-catalog.json](../../generated/gundata-catalog.json)
- [gungear-catalog.json](../../generated/gungear-catalog.json)
- [guns-catalog.json](../../generated/guns-catalog.json)
- [gamekits-labels.json](../../generated/named/gamekits-labels.json)
- [gamekits-recipes.json](../../generated/named/gamekits-recipes.json)
- [ref-weapons.json](../../generated/ref-weapons.json)
- [weapon-cosmetics-pins.json](../../generated/weapon-cosmetics-pins.json)
- [weapontypes-catalog.json](../../generated/weapontypes-catalog.json)
- [weapontypes-kits.json](../../generated/weapontypes-kits.json)
- [weapontypes-weapons.json](../../generated/weapontypes-weapons.json)
- [weaponunlocks-catalog.json](../../generated/weaponunlocks-catalog.json)

## Reference logic

- [variant_fields.py](../../../app/variant_fields.py)
- [gun_finish_catalog.py](../../../app/gun_finish_catalog.py)
- [gun_labels.py](../../../app/gun_labels.py)
- [gun_setup_catalog.py](../../../app/gun_setup_catalog.py)
- [gun_setups.py](../../../app/gun_setups.py)
- [k17_appearance.py](../../../app/k17_appearance.py)
- [weapon_records.py](../../../app/weapon_records.py)
- [ammo.py](../../engine/ammo.py)
- [guns.py](../../engine/guns.py)
- [gungear.py](../../engine/gungear.py)
- [gundata.py](../../engine/gundata.py)
- [gunvariants.py](../../engine/gunvariants.py)
- [weaponawards.py](../../engine/weaponawards.py)
- [weapontypes.py](../../engine/weapontypes.py)
- [weaponunlocks.py](../../engine/weaponunlocks.py)
- [gamekits.py](../../engine/gamekits.py)

## Constants

- [ammo__SPECIAL.json](../../generated/named/full/ammo__SPECIAL.json)
- [gamekits__FINISH_ONLY_BEFORE.json](../../generated/named/full/gamekits__FINISH_ONLY_BEFORE.json)
- [gamekits__HASHES.json](../../generated/named/full/gamekits__HASHES.json)
- [gamekits__LABELS.json](../../generated/named/full/gamekits__LABELS.json)
- [gamekits__NEW_155.json](../../generated/named/full/gamekits__NEW_155.json)
- [gamekits__RECIPES.json](../../generated/named/full/gamekits__RECIPES.json)
- [gundata__EVIDENCE.json](../../generated/named/full/gundata__EVIDENCE.json)
- [gundata__EXPERIMENTAL_RECIPES.json](../../generated/named/full/gundata__EXPERIMENTAL_RECIPES.json)
- [gundata__JASON.json](../../generated/named/full/gundata__JASON.json)
- [gundata__LUCIA.json](../../generated/named/full/gundata__LUCIA.json)
- [gundata__NOT_OFFERED.json](../../generated/named/full/gundata__NOT_OFFERED.json)
- [gundata__RECIPES.json](../../generated/named/full/gundata__RECIPES.json)
- [gundata__THROWN.json](../../generated/named/full/gundata__THROWN.json)
- [gundata__THROWN_155.json](../../generated/named/full/gundata__THROWN_155.json)
- [gundata__THROWN_COLUMNS.json](../../generated/named/full/gundata__THROWN_COLUMNS.json)
- [guns__CHARACTERS.json](../../generated/named/full/guns__CHARACTERS.json)
- [guns__EXTRA_KEYS.json](../../generated/named/full/guns__EXTRA_KEYS.json)
- [guns__INVENTORY_ID.json](../../generated/named/full/guns__INVENTORY_ID.json)
- [guns__OTHER.json](../../generated/named/full/guns__OTHER.json)
- [guns__PS5_TESTED.json](../../generated/named/full/guns__PS5_TESTED.json)
- [guns__STANDOUT_WAYS.json](../../generated/named/full/guns__STANDOUT_WAYS.json)
- [gunvariants__EXTRA_MODS.json](../../generated/named/full/gunvariants__EXTRA_MODS.json)
- [gunvariants__KIT_SLOT.json](../../generated/named/full/gunvariants__KIT_SLOT.json)
- [gunvariants__NAMED_VARIANTS.json](../../generated/named/full/gunvariants__NAMED_VARIANTS.json)
- [gunvariants__RECIPES.json](../../generated/named/full/gunvariants__RECIPES.json)
- [gunvariants__VARIANTS.json](../../generated/named/full/gunvariants__VARIANTS.json)
- [weaponawards__AWARDS.json](../../generated/named/full/weaponawards__AWARDS.json)
- [weapontypes__KITS.json](../../generated/named/full/weapontypes__KITS.json)
- [weapontypes__TYPES.json](../../generated/named/full/weapontypes__TYPES.json)
- [weapontypes__WEAPONS.json](../../generated/named/full/weapontypes__WEAPONS.json)

## Editor update · 21 December 2026

The build reference links visual designs to weapon specifications. Match a finish across parts stages the chosen common finish using each channel’s own recipe IDs. Only listed compatible parts change. Variant and wrap grants stay separate. Polished Gold on two pistol channels passed export, reopen and Undo.

## Additional references

- [build-coverage.tsv](build-coverage.tsv)
- [build-parts.tsv](build-parts.tsv)
- [gun-build-reference.json](gun-build-reference.json)
- [open.tsv](open.tsv)
- [weapon-builds.tsv](weapon-builds.tsv)

## Character grants and compendium changes

The four Weapons lists contain 57 guns, 20 melee entries, four explosives and 130 variants. These include 15 additional records outside the 196 menu entries. Do not use the expanded row count as a completion target.

Base grants require an inventory recipe, the character's current inventory revision and an absent weapon. A throwable with existing ammo but no weapon row needs separate verification. If a variant supplies a missing parent, create that parent once. Preserve existing rows, customizations, attached kits and award links. A base grant alone keeps compendium progress separate. A missing discovery uses its own counter rules.

On the early test save the browser applied 144 base and 246 variant grants in one transaction for both characters. A separate discovery test added 198 records. Both restored the source bytes on Undo. These are counts of edits on that save, including extended records. The public v1.0.2 file has all 260 variant ownership records. One required kit has no independent removal action.

Use the saved weapon identity for the three similarly named shovel entries. The editor checks 209 images across 211 rows. No exact image is assigned to Pipe Wrench or Candy Suxxx Bat. The four inspected saves had 9, 403, 163 and 336 gun kit records respectively, all with a matched setup thumbnail.

## Give the Arras Flasher and Machete to either character

Give the Arras Flasher or Machete to Jason, Lucia or both. In Bulk weapon progress, expand a skip reason to see the affected weapons and characters. Discovery stays separate. The Pipe Wrench and Candy Suxxx Bat use labelled illustrations alongside 209 verified images.

Arras Flasher (cecd88ab) and Machete (ed6e6008) use the engine's experimental inventory writer. Verify the specification against the requested character and item, keep only the inventory section, then verify every requested copy. Export and Undo passed on file copies. In-game use still needs checking.

The early fixture offered 191 additions for Jason and 199 for Lucia. Fourteen were already owned. Five ordinary entries per character still need evidence for creation (Baseball Bat, Golf Club, Hammer, Pipe Wrench and Switchblade). A bare Baseball Bat leaves Candy Suxxx ownership unresolved. Capture before and after the first bat and first Candy kit. Jason's Klose K17 is in an unowned slot on this save. To verify the six related variants, compare that same inventory before and after acquiring an owned copy and its first variant.
