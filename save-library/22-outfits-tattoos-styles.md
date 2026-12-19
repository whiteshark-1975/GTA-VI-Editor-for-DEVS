# 22 — Outfits, tattoos, magazine styles

## Outfits / wardrobe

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
