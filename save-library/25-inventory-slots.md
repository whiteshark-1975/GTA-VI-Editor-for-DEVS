# 25 — Inventory slots & section

## Section

| Hash | Constant |
|------|----------|
| `d3f59a5e` | `money.SEC_INV` |

Largest section on typical maxed saves (~590 KB text). Holds characters, weapons, kits, pocket collectibles, wardrobe, ammo, currencies, etc.

## Slot name list

`generated/inventory-slot-names.json` — **554** `slotid_*` strings from engine `itemnames.SLOT_NAMES`.

Important examples:

| Slot | Use |
|------|-----|
| `slotid_pocket` | Collectible cards, consumables style pickups |
| `slotid_wardrobe` | Clothing under wardrobe container |
| weapon kit slots (e.g. `da649db4` for Furry kit catalog `s`) | Under gun rows |

## Related catalogs

| File | Role |
|------|------|
| `generated/ammo-catalog.json` | Ammo apply |
| `generated/consumables-catalog.json` | Consumables |
| `generated/weaponunlocks-catalog.json` | Unlock state lists |
| `generated/phonecontacts-catalog.json` | Phone contacts section |

## Safe edits

| Task | Module |
|------|--------|
| Add/remove guns & kits | `guns`, `gungear` |
| Card pocket give/drop | `collectibles2` / `items.add_pocket_rows` |
| Garments | `items`, `outfits`, `barber` |
| Variant unlock state | `weaponunlocks` — rewrites a state that is already listed. It does not create the entry. [05](05-hard-won.md) |

**Do not** hand-splice inventory JSON. Verify with `guns._view` / `items.read` after applies.

## Item limit

~4095 soft limit (`money.ITEM_LIMIT`). Oversized inventories (Lucia 4k+) can behave oddly; prefer removing junk before mass injects.
