# Reading ownership

1. Read DiscoverableMemory type 5 for Progress. A discovery flag does not identify a character.
2. Find the kit in menu.tsv. Match the parent weapon and slot in that character's inventory. Check every parent copy. A matching inactive kit can be owned.
3. Check the shared unlock separately. Read the corresponding ID and packed state at the same index. States 14 and 15 both have the unlock bits. Preserve unrelated bits and the active selection.
4. For missing variants, check the base, award and character separately. A difference between Lucia and Jason can reflect purchases. Never mirror the whole inventory. Preserve the final required kit.
5. Check ammo separately. The reported blue ammo has no verified causal link to the variant change. See [the internal Sticky Bomb kit observations](kit-observations.md).
6. The 130 **Kit collected** checkboxes read the Total owner's Boolean `kitcollected` stat with the exact weapon kit qualifier. This is separate from Marked new, both inventories and the `kitscollected` counter. The shared sample has 30 weapon flags set and a weapon counter of 130. Do not copy one into the other. See [vehicle kit records](../vehicles/field-guide.md) for the other 303 qualifiers.

The menu contains 53 guns, 9 melee weapons, 4 explosives and 130 variants. The extra 32 compendium records are listed separately. A parent label is blank where the discovery catalog provides none. Inventory matches and successful rebuilds do not establish in-game equipability.
