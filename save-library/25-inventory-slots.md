# 25 — Inventory slots & section

## Equipment progress and usage

[Equipment field identities](sections/inventory/equipment-fields.tsv) lists all 27 controls on the two reference saves. Resolve each by Story owner, base, qualifier and storage type. Missing, duplicate or wrong-type flags are unknown. Validate the original identity and value on Apply.

- 12 Acquired flags describe Progress. The Missing filter and group action use only visible, verified flags. Neither action gives a physical inventory item.
- Nine matching items record Times used (u32). Body armor and Unique equipment have separate use counts. No sum rule is established.
- Binoculars, Flashlight and Headphones each store Time used (int64). Preserve the decimal string exactly. The unit is unverified.
- Unique equipment acquired is a separate unqualified u8. It agreed with the 12 and 3 acquired flags on two snapshots. Those observations alone do not establish how the game synchronizes the counter. Edit it separately when needed.

Browser checks covered 9,007,199,254,740,993 in Headphones, exact Stats changes, export and Undo. Group acquisition on an early copy changed nine flags and preserved the stored count of three. Console persistence remains untested.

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

## Equipment count reconciliation

Equipment displays saved acquisition flags, selected flags and the editable stored count. Match stored count stages the number of selected flags across all 12 items, including rows hidden by Missing or Acquired. It requires the complete set of verified checkboxes and the stored count field. A partial search cannot set the total.

Apply changes commits the draft. Changing flags alone leaves the separate count as saved. Neither action grants physical inventory or changes usage history.
