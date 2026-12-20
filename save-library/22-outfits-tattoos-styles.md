# 22 — Outfits, tattoos, magazine styles

## Outfits / wardrobe

### Saved outfit pieces and states

Read each listed slot for the selected character in section d3f59a5e. Preserve the ordered garment and state pairs, outfit label and flag. Ownership, wearing a piece and including it in a saved outfit are separate facts. The editor previews the proposed list. Export pieces reads the last applied list.

An alternate state must belong to this character and this exact garment in the observed or story outfit data. The engine checks a proposed substitution against the entire saved slot before offering it. Worn and unidentified outfits are protected. A state-only edit uses the strict writer. Adding or replacing a garment can also add clothing to inventory. A shared layer is a warning, since multiple pieces may intentionally occupy one layer.

On the tested SARC0001, Lucia had two alternate choices and Jason three. The military belt offered Default in place of Variant 1. Observed variant means a known saved state with no verified visual name. These choices depend on the input save. In-game appearance still needs confirmation.

| Resource | Role |
|----------|------|
| `generated/garment-labels.json` | **6047** garment hash → label |
| `generated/garment-story-deny.json` | Story-keep (194) + Mud Club shop removable (44) |
| `generated/shop-intros.json` | Shop intro flags (13) |
| `generated/barber-catalog.json` | Barber apply surface + sample live |
| `generated/nails-catalog.json` | Nail designs |
| `generated/magstyleunlocks-catalog.json` | Magazine style unlocks |
| `notes/outfit-pickups-apply.md` | Clothing pickup unlocks / sources |
| Engine `outfits`, `outfiteditor`, `items`, `barber`, `tattoos`, `removeclothes` | Apply paths |

Inventory section: `d3f59a5e`. The wardrobe row and the unlock state are different records ([05](05-hard-won.md)). `weaponunlocks` turns an owned garment that is already listed at 0 into 15, and leaves an unlisted garment unlisted. It does not insert the id. State 15 still has the new bit; 14 is the seen state.

`UnlocksMarkedNew` (`0x3d41a182`) is the clothing new-badge list. It is not the weapon-cosmetic diamond.

## Tattoos

| File | Contents |
|------|----------|
| `generated/tattoos-tattoos.json` | **772** tattoo entries |
| `generated/tattoos-pools.json` | pools |
| `generated/tattoos-styles.json` | styles |
| `generated/tattoos-unnamed.json` | unnamed — hash ID queue |

Checklist / unknowns: `notes/tattoo-to-be-checked.md` 
Helpers: `tools/edit_workspace/_unlock_mag_tattoos.py`, `_fix_tat_buyables.py`, `_restore_tat_checklist.py`

## Magazine styles (salon)

`collectibles2` MAGSTYLES (39) + experimental mag style unlock/back repairs. 
`magstyleunlocks.py`, `_unlock_all_styles.py`, `_unlock_mag_facials.py`

### Jason facial hair, Lumberjack

The scan key `0xddc7ab2b` reproduces as JOAAT of `uniquelookfacialhairstylemustachemale004`. The associated barber item is `0x699ad875` (`groomset_s01_face_mr1_032`). In one incremental comparison, exactly one UniqueCollectibles entry changed from (0, 0) to (scan time, 5) and exactly one unlock changed from 0 to 15. Both persisted across 13 later saves. The iFred Purple card was a separate InfiniteCollectibles pickup 100 seconds after the scan. No separate reading collectible changed. The title of the printed magazine is unknown.

### Lucia makeup, Diamond Adorned Pink Cat Eye

Run 12 compared SARC0013 in 20261219-090010 and 20261219-104403. The only changed UniqueCollectibles entry was `0x1b29ab11` (`uniquelookmakeup003`), from (0, 0) to (1797673068, 5). The only changed unlock was `0x23a9fb35` (`cosmetic_mpr_gen_facefull_00030`), from 0 to 15. The player reported a pink cat eye magazine on an accidental house visit. The catalog identifies the cosmetic as Diamond Adorned Pink Cat Eye. The printed magazine title remains unknown. Malena (Red) was a separate card pickup 39 seconds later.

## Hash ID

Many tattoo award hashes are labeled `tattoo_award_collectible_*` / Unknown — queue for identification like Unique pool.

## Changing the order of a saved outfit

Under Wardrobe → Saved outfits → Edit pieces, use Earlier or Later to move a garment together with its style. The position badge shows its place in the proposed order. Saved position lets you compare the two lists. The pending summary names added, removed and restyled pieces. Search and category filters stay with the selected character and slot until cleared.

For a pure reorder, the existing pairs must match exactly as a multiset and the owner, slot, label and flag must still agree. Validate the existing outfit and proposed list, rewrite only the selected outfit record and verify the section after rebuilding. Do not reconcile missing clothing ownership during reordering. A reorder combined with new or substituted garments uses the replacement path and can add missing items.

The list order is verified in exported data. A different visual stacking order in the game is unconfirmed.
