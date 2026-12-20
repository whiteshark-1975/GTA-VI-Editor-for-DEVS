# 13 — Weapons (DiscoverableMemory + kits)

## Weapon controls and photos

The photo checkbox reflects discovery. Personal inventory, current fitting, attachment purchases and weapon history are separate records. Gun setup opens each owner's available Shop, Fitted parts and Appearance sections. Changing a fitting does not automatically discard an owned part. Fixed variants may have no independent appearance controls. Filtering must keep a weapon's open setup and history with the same record.

The photo index uses exact normalized titles and keeps prior verified entries when a partial catalogue is scanned. Multiple candidate files must agree before the index chooses one. The local catalogue has 129 variant photos for 130 menu entries. Candy Suxxx Bat still needs a verified image.

## Additional weapon history · 20 December 2026

The reference save contains 140 editable Stats records for six weapon specifications outside the selectable compendium. The labels describe the specifications. They do not establish that the weapon is available to equip.

| Editor location | Record | Fields |
|---|---|---:|
| Weapons → Guns | Buzzard mounted weapon | 23 |
| Weapons → Explosives | Thrown item, Proximity Mine | 24 each |
| Activities → Games | Arcade pistol, assault rifle and shotgun | 23 each |

Use the [weapon history registry](../app/weapon_records.py) for exact qualifiers, field types and owner checks. Read only the fields actually present. Story, Jason and Lucia use distinct entries. The possession flag here records history only. Preserve inventory, discoveries, cabinet scores and completion counts. The existing sum check for kills and held time applies when the saved total equals the two player values. Honor explicit overrides. Keep int64 values as decimal strings through the browser. Farthest kill and spending scales still require in-game confirmation.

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

## Weapon-slot cosmetics and finish search

Weapons → Guns → Weapon-slot cosmetics reads the Total owner's cosmetics record for each weaponslot qualifier. The sample stores Unarmed 0, Melee 8, Thrown 8, Longarm 50 and Shortarm 25. Each value is an unsigned byte from 0 to 255. Its visual meaning is unknown. A slot byte edit leaves the weapon kits, inventory and shop trackers alone. See [weapon fields](sections/guns/weapons-fields.tsv).

For an equipped gun, open Gun setup and choose Appearance under the relevant player. Filter finish choices by part, colour or wrap. Search keeps the selected options and never stages an edit. Existing kit restrictions still apply.
