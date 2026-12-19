# SARC0003 gang record changes

## Hog Stars pickup and reload

The player took the Devil's Rope Gauntlet, saved, then lost the car on reload. Vespucci's Emerus was untouched. The Gauntlet was absent from the saved garage list in all seven distinct snapshots. From 03:27:26 through 04:41:01, all four snapshots have Taken `dd720568` true, compendium `9ba7d70c` at 3 and vehicle task `375f5d10` at progress 1 with Resolved false. The pickup persisted. Neither garage ownership nor a future respawn follows from these flags.

## In-game disclosure checks

In the 04:41:01 session, the player's five map observations match the count of populated loot slots with Taken false. This is a display estimate. No independent disclosure bit has been isolated.

| Hideout | Populated | Taken | Disclosed | Untaken labels |
|---|---:|---:|---:|---|
| Sunrise RV Park | 0 | 0 | 0 of 3 | None |
| June Warehouse | 3 | 1 | 2 | Vatra and Caracara |
| Hog Stars Garage | 3 | 1 | 2 | Shortstraw and office safe |
| Leonida Carrier Warehouse | 1 | 1 | 0 | None |
| Vespucci Mansion | 2 | 1 | 1 named | Kingpin Heathen |

Hog Stars has three unresolved tasks, including the taken Gauntlet. Vespucci has two items found but only one Taken tick. Neither task resolution nor the raw counter reproduces both observations. The player also saw “Unknown $” at Vespucci. Its identity is unverified.

## Vespucci finding

The Other Criminals map category `10710633` changed from `0x200` to `0x204`. Bit 2 (`0x004`) switched on. Across 83 distinct session saves it was set in all 66 discovered Vespucci cases and clear or absent in all 17 undiscovered cases. No tip-only Vespucci case was available. Treat this as a location marker.

The item-specific change was slot 2 acquiring label `8081672c` while Taken stayed false. Task `40b5d76a` appeared at zero progress and unresolved. The comparison cannot separate the effects of adding the task, assigning the label and discovering the site. No isolated weapon disclosure switch was verified.

Seven distinct original saves, compared by hideout and task ID. Times are Save Garage session names. The Leonida tests are alternate outcomes. Hog Stars continues the GRX branch.

Hex values show decoded fields. XOR marks changed bits on existing records. A new row is shown as added. A label hash is an identifier, not a set of switches.

## 20261215-061821 → 20261216-023521

`787c73adb709` → `12429c746804`

| Location or gang | Field | Before | After | XOR or change |
|---|---|---|---|---|
| Leonida Carrier Warehouse | Enterprise status | Absent | `0x03e` | Added |
| Leonida Carrier Warehouse | Map flags | Absent | `0x300` | Added |
| Leonida Carrier Warehouse | Slot 1 Taken | `0x000` | `0x001` | `0x001` |
| Leonida Carrier Warehouse | Slot 1 label | `0x000` | `0xfd6b9053` | ID change |
| Leonida Carrier Warehouse | TasksUnlocked | Absent | `0x001` | Added |
| Leonida Carrier Warehouse | c71099d7 Progress | Absent | `0x001` | Added |
| Leonida Carrier Warehouse | c71099d7 Resolved | Absent | `0x001` | Added |
| Leonida Carrier Warehouse | discovered | `0x000` | `0x001` | `0x001` |
| Leonida Carrier Warehouse | itemsFound | `0x000` | `0x001` | `0x001` |
| Other criminals | Category 10710633 | Absent | `0x200` | Added |

## 20261215-061821 → 20261216-025627

`787c73adb709` → `8964fa33af00`

