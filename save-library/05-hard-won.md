# 05 — Hard-won / easy to miss

Things that bite or that public docs often skip. Not exhaustive — add as we pin more.

## Paths

- PS5 story slot filename **`SARC0014`** vs editor session **`SARC0000`** — different tracks
- Full decrypt `dec` tree required for shuttle encrypt
- Never treat Downloads / AppData / bare SARC as live edit

## Collectibles

| Fact | Detail |
|------|--------|
| Cards checklist ≠ pocket | Marking found without `card_items` leave map + empty box |
| Box UI | Only sets with ≥1 **held** item; inject must be on the **loaded** save |
| SCAN146 | Mixed WAiNK/underwater/mission — bulk early softlocks Wyman |
| Unique unnamed pool | ~85–97 keys; murals ≠ whole pool; binary-elim |
| Vault Radio | Station unlock `914c61b6` ≠ poster Unique `03b2ce68` |

## Stats / Records

- Owner `0` orphan totals may not auto-follow L+J
- Wanted times are **ms**
- Some Records lines are total-only in file (busted, fenced packages/meteorites)

## Gym / body

- Engine max ≠ UI labels (Lucia muscle 4 = UI 5/5)
- Top strength forces weight 0

## A hash is not its record

The id and the thing the screen rewrites are different records. Writing the id does not create the child, and a screen that updates a child only rewrites a child that already exists.

| Parent | Child the UI actually reads | If the child is missing |
|--------|-----------------------------|-------------------------|
| Cosmetic / variant / garment id | One state in the unlock lists (`6df5d2cf` block 0, `7f587594` block 1). One state per id for the whole save | The shop cannot clear the new diamond. `weaponunlocks.apply` will not insert the id |
| Street race | On the race hash: `raceswon`, `racesplayed`, `racescompleted`, `raceslost`, `cashwon`. A win-only edit writes the first two | A new save then shows the race won, `$0` won, and completed still 0. `besttime` is not a column on this hash |
| Range course / race challenge | `besttime`, `bestscore`, `highestmedal`, `timescompleted`, `unlocked`, plus the ContentPools record | The checklist can read full while the card time and score are still 0 |
| Stunt jump / base jump | `found`, `completionstate` (`1` landed, `3` plus the challenge or the par), `numtimescompleted`, and the run: `farthestdist`, `fastestspeed`, `maxairtime`, `mostheightgained`. Base jumps also have `partimecompleted`. `mostflips` and `mostrolls` exist on the jumps that have them | “Mark done” writes `found` and state `1` and leaves the run at 0. “Unlock it and give the stats” writes the run rows too. A new save has them at 0 |
| Robbery location | Discovery `FlagState` (`0x80000` hit, `0x80` fully hit, `0x200` registers, `0x400` safe, `0x800` vault) and the fully-hit counters. The money is `robbedcashvalue.<type>` (screen CASH STOLEN) and the earnings qualifier `robberies` (screen TOTAL ROBBERY TAKE) | `robberies.apply` flags the store and moves the counts. It leaves the stolen amount at 0 and does not put cash in the wallet |
| Gang operation | The location hash in three places: stats (`ganglocationdiscovered`, `ganglocationcleared`, `successfulhits`, item slots), an Enterprises `Data` record, Discovery `FlagState` | A counter-only clear moves the checklist and leaves the map and the op page behind. Do not invent an Enterprises record the game never wrote |
| Fish species already landed | `biggestcaught`, `totalcaught` | Species shows, largest caught empty |
| Collectible card | Table flag **and** a pocket item under **that** character | Collections 100%, that character's box empty. Lucia holding the card does not fill Jason's box |
| Vehicle / animal | DiscoverableMemory flag (`1` seen, `3` driven or examined). All 255 menu animals count toward `studied.animals`. The 232 standard animals also count toward `studied.0x4fa68fa3`. | Other adds only to the first count. See [Animals](12-animals.md) for evidence and testing. |
| Kenton set | 30 returned flags and the sets counter | Not the 8 treasures. Each treasure's loot items are not pinned, so they are not added |
| 1010 murals | SCAN146 `#99`–`#103`, their own five hashes | A reset of those five is `repair: murals_1010`. They are not the rest of the scan family |
| Magazines | `booksandmagazines` out of 30 | Not the styles line, and not `nummessagesinabottlefound` (no bottle keys) |
| Pool table / golf course / drone route | `tablecompleted`, `coursecompleted`, drone `besttime` (personal best, ms) and `completionstate` 3 (under par) | The flag can move while the time stays 0. No par time is invented |
| Gang | `valuestolen`, `uniqueencounters`, `kills` on the gang qualifier | Checklist clear leaves goods stolen, encounters, and members killed as they were |
| Contact doubloons | Pickup flags and `0x09544ec5` | Marking the 99 pickups does not write the contact count unless `contact_stats.doubloons` is sent |
| Fast food | Counter `fastfoodjointrobberylocations` | FlagState `0x80080` was removed by a PS5 load. The counter can be set. The flags are not written |

Unlock state bits: **15** = new + visible + unlocked + purchasable. **14** = those without the new bit. A visit drops 15 → 14 on an entry that is already in the list. `weaponunlocks.apply` only does `state | 15` on an id that is already listed, and turns a garment at 0 into 15. An id in neither list is left unlisted. Most weapon parts are not listed. Metal finishes are in neither list. Do not invent an entry for those.

`rangerewards` is the writer that inserts a missing unlock id: low 16 bits `≤ 0x88cf` go in block 0, `≥ 0x88fb` in block 1, placed before the first id whose low 16 bits are larger. That insert is not PS5-tested. Changing a state that is already there is.

`UnlocksMarkedNew` (`0x3d41a182`) is a clothing new-badge list. It is not the weapon-cosmetic diamond.

## Inventory

- Furry DW-9 = kit `879291fc` under gun `42a2194a` — remove via `gungear`, not pocket drop
- Variant unlock state **15** required to equip. The row alone is not enough, and 15 still carries the new bit
- Item soft-limit ~4095

## Vehicles

- Standouts need `joaat("vehiclepreset_"+id)` — bare id wrong
- Wyman cars neverTouch in explore editors

## Wood / wraps (session notes)

- Raven wrap unlock hash `039f5507` (course wraps state 15)
- Wood furniture is 30 shop finishes on slot `8cf182e6` (five color names, six versions). The new diamond is their unlock-list state, not a second inventory flag. Detail: [13](13-weapons-discovery.md)

## Stunts

- Found = 1; **challenge = 3**

## Source notes

`notes/reference/DEAD_ANGLES.md`, `unidentified85-forget.md`, `1010-murals-and-session.md`, `shuttle-lessons.md`
