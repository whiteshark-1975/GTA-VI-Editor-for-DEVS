# Gang loot labels

## Variant display names

The [hideout breakdown](GANG-HIDEOUTS.md) covers the 39 counted sites and the Ultimate Edition bonus. The editor uses the hideout owner and loot key together. See `REWARDS` in `gang_fields.py`. The English Progress names match the game text and the [PowerPyx variant list](https://www.powerpyx.com/gta-6-all-weapon-variants-locations/). The [Chino walkthrough at 0:44](https://www.youtube.com/watch?v=uBbxQY_Oync&t=44s) confirms the Dundreary make and Little Cuba description. M7 Compound appears as Nova Auto Junkyard in Progress.

These are location matches. For example, `15c91700` displays Kingfishers Akulus at Sunrise RV Park and Kingfishers Laird 350 at Manatee Motel. Ocean Beach Lab has a separate task for each pickup. At Brooks Boatworks the internal task name `dockssmg` differs from the in-game Clunker 556 description.

The reference save has 94 populated item slots across 39 counted operations. The game stores the task label and Taken flag under the same owner and numbered qualifier. The qualifier names are enterprisetaskslot1 through enterprisetaskslot4. Slot order can differ between saves. The Enterprises task array also has its own order.

Of 94 slots, 65 labels came from the engine and 25 more matched [the English text table](https://github.com/psviethoa/gta6-text-lang/blob/932ac7cd076d67017eab4272c4fa7429243da638/en-US.tsv) at core/0898. The export covers Xbox build 1.0.2.1. Search for the eight-digit label key in the hash column. Four additional labels are confirmed by pickup saves. The ID used for an edit always comes from the active save.

## Vespucci Mansion and Leonida Carrier Warehouse

Vespucci after opening both armoury safes (SARC0003, SHA-256 prefix `1ed7bf7bba2e`) has `uniqueitemsfound` 2. Tasks `c6e7fcb8` and `b48f5807` each have progress 1 and are resolved. Only one Taken flag is true, `c0e4c7ba` in slot 1. The variant in slot 2 remains untaken. The car slot and task are absent. The hideout is partly looted. This establishes the combined result only. It does not show which safe sets the flag first or whether either safe can set it. Weed Grow has no enterprise record in this save.

The player saw the Kingpin Heathen disclosed on the **map** without scanning or taking it. In this save the hideout lists `8081672c` with Taken false, task `40b5d76a` has progress 0 and is unresolved, and kit `4cd636ac` has unlock state 0, no inventory owner and no weapon compendium entry. Map visibility is a player observation. The presence of a loot slot alone does not establish a map disclosure flag.

### Map disclosure comparison

Save Garage backups matched both SHA-256 prefixes. Owner `4058221e` is Vespucci Mansion.

| Record | Fishing Shacks save `124f1f817222` | Both safes save `1ed7bf7bba2e` |
|---|---|---|
| Hideout map flags | Absent | `0x700` |
| Enterprise | Absent | TasksUnlocked true |
| Slot 1 label / Taken | Zero / false | `c0e4c7ba` / true |
| Slot 2 label / Taken | Zero / false | `8081672c` / false |
| Variant task `40b5d76a` | Absent | Progress 0, unresolved |
| Kit state / owned / compendium entry | 0 / no / absent | 0 / no / absent |
| Unique items found | 0 | 2 |

The new slot label (`enterprisetasklabel`, base `6112a557`, qualifier `1a4b1e08`) and new task are evidence the game registered an untaken item. The hideout itself also became discovered. This comparison cannot isolate which field controls map visibility. The car was absent from both sets of loot slots.

### Save Garage session audit

The 55 session folders contained 267 readable SARC copies including recovery and modified copies, representing 83 distinct contents. These are snapshots, not 83 independent playthroughs.

| Hideout | No location record | Partly looted | All four tasks resolved |
|---|---:|---:|---:|
| Vespucci Mansion | 17 | 1 | 65 |
| Weed Grow | 18 | 0 | 65 |

The only partial Vespucci snapshot was `20261216-044101` SARC0003. Neither location had a single-safe snapshot. Sunrise RV Park showed map flags `0x200` with zero labels in `a86f29e6291b` and three labels in `6582d587913c`. Hog Stars Garage showed `0x700` with two labels in `a86f29e6291b` and three in `1bc2d0433c72`. Location flags alone cannot identify registered loot. Neither comparison isolates the display effect of a label from its task.

The slot numbers below are from the completed reference save.

| Site | Slot | Stats label | Task | Item or preset | Match |
|---|---:|---|---|---|---|
| Vespucci | 1 | `37704fa0` | `37d50f8d` | `4e34a0d5` | Royal Ruby Emerus |
| Vespucci | 2 | `c0e4c7ba` | Two safe tasks | | Armory safe, number unknown |
| Vespucci | 3 | `8081672c` | `40b5d76a` | `4cd636ac` | Kingpin Heathen |
| Leonida | 1 | `709d847a` | `e2f46dde` | | Office safe |
| Leonida | 2 | `9654ebf3` | `e882001f` | `1ccf08bd` | Crowex Octane Midas |
| Leonida | 3 | `fd6b9053` | `c71099d7` | `00e292b5` | GRX 556 (single pickup) |
| Leonida | 4 | `39a9bae8` | `0dfe598f` | `8367f319` | Gunrunner Kamacho (single pickup) |

At Vespucci the text identifies the supercar, safe and unique variant. The vehicle preset in core/0924 and weapon kit in core/0927 supply the names. The variant is assigned by elimination. At Leonida the watch collectible `13495f7d` is found and inventory contains one Midas. The rifle task `c71099d7` corresponds to kit `00e292b5`. The vehicle task `0dfe598f` corresponds to discovery ID `8367f319` and garage preset `9a7e96f5`. The rifle-only save has Taken label `fd6b9053` and completed task `c71099d7`. In the vehicle-only save, only `39a9bae8` is Taken. Vehicle task `0dfe598f` has progress 1 and rifle task `c71099d7` has progress 0. Both resolution flags are false. Taken and task resolution can differ.

## Additional text matches

| Hideout | Label key | English label | Editor display |
|---|---|---|---|
| Manatee Motel | `75bdc074` | Motel Room Safe | Motel Room Safe |
| Weed Grow | `a0cc8099` | Rob the safe | Rob the safe |
| Weed Grow | `207afff4` | Steal the collectible vehicle | Albany Verdant Buccaneer |
| Weed Grow | `b28b2416` | Steal the collectible weapon | Marabunta Grande Type 9 SMG |
| Watson Bay Safehouse | `2ac63ae1` | Safe | Safe |
| Biker Hideout | `62594b3e` | Rob the safe | Rob the safe |
| Hog Stars Garage | `daeefb4e` | Custom Shotgun | Final Chapter Shortstraw Shotgun |
| Hog Stars Garage | `dd720568` | Custom Motorcycle | Bravado Devil's Rope Gauntlet |
| Hog Stars Garage | `7655311f` | Office Safe | Office Safe |
| Sound4Sound Studio | `35c2bad6` | Unique Variant | San4San K17 Pistol |
| Sound4Sound Studio | `71611173` | Safe | Safe |
| JanJak's Garage | `9e0d9d1c` | Garage Safe | Garage Safe |
| Parlor Apartments | `a19135fb` | Closet Safe | Closet Safe |
| Mill Station Radar Base | `9d77d30c` | Locked Safe | Locked Safe |
| Mill Station Radar Base | `f86189e0` | Custom Shotgun | Hostile Super400 Shotgun |
| Industrial Weed Grow | `07f7d07a` | Safe | Safe |
| Slator Towing Inc | `9ca9a3d6` | Office Safe | Office Safe |
| Leonida Carrier Warehouse | `709d847a` | Rob the safe | Office safe |
| Cigar Import Front | `55ae97e0` | Locked Safe | Locked Safe |
| Ocean Beach Lab | `9ba583f2` | Locked safe | Locked safe |
| Vespucci Mansion | `37704fa0` | Supercar | Progen Royal Ruby Emerus |
| Vespucci Mansion | `c0e4c7ba` | Armory Safe | Armory Safe |
| Vespucci Mansion | `8081672c` | Unique Variant | Kingpin Heathen Assault Rifle |
| Walker Farm | `3486022e` | Locked Safe | Locked Safe |
| Carter Mining Boathouse | `c7887cc1` | Locked Safe | Locked Safe |

Hog Stars Garage has a vehicle label that says Custom Motorcycle, while the vehicle description in core/0898/8201367e points to a Gauntlet. The vehicle-only SARC0003 (SHA-256 prefix 1bc2d0433c72) confirms dd720568 as the only Taken flag, 375f5d10 as the only task with progress 1, and Gauntlet preset discovery 9ba7d70c at flag 3. All three tasks remain unresolved.

June Warehouse safe-only SARC0003 (SHA-256 prefix 197185d5c60b) shows only `b6fb4e0f` taken and only `62f59685` (koltworksafe) at progress 1 and resolved. The safe is slot 2 here and slot 1 in the reference save. Fishing Shacks SARC0003 (SHA-256 prefix 124f1f817222) has one Taken slot `111243ee`, one resolved task `2c63ad9b` at progress 1 and Kingfishers W-22 kit `0cb1ac53` at state 15 in the unlock list. Both character inventories contain the kit. Weed Grow and Vespucci Mansion each have four found and three populated labels. Toggling a linked flag preserves the extra count without creating a fourth slot. Inventory ownership, map state and Enterprises task resolution are separate.

## Key loot task matches

All 25 internal names hash to the task IDs stored under the matching Enterprises owner. The display names come from the supplied loot breakdown. Each site has one task per listed type except for the two pairs of safes. The Mill Station tasks use the internal location name Graffiti Lab. The two Mill Station names were recovered by hashing candidate strings and checking the saved IDs. The other 23 names were in the merged hash list.

| Hideout | Task hash | Internal name | Loot |
|---|---|---|---|
| Fishing Shacks | `2c63ad9b` | `fishingshacksuniqueweapon` | Kingfishers W-22 |
| June Warehouse | `62f59685` | `koltworksafe` | Safe |
| Weed Grow | `81a945f4` | `m7weedgrowfindweapon` | Marabunta Grande Type 9 SMG |
| Weed Grow | `5b7d3198` | `m7weedgrowfindvehicle` | Albany Verdant Buccaneer |
| Weed Grow | `98716d44` | `m7weedgrowopensafe` | Safe |
| Weed Grow | `d4144a19` | `m7weedgrowwarehousesafe` | Warehouse safe |
| Industrial Weed Grow | `912d0830` | `industrialweedgrowuniqueweapon` | Chronic Vatra |
| Industrial Weed Grow | `8c8b252d` | `industrialweedgrowuniquevehicle` | Vapid Cultivator Sandking |
| Industrial Weed Grow | `bc990401` | `industrialweedgrowsafe` | Office safe |
| Hog Stars Garage | `e1d1ffbe` | `carwashuniqueweapon` | Final Chapter Shortstraw Shotgun |
| Hog Stars Garage | `375f5d10` | `carwashuniquevehicle` | Bravado Devil's Rope Gauntlet |
| Hog Stars Garage | `e7a57fa9` | `carwashsafe` | Garage office safe |
| Sound4Sound Studio | `1e41eb1b` | `recordingstudiouniqueweapon` | San4San K17 Pistol |
| Sound4Sound Studio | `57a15e80` | `recordingstudiovehicle` | Buckingham Bourbon Windsor |
| Sound4Sound Studio | `a803df63` | `recordingstudiosafe` | Recording room safe |
| Mill Station Radar Base | `6f7b4ead` | `graffitilabshotgun` | Hostile Super400 Shotgun |
| Mill Station Radar Base | `4a78efa9` | `graffitilabsafe` | Office safe |
| Leonida Carrier Warehouse | `c71099d7` | `weaponsexportuniqueweapon` | GRX 556 Assault Rifle |
| Leonida Carrier Warehouse | `0dfe598f` | `weaponsexportuniquevehicle` | Canis Gunrunner Kamacho |
| Leonida Carrier Warehouse | `e882001f` | `weaponsexportuniquewatchcollectible` | Crowex Octane Midas |
| Leonida Carrier Warehouse | `e2f46dde` | `weaponsexportuniquesafe` | Office safe |
| Vespucci Mansion | `40b5d76a` | `cmp_drgkp_uniqueweapon` | Kingpin Heathen Assault Rifle |
| Vespucci Mansion | `37d50f8d` | `cmp_drgkp_uniquevehicle` | Progen Royal Ruby Emerus |
| Vespucci Mansion | `c6e7fcb8` | `cmp_drgkp_armorysafe1` | Armoury safe 1 |
| Vespucci Mansion | `b48f5807` | `cmp_drgkp_armorysafe2` | Armoury safe 2 |

### Industrial Weed Grow vehicle

The development save stores the Cultivator Sandking at Stockyard garage, spot 1. Its model is `5255a737` (sandkingxt), garage preset `57a00fa1` (sandkingxt_cmp_ind_weed_grow_preset1), and discovery key `2c01994c` (vehiclepreset_sandkingxt_cmp_ind_weed_grow_preset1). The vehicle task is `8c8b252d`. The generic label `06986915` occurs at 14 hideouts. Only the combination of owner `4b3cabc3` and this vehicle label identifies this site's vehicle type.

