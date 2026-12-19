# Wardrobe ownership and appearance

## Which record to change

Read Inventory `d3f59a5e` with [the local wardrobe reader](../../../app/wardrobe_fields.py). The lookup key is the character plus the garment ID. In the shared SARC0001, 167 display names occur for both characters. Page number, position and translated name are display aids only. Names can change without changing the saved ID.

| Character | Catalogue choices | Owned in the shared sample | Additional item database choices included in catalogue |
|---|---:|---:|---:|
| Lucia | 2,489 | 2,437 | 266 |
| Jason | 2,339 | 2,329 | 250 |

These are counts from the editor's clothing list. They exclude vest garments from the extra item database choices. They do not measure story completion. An unavailable inventory is unknown. Never report it as zero owned.

| Intent | Record and verification |
|---|---|
| Give or remove a garment | Use the Boolean ownership entry at `<owner>/item/<id>`. Re-read the same ID under the same owner. Check the other owner's inventory independently. |
| Change what is worn | Resolve the character, layer and kit state. Equipping can add a missing garment. Removing a worn garment invokes unequip before inventory removal. |
| Change a saved outfit | Use the owner's slot and verify the exported kits. For catalogue imports also compare the label and flag. A saved outfit and the current appearance can differ. |
| Change the body | Use [body records](../../../app/body_fields.py) with a clean original for restoration. Keep this operation separate from garment edits. Verify appearance after an in-game reload and character switch. |

Keep the expected save digest with a pending change. The local writer checks it before modifying the working copy and reads the resulting records back. Preserve protections for story items, worn pieces, linked outfits and unknown inventory states. An ownership bit alone cannot prove a piece renders correctly.

## Evidence

The [upstream comparison](upstream-1.65.md) describes separate upstream behavior. The [local outfit browser](../../../app/outfit_browser.py) uses the pre-made XENO outfits credited to XenonKing. A catalogue entry is a choice, not evidence that the game has saved or equipped it.
