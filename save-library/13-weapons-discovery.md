# 13 — Weapons (DiscoverableMemory + kits)

## DiscoverableMemory weapons

- Type **5**
- Typical flag **`1`**
- Checklist “standard issue” wants **50**; `studied.weapons` can be higher with kits

**Hash list:** `generated/ref-weapons.json` (228, all labeled) 
**Prose:** `notes/reference/weapons.md`

Five hashes that had a blank label now have the name from their internal string:

| Hash | Name |
|------|------|
| `673fe88a` | Golf Club |
| `dfd9e0ba` | Hammer |
| `e107d85a` | Pipe Wrench |
| `f575ff13` | Switchblade |
| `b6bbbe49` | Proximity Mine |

## Unique / standout kits (inventory)

Full game catalogue names live in engine `itemcatalog` / `gamenames.ITEMS` / `weapontypes`.

Notable examples:

| Kit hash | Name | Gun | Notes |
|----------|------|-----|-------|
| `879291fc` | Furry DW-9 | `42a2194a` Schlamm DW-9 | No Paws Clause reward; remove via `gungear.apply` |
| `039f5507` | Raven wrap | — | Griffin Hook clear → shop; `weapon-cosmetics-pins.json` |
| wood finishes | Dark, Extra Dark, Light, Natural, Red | slot `8cf182e6` | 30 shop finishes, six versions of each color. The item database does not name Birch, Maple, or Walnut. The editor files 10 of them on this slot |

### Remove a kit (gungear)

```python
gungear.apply(b, {"remove": [
 {"owner": "lucia", "gun": "42a2194a", "item": "879291fc"},
 {"owner": "lucia", "gun": "42a2194a#2", "item": "879291fc"}, # 2nd gun row if any
 {"owner": "jason", "gun": "42a2194a", "item": "879291fc"},
]})
```

Calls `weaponunlocks.after_removal` → owned state **15 → 0** when nobody holds the kit.

### Unlock state (the cosmetic’s child record)

The inventory row and the tooltip are different records. See [05](05-hard-won.md).

- Lists: `UnlockItemHashArray` `$0xc17a88eb` and `UnlockItemPackedDataArray` `$0xd681b464`, blocks `6df5d2cf` and `7f587594`. One state per id for the whole save.
- **15** = new, visible, unlocked, purchasable. **14** = the same with the new bit off. The shop drops 15 → 14 when the swatch is looked at, and only if that id already has an entry.
- `weaponunlocks.apply` raises an existing state (`state | 15` for a variant kit, `0 → 15` for a garment). It does not insert an id. A finish added by hand with no entry keeps the new diamond, because the visit has nothing to rewrite.
- Give-all leaves listed finishes at 15. Wood versions the editor never filed have no entry at all.
- A variant kit at 0 is in Progress and will not equip until the state is 15. `after_removal` puts a kit nobody holds back from 15 to 0.
- Most parts are not in these lists. Metal finishes are in neither list. An entry is for a cosmetic the lists already use, not for every attachment.

## Data

- [Progress weapon menu](sections/guns/menu.tsv) and [ownership rules](sections/guns/ownership.md)
- Engine: `guns.py`, `gungear.py`, `weaponunlocks.py`, `rangerewards.py`
