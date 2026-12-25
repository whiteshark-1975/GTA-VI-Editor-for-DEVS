# Robberies and stores

## Door search · 43 snapshots

Checked all 5,336 distinct nonzero 64-bit GUIDs in 5,672 door-group rows against 82 parsed sections per file. No exact hexadecimal, signed decimal or unsigned decimal token matched. This does not exclude other encodings. Retain separate job counters. Capture before and after a specific door interaction to identify its saved representation.

## Checklist totals

The four job groups in the stats definitions match all 68 saved totals across 17 snapshots, including many zeroes. Resolve each fully hit sum separately.

| Job | Included categories | Reference sum |
| --- | --- | ---: |
| Banks | Fleeca, Shorefront, Lombank, other banks | 8 + 6 + 6 + 2 = 22 |
| Payday loans | Payday loan stores | 7 |
| Smash and grabs | Pawn, jewellery | 15 + 20 = 35 |
| Stick-ups | Convenience, fast food, liquor | 72 + 23 + 14 = 109 |

Bars, gun shops, electronics, barbers, tattoo parlours, delis and ATMs cannot widen that last sum. In the modified Chapter 4 checkpoint those extra categories would incorrectly allow eight for a total of six. Vault hits use a different counter. An aggregate edit does not establish a location flag.

The location catalogues and saved flags have different coverage. The stats convenience list includes A&L Surf Mart and Sarena’s Bargain Store. Sugar Shack was inferred in the older flag list and its lookup is deli_tw4_26_sg81443. The fast food list includes Hank’s Waffles and Burger Shot at Ocean Beach. The reference has no FlagState entry for either, even though Hank’s Waffles has a robbery counter. Never generate extra flags from group membership alone. For each disputed shop, compare a visit, a first full hit and a reload before revising the map writer.

## Door catalogue

The **Door groups and names** dataset joins two tables using the entire 64-bit GUID. Preserve leading zeros. There are 188 groups with 2,913 memberships covering 2,577 distinct GUIDs. Of those, 811 occur among the 3,570 named door records. Keep repeated memberships, unnamed doors and ungrouped records separate.

A scan of the early SARC0003 and 999% v1.0.3 sections found no direct matches to these GUIDs as contiguous 16-digit hex or decimal integers. This leaves packed or indirect references unresolved. A controlled before and after save at one door is needed before associating any group with a stored lock state or robbery outcome.

[All topics](../README.md) · [AI file list](index.json)

Fast Food reached 23/23 at West Vice-Dale Marbles. Convenience Stores reached 72/72. Catalog row counts do not determine missing stores. Match numvisits by exact branch key and story000 owner. Only a unique u32 row supports Visits. Visits, robberies and location flags are separate. Missing rows do not imply zero visits.

## Guides and data

- [records.md](../../sections/robberies/records.md)
- [robberies-fields.tsv](../../sections/robberies/robberies-fields.tsv)

## Catalogs

- [robberies-catalog.json](../../generated/robberies-catalog.json)

## Reference logic

- [robbery_fields.py](../../../app/robbery_fields.py)
- [robberies.py](../../engine/robberies.py)

## Constants

- [robberies__BANK_TYPES.json](../../generated/named/full/robberies__BANK_TYPES.json)
- [robberies__LINE_ORDER.json](../../generated/named/full/robberies__LINE_ORDER.json)
- [robberies__LOCATIONS.json](../../generated/named/full/robberies__LOCATIONS.json)
- [robberies__MONTAGE.json](../../generated/named/full/robberies__MONTAGE.json)
- [robberies__OTHER_TYPES.json](../../generated/named/full/robberies__OTHER_TYPES.json)
- [robberies__STICKUP_MAYBE.json](../../generated/named/full/robberies__STICKUP_MAYBE.json)
- [robberies__STICKUP_TYPES.json](../../generated/named/full/robberies__STICKUP_TYPES.json)
- [robberies__TYPES.json](../../generated/named/full/robberies__TYPES.json)
- [robberies__VAULT_BANKS.json](../../generated/named/full/robberies__VAULT_BANKS.json)

## Review robbery locations across categories

Choose a business category and open Edit robbery locations in bulk. Review one flag or set a minimum robbery or visit count. Use current filters, a category, all categories or hand-picked locations. Check the preview for missing records and pending edits. To create missing records, choose Check and enable Add verified missing location records. The preview labels each addition. Location flags and category counters are independent.

Across three fixtures the location list contained 171 rows, 171 robbery counters and 35 visit counters. The section also exposed 43 category counters, 205 detail counters, 47 history counters and three bank record groups. The early save had no saved location flags. Company Cars had 19 and the completed fixture had 167. ATMs expose category counters only. A 72/72 counter for convenience stores can coexist with 71 mapped branches. The Safe preview on the early fixture proposed 148 additions with creation enabled. No missing branch identity is inferred.

## Find a branch and edit its saved counters

Choose a branch from the location picker on any of the eleven Robberies tabs. For twelve additional venues open **Convenience → Other saved robbery categories → Extra branches**. Search by name and edit the recorded visits or robberies. Compare opens the changed counter directly.

The saved 72/72 counter and 71 mapped convenience stores measure different things. Extra branches stay separate from the 171 ordinary locations. Missing flags remain unknown. Hit and Fully hit are independent. Two saves exposed 21 counters across twelve extra branches. Browser checks changed Iron & Oak robberies and Delights Cabaret visits separately, verified only the stats section changed on export and restored both working copies byte for byte with Undo. Shops and branch controls share pending changes.
