# Robberies and stores

## Robberies

Session `20261216-192958` (SARC0001) shows Convenience Stores at 72/72 with 71 mapped locations and 71 fully hit flags, and Fast Food at 23/23 with 22 mapped locations and 18 fully hit flags. Keep the counters separate from those flags until the remaining locations are verified.

`generated/robberies-catalog.json` — **175** locations (`BY_ID`), writable id list, bank ids, types.

Module: `robberies.py` (`WRITABLE_IDS` ~149). Prefer writable set only.

The location hash is the parent. The page reads children on it, and the type counters that sum those children. Same rule as a race and a jump: [05](../../05-hard-won.md).

| Child | Where |
|-------|--------|
| `0x80000` hit, `0x80` fully hit, `0x200` registers, `0x400` safe, `0x800` vault | Discovery `FlagState` on that location hash |
| `85209c63.<type>` fully hit, `robbedtillsunique`, `robbedsafesunique`, `robbedvaultsunique` | Stats, owner story000. These are counts of locations, not a score on the location |
| Checklist lines `bankrobbery`, `paydayloanrobbery`, `smashngrabsrobbery`, `holdupsrobbery` | Sums of those type counts |

`robbed.<location>` is the hold-up count. A fully hit store can exist with that count still 0.

The stolen money is another child. `robbedcashvalue.<type>` is the screen line CASH STOLEN (convenience stores use the qualifier `conveniencestorerobberylocations`). The earnings qualifier `robberies` is TOTAL ROBBERY TAKE. That earnings row does not add cash to the wallet.

`robberies.apply` sets the flags and the fully-hit counters. On a new save the stolen amount stays 0. The same apply writes it when `stats` is sent: `cash` is a number for every written type or `{type: amount}` on `robbedcashvalue.<type>`, and `take` is `lifetimemoneyearned.robberies`. `0` writes 0. Leaving `stats` out leaves the money as it is. That earnings row does not add wallet cash.

### Progress menu in screen order

All eleven screens use `robbed.<type>` for Total Robberies and `robbedcashvalue.<type>` for the displayed amount. The amount label varies by category. A dash means the menu omits the field.

| Category | Type qualifier | Amount label | Fully hit target | Drawers / safes | Vaults |
|---|---|---|---:|---|---:|
| Convenience Stores | conveniencestorerobberylocations | Cash | 72 | — | — |
| Liquor Stores | liquorstorerobberylocations | Cash | 14 | — | — |
| Fast Food Joints | fastfoodjointrobberylocations | Cash | 23 | — | — |
| Jewelry Stores | jewelrystorerobberylocations | Jewelry | 20 | — | — |
| Pawn Shops | pawnstorerobberylocations | Jewelry | 15 | — | — |
| ATMs | atmrobberylocations | Marked bills | — | — | — |
| Payday Loans | paydayloanrobberylocations | Marked bills | 7 | — | — |
| Fleeca Banks | fleecabanklocations | Marked bills | 8 | 8 / 8 | 4 |
| ShoreFront Banks | shorefrontbankrobberylocations | Marked bills | 6 | 6 / 6 | 1 |
| Lombanks | lombankbankrobberylocations | Marked bills | 6 | 6 / 6 | 3 |
| Independent Banks | otherbankrobberylocations | Marked bills | 2 | 2 / 2 | — |

In bank order the four raw `robbedvaultsunique` counters were 6, 1, 4 and 2. The screens showed 4/4, 1/1, 3/3 and no vault line. Preserve the raw counts. The selection or capping rule remains unverified.

### Fast food evidence

Verified again using SARC0001 from `20261215-165804` and `20261216-223501`. Across all discovery records, only West Vice-Dale Marbles gained the fully hit bit. The first complete snapshot in that interval was `20261216-052036`. Convenience Stores stayed at 72/72. Catalog row counts alone cannot establish that another store is missing.

Marbles, West Vice-Dale County, `1a6ee210` (`fastfooddrivethru_ma_cnw_02_sg11912`) changed from `0x80200` to `0x80280` while the type counter rose from 22/23 to 23/23. This was the only mapped joint with a changed flag. Its hold-ups rose from 1 to 2, the type total from 56 to 57 and cash from 292 to 1436. The added bit is `0x80`. Key Lento still had no flag record at 23/23.

This confirms an existing mapping. The catalog still has 21 regular locations plus the Hank's Waffles story event, leaving one unidentified. A PS5 load removed synthetic `0x80080` entries. The engine's `stats.fastfood` option changes only the counter. Keep flag evidence separate from menu totals.


## Editing details

Each of the 11 categories has its own saved counters. Expand Robbery details for vaults, cash drawers, safes, lockboxes and cabinets. Unique counts are separate from totals. A dash means the save has no supported value in that column. The existing category summary retains its drawer, safe and vault controls where available.

Other saved robbery categories opens the shared panel. It covers seven store types plus All robberies, Bank jobs, Payday loans, Hold-ups and Smash and grabs. The shared panel lives on Convenience Stores and is reachable from every category. Its rows are independent of Convenience Stores. A combined qualifier and a location-type qualifier may have similar names and different values.

For these counters use the Total owner (`story000`) and match both the base and the qualifier in [the field dictionary](robberies-fields.tsv). Counts are unsigned 32-bit integers. Stolen value is a nonnegative 64-bit integer in whole dollars. Preserve decimal digits through browser and API transfers. Reject duplicate keys, missing values, wrong types and stale edits. Editing these fields leaves location bits and fully-hit counters unchanged.

The unqualified Total owner's `robbedvaultsunique` also appears in Stats → Completion as the Vaults Hit linked counter. Both controls share a single pending edit. This overlap accounts for 192 detail controls adding 191 previously unmatched Stats records.


### Marbles branch comparison

| Branch | Location hash | Discovery flags |
|---|---|---|
| West Vice-Dale County | 1a6ee210 | 0x80200 — register taken, fully hit clear |
| Key Lento | bc291d78 | No flag record |
| Salton | 40133175 | 0x80280 — fully hit |
| Ambrosia | 3f25a897 | 0x80280 — fully hit |