| Location or gang | Field | Before | After | XOR or change |
|---|---|---|---|---|
| Leonida Carrier Warehouse | 0dfe598f Progress | Absent | `0x001` | Added |
| Leonida Carrier Warehouse | 0dfe598f Resolved | Absent | `0x000` | Added |
| Leonida Carrier Warehouse | Enterprise status | Absent | `0x4be` | Added |
| Leonida Carrier Warehouse | Map flags | Absent | `0x700` | Added |
| Leonida Carrier Warehouse | Slot 1 label | `0x000` | `0xfd6b9053` | ID change |
| Leonida Carrier Warehouse | Slot 2 Taken | `0x000` | `0x001` | `0x001` |
| Leonida Carrier Warehouse | Slot 2 label | `0x000` | `0x39a9bae8` | ID change |
| Leonida Carrier Warehouse | TasksUnlocked | Absent | `0x001` | Added |
| Leonida Carrier Warehouse | c71099d7 Progress | Absent | `0x000` | Added |
| Leonida Carrier Warehouse | c71099d7 Resolved | Absent | `0x000` | Added |
| Leonida Carrier Warehouse | discovered | `0x000` | `0x001` | `0x001` |
| Leonida Carrier Warehouse | hits | `0x000` | `0x001` | `0x001` |
| Leonida Carrier Warehouse | itemsFound | `0x000` | `0x001` | `0x001` |
| Other criminals | Category 10710633 | Absent | `0x200` | Added |

## 20261216-023521 → 20261216-025627

`12429c746804` → `8964fa33af00`

| Location or gang | Field | Before | After | XOR or change |
|---|---|---|---|---|
| Leonida Carrier Warehouse | 0dfe598f Progress | Absent | `0x001` | Added |
| Leonida Carrier Warehouse | 0dfe598f Resolved | Absent | `0x000` | Added |
| Leonida Carrier Warehouse | Enterprise status | `0x03e` | `0x4be` | `0x480` |
| Leonida Carrier Warehouse | Map flags | `0x300` | `0x700` | `0x400` |
| Leonida Carrier Warehouse | Slot 1 Taken | `0x001` | `0x000` | `0x001` |
| Leonida Carrier Warehouse | Slot 2 Taken | `0x000` | `0x001` | `0x001` |
| Leonida Carrier Warehouse | Slot 2 label | `0x000` | `0x39a9bae8` | ID change |
| Leonida Carrier Warehouse | c71099d7 Progress | `0x001` | `0x000` | `0x001` |
| Leonida Carrier Warehouse | c71099d7 Resolved | `0x001` | `0x000` | `0x001` |
| Leonida Carrier Warehouse | hits | `0x000` | `0x001` | `0x001` |

## 20261216-023521 → 20261216-032726

`12429c746804` → `1bc2d0433c72`

| Location or gang | Field | Before | After | XOR or change |
|---|---|---|---|---|
| Final Chapter | Category 3a6b47cb | Absent | `0x002` | Added |
| Hog Stars Garage | 375f5d10 Progress | Absent | `0x001` | Added |
| Hog Stars Garage | 375f5d10 Resolved | Absent | `0x000` | Added |
| Hog Stars Garage | Enterprise status | Absent | `0x4be` | Added |
| Hog Stars Garage | Map flags | Absent | `0x700` | Added |
| Hog Stars Garage | Slot 1 Taken | `0x000` | `0x001` | `0x001` |
| Hog Stars Garage | Slot 1 label | `0x000` | `0xdd720568` | ID change |
| Hog Stars Garage | Slot 2 label | `0x000` | `0xdaeefb4e` | ID change |
| Hog Stars Garage | Slot 3 label | `0x000` | `0x7655311f` | ID change |
| Hog Stars Garage | TasksUnlocked | Absent | `0x001` | Added |
| Hog Stars Garage | discovered | `0x000` | `0x001` | `0x001` |
| Hog Stars Garage | e1d1ffbe Progress | Absent | `0x000` | Added |
| Hog Stars Garage | e1d1ffbe Resolved | Absent | `0x000` | Added |
| Hog Stars Garage | e7a57fa9 Progress | Absent | `0x000` | Added |
| Hog Stars Garage | e7a57fa9 Resolved | Absent | `0x000` | Added |
| Hog Stars Garage | hits | `0x000` | `0x001` | `0x001` |
| Hog Stars Garage | itemsFound | `0x000` | `0x001` | `0x001` |

## 20261216-032726 → 20261216-035934

`1bc2d0433c72` → `197185d5c60b`

