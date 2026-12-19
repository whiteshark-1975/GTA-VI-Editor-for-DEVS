# Gangs, hideouts and loot

## Gangs

### Hideout verification · 16 December 2026

Session `20261216-192958`, SARC0001 has 39 counted sites plus the bonus Illegal Goods Store. All 97 populated Taken slots are true, all 99 task progress values are 1, but the Phoenix, Teniente Manana and Tropical Manchez tasks still have IsResolved false. Keep IsResolved separate from Taken and Progress. The comparison SARC0003 has six tasks at 1 and five at 0.

Weed Grow and Vespucci Mansion each have one safe Taken label and two safe tasks. Treat a single checkbox change as one counter increment or decrement, preserving the existing difference. This does not prove which physical safe is required. Sunrise RV Park and Brooks Boatworks each have two separately labeled safe slots. Do not pair by position.

The demo tested reset and completion on copies of all 40 SARC0001 hideouts and six discovered SARC0003 hideouts. These are editor round trips. Game behavior on reload remains untested. The editor preserves hits, unpaired task progress, IsResolved and inventory.

Engine: `gangs.py` 
Dump: `generated/gangs-engine.json` (GANGS, LOCATIONS, PER_GANG, TOTALS, ITEM_LABELS, MAP_NAMES)

Clearing ops needs Enterprises + Discovery + stats in sync. Inventing records for ops the game never registered is unsafe (`notes/reference/DEAD_ANGLES.md`).

Prose: `notes/reference/gangs.md`

### Key loot

[Compact loot pairings](../../generated/gang-loot-pairings.tsv) · [Task IDs](../../generated/gang-loot-tasks.json) · [English text source](https://github.com/psviethoa/gta6-text-lang/blob/932ac7cd076d67017eab4272c4fa7429243da638/en-US.tsv)

The seven hideouts below have 23 Enterprises tasks and 21 populated label slots in the reference save. Table core/0898 provides the generic labels. The editor uses `engine/gangloot.py` to resolve specific names by owner and label. Slot numbers can change across saves. Read the label and Taken flag on the same owner and qualifier. Never assign task IDs by array position.

| Hideout | Stats label | Loot | Evidence |
|---|---|---|---|
| Weed Grow | `0xa0cc8099` | Safe | Text |
| Weed Grow | `0x207afff4` | Albany Verdant Buccaneer | Site match |
| Weed Grow | `0xb28b2416` | Marabunta Grande Type 9 SMG | Site match |
| Hog Stars Garage | `0xdaeefb4e` | Final Chapter Shortstraw Shotgun | Site match |
| Hog Stars Garage | `0xdd720568` | Bravado Devil's Rope Gauntlet | Vehicle-only save |
| Hog Stars Garage | `0x7655311f` | Office Safe | Text |
| Sound4Sound Studio | `0x06986915` | Buckingham Bourbon Windsor | Site match |
| Sound4Sound Studio | `0x35c2bad6` | San4San K17 Pistol | By elimination |
| Sound4Sound Studio | `0x71611173` | Safe | Text |
| Mill Station Radar Base | `0x9d77d30c` | Locked Safe | Text |
| Mill Station Radar Base | `0xf86189e0` | Hostile Super400 Shotgun | Site match |
| Industrial Weed Grow | `0x15c91700` | Chronic Vatra | Site match |
| Industrial Weed Grow | `0x07f7d07a` | Safe | Text |
| Industrial Weed Grow | `0x06986915` | Vapid Cultivator Sandking | Site match |
| Leonida Carrier Warehouse | `0x709d847a` | Office safe | Site match |
| Leonida Carrier Warehouse | `0x9654ebf3` | Crowex Octane Midas | Site match |
| Leonida Carrier Warehouse | `0xfd6b9053` | GRX 556 Assault Rifle | Single pickup |
| Leonida Carrier Warehouse | `0x39a9bae8` | Canis Gunrunner Kamacho | Single pickup |
| Vespucci Mansion | `0x37704fa0` | Progen Royal Ruby Emerus | Site match |
| Vespucci Mansion | `0xc0e4c7ba` | Armory Safe | Text |
| Vespucci Mansion | `0x8081672c` | Kingpin Heathen Assault Rifle | By elimination |

The M7 and Vespucci safe labels each cover a site with two safe tasks. The exact safe number is unknown. At Leonida the rifle task is `c71099d7` and the vehicle task is `0dfe598f`. The rifle-only save has Taken label `fd6b9053` and completed task `c71099d7`. In the vehicle-only save, only `39a9bae8` is Taken. Vehicle task `0dfe598f` has progress 1 and rifle task `c71099d7` has progress 0. Both resolution flags are false. Taken and task resolution can differ. At Hog Stars, dd720568 is the Gauntlet despite the English string Custom Motorcycle. In SARC0003 (1bc2d0433c72) only this slot was taken, only task 375f5d10 advanced, and Gauntlet discovery 9ba7d70c had flag 3. All resolution flags were false.

Across all 39 hideouts there are 90 text matches and four additional pickup matches. Fishing Shacks SARC0003 (SHA-256 prefix 124f1f817222) has one Taken slot `111243ee`, one resolved task `2c63ad9b` at progress 1 and Kingfishers W-22 kit `0cb1ac53` at state 15 in the unlock list. Both character inventories contain the kit. June Warehouse safe-only SARC0003 (SHA-256 prefix 197185d5c60b) shows only `b6fb4e0f` taken and only `62f59685` (koltworksafe) at progress 1 and resolved. The safe is slot 2 here and slot 1 in the reference save. Text matches establish the displayed type. Exact reward names can require site evidence or elimination. Taken flags, Enterprises tasks, collectible keys and inventory ownership are separate.


## Gang stats

`gangs.apply` with `stats` writes `valuestolen` (goods stolen), `uniqueencounters`, and `kills` (members killed) on gang rows the save already has. A flat dict sets every gang, and `allgangs` becomes the sum. `{gang key: {goodsStolen, encounters, membersKilled}}` writes that gang. `0` writes 0. Leaving `stats` out leaves them as they are. No Enterprises record is invented.


## Gang operations

The op’s location hash has to match in three places: the stats rows (`ganglocationdiscovered`, `ganglocationcleared`, `successfulhits`, and each item slot), an Enterprises `Data` record that already exists (`0x10` discovered, `0x80` hit, `0x800` cleared), and Discovery `FlagState` (`0x200` discovered, `0x80` cleared). Setting only `ganglocationscleared.allgangs` moves the checklist line. An Enterprises record the game never wrote is not invented.

