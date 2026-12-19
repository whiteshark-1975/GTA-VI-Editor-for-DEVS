# Variant ownership · 17 December 2026

The editor matches 130 menu variants. 129 have a direct inventory recipe in
`items.VARIANTS`. The table below records additional observed parent links.
Counts are unique saves per character, deduplicated by SHA-256 across 55
decrypted session files (48 distinct saves). These are local snapshots,
including edited saves. Counts do not represent independent players.

| Variant | Inventory ID | Parent | Slot | Lucia | Jason |
|---|---|---|---|---:|---:|
| Candy Suxxx Bat | 6267136c | 29e48687 | 89cbc678 | 37 | 37 |
| Bae-Luxe's Bat | 65761b58 | a856495a | 733bbff2 | 39 | 39 |
| Bae-Luxe's Bat | 65761b58 | 29e48687 | 89cbc678 | 26 | 0 |
| Buntosaurus Bat | db02c2bc | a856495a | 733bbff2 | 29 | 29 |

Candy Suxxx matches the compendium and inventory directly. Do not reassign
the unnamed kit fa12e791. Bae-Luxe's alternate parent was observed only for
Lucia. The primary recipe remains the aluminum bat.

`demo/variant_fields.py` reads each character separately. Discovery is independent.
Removing a variant clears all its copies for that character, including a
uniquely matched single award when present. A remaining standard selection
or another retained variant replaces the active one. Removing the last
variant from any copy is blocked. On the root SARC0001 this protects
Jason's second baseball bat. A missing base can be added only with a
catalog recipe. Rebuild and reparse checks do not prove in-game behavior.

## Extra kit outside the menu

All 130 named compendium IDs match the 130 editor mappings. The additional
ID `fa12e791` has the internal name `weaponkit_thrown_bomb_001` in
the two hash tables in `generated/`. Across 48 distinct saves, one Lucia record
has parent `517ab3f0` and one Jason record has parent `25eae03c`, both in
slot `4542510e`. No display name is confirmed. See the [R7 comparison plan](sections/guns/kit-observations.md).

R9 with the extra entry under Jason's 25eae03c produced no additional visible variant according to the player. The R8 and R9 weapon compendiums and base inventory rows were identical. In-game changes to base item labels or icons remain unverified.