| Location or gang | Field | Before | After | XOR or change |
|---|---|---|---|---|
| June Warehouse | 2f0e50fc Progress | Absent | `0x000` | Added |
| June Warehouse | 2f0e50fc Resolved | Absent | `0x000` | Added |
| June Warehouse | 62f59685 Progress | Absent | `0x001` | Added |
| June Warehouse | 62f59685 Resolved | Absent | `0x001` | Added |
| June Warehouse | 85d285ac Progress | Absent | `0x000` | Added |
| June Warehouse | 85d285ac Resolved | Absent | `0x000` | Added |
| June Warehouse | Enterprise status | Absent | `0x7be` | Added |
| June Warehouse | Map flags | Absent | `0x700` | Added |
| June Warehouse | Slot 1 label | `0x000` | `0x15c91700` | ID change |
| June Warehouse | Slot 2 Taken | `0x000` | `0x001` | `0x001` |
| June Warehouse | Slot 2 label | `0x000` | `0xb6fb4e0f` | ID change |
| June Warehouse | Slot 3 label | `0x000` | `0x6986915` | ID change |
| June Warehouse | TasksUnlocked | Absent | `0x001` | Added |
| June Warehouse | discovered | `0x000` | `0x001` | `0x001` |
| June Warehouse | hits | `0x000` | `0x001` | `0x001` |
| June Warehouse | itemsFound | `0x000` | `0x001` | `0x001` |
| Kolt & Associates | Category 15ec0179 | Absent | `0x010` | Added |

## 20261216-035934 → 20261216-041406

`197185d5c60b` → `124f1f817222`

| Location or gang | Field | Before | After | XOR or change |
|---|---|---|---|---|
| Fishing Shacks | 2c63ad9b Progress | Absent | `0x001` | Added |
| Fishing Shacks | 2c63ad9b Resolved | Absent | `0x001` | Added |
| Fishing Shacks | Enterprise status | Absent | `0xfbe` | Added |
| Fishing Shacks | Map flags | Absent | `0x780` | Added |
| Fishing Shacks | Slot 1 Taken | `0x000` | `0x001` | `0x001` |
| Fishing Shacks | Slot 1 label | `0x000` | `0x111243ee` | ID change |
| Fishing Shacks | TasksUnlocked | Absent | `0x001` | Added |
| Fishing Shacks | cleared | `0x000` | `0x001` | `0x001` |
| Fishing Shacks | discovered | `0x000` | `0x001` | `0x001` |
| Fishing Shacks | hits | `0x000` | `0x001` | `0x001` |
| Fishing Shacks | itemsFound | `0x000` | `0x001` | `0x001` |
| June Warehouse | Enterprise status | `0x7be` | `0x0be` | `0x700` |
| June Warehouse | Map flags | `0x700` | `0x300` | `0x400` |
| Kingfishers | Category 7f850cc4 | `0x001` | `0x003` | `0x002` |

## 20261216-041406 → 20261216-044101

`124f1f817222` → `1ed7bf7bba2e`

| Location or gang | Field | Before | After | XOR or change |
|---|---|---|---|---|
| Fishing Shacks | Enterprise status | `0xfbe` | `0xcbe` | `0x300` |
| Other criminals | Category 10710633 | `0x200` | `0x204` | `0x004` |
| Vespucci Mansion | 40b5d76a Progress | Absent | `0x000` | Added |
| Vespucci Mansion | 40b5d76a Resolved | Absent | `0x000` | Added |
| Vespucci Mansion | Enterprise status | Absent | `0x7be` | Added |
| Vespucci Mansion | Map flags | Absent | `0x700` | Added |
| Vespucci Mansion | Slot 1 Taken | `0x000` | `0x001` | `0x001` |
| Vespucci Mansion | Slot 1 label | `0x000` | `0xc0e4c7ba` | ID change |
| Vespucci Mansion | Slot 2 label | `0x000` | `0x8081672c` | ID change |
| Vespucci Mansion | TasksUnlocked | Absent | `0x001` | Added |
| Vespucci Mansion | b48f5807 Progress | Absent | `0x001` | Added |
| Vespucci Mansion | b48f5807 Resolved | Absent | `0x001` | Added |
| Vespucci Mansion | c6e7fcb8 Progress | Absent | `0x001` | Added |
| Vespucci Mansion | c6e7fcb8 Resolved | Absent | `0x001` | Added |
| Vespucci Mansion | discovered | `0x000` | `0x001` | `0x001` |
| Vespucci Mansion | hits | `0x000` | `0x001` | `0x001` |
| Vespucci Mansion | itemsFound | `0x000` | `0x002` | `0x002` |
