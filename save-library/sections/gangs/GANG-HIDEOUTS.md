# Gangs • Hideout breakdown

39 counted hideouts with 94 key loot slots. The Ultimate Edition row is separate. Names describe the saved loot flags. A Taken tick does not prove inventory ownership or task resolution.

## Saved discovery flag

The map discovery bit is `FS_DISCOVERED` (0x200). The enterprise status bit is `ST_DISCOVERED` (0x10). Read both by the exact site ID and preserve a missing record as unknown. Compare the individual flags with the Stats Boolean to show a discrepancy. The engine's broader sync check also considers clearance and hits, so it cannot identify a discovery mismatch by itself. Neither discovery bit indicates whether an individual item was disclosed.

The advanced checkbox edits only the Boolean Stats record for this hideout owner, base `ganglocationdiscovered`, qualifier zero. Check the owner and stored value again before applying. Missing or duplicate records have no editable checkbox. This does not discover a map icon, change enterprise status or increase a gang total. When these records disagree the existing clearance guard can block completion. Apply a flag correction separately from linked loot or clearance edits at that site.

The library lists Hits under `successfulhits`, Key loot found under `uniqueitemsfound` and Cleared under `ganglocationcleared`. Taken uses the numbered enterprise slot qualifier. The slot is independent of task order. Keep using the editor's linked operations for these controls.

## Kingfishers

| Hideout | Key loot |
|---|---|
| Fishing Shacks | Kingfishers W-22 Small Game Rifle |
| Sunrise RV Park | Kingfishers Akulus Revolver · Office Safe · Dock Warehouse Safe |
| Manatee Motel | Motel Room Safe · Kingfishers Laird 350 Sniper Rifle |

## Kolt & Associates

| Hideout | Key loot |
|---|---|
| Kingpin Bowling | Office Safe · Crowex Octane 'Orca' · Gutterball Moreland 850 Shotgun |
| June Warehouse | Safe · Kolt & Associates Vatra SMG · Vapid Truth & Justice Caracara |
| La Cascara Motel | Vapid Firebug Dominator · Scrapper VF5C SMG · Lieutenant Room Safe |
| Brooks Boatworks | Vapid Smuggler Caracara · Warehouse Safe · Clunker 556 Assault Rifle · Office Safe |
| Stash House | Kolt & Associates 556 Assault Rifle · Closet Safe |

## M7

| Hideout | Key loot |
|---|---|
| M7 Compound | Garage Safe · Albany Teniente Manana · Marabunta Grande KZ-59 Assault Rifle |
| Weed Grow | Rob the safe · Albany Verdant Buccaneer · Marabunta Grande Type 9 SMG |

## La Polilla Negra

| Hideout | Key loot |
|---|---|
| Palmer Fishing Warehouse | La Polilla Negra KZ-59 Assault Rifle · Crowex Octane 'Elite' · Safe |
| Watson Bay Safehouse | Canis Black Moth Kamacho · B&G Ark Royal Quantum · Safe · La Polilla Negra VF-G1 Assault Rifle |

## Final Chapter

| Hideout | Key loot |
|---|---|
| Farm Fix Meth Lab | Western Searing Zombie Bobber · Throttler Verro Shotgun · Office Safe |
| Biker Hideout | LCC Monarch Avarus · Ride Free H&L .38 Revolver · Rob the safe |
| Hog Stars Garage | Final Chapter Shortstraw Shotgun · Bravado Devil's Rope Gauntlet · Office Safe |
| Irons Building Supply | Safe · Final Chapter KVGA-12 Shotgun |

## San4San

| Hideout | Key loot |
|---|---|
| Sound4Sound Studio | Buckingham Bourbon Windsor · San4San K17 Pistol · Safe |
| La Perle Trap House | Pegassi Charred Toros · Chromium W-10 SMG |
| Illegal Sneaker Trade | Locked Safe |
| JanJak's Garage | Declasse Pink Gin Tulip · Garage Safe · San4San KZ-59 Assault Rifle |
| Parlor Apartments | San4San Gorse 425 Shotgun · Closet Safe |

## PTT Youngin$

| Hideout | Key loot |
|---|---|
| Southside Trap House | B&G Ark Royal Ashore |
| Kamar Devon Community Center | Novak Laurent Argonaut · PTT Youngin$ K17 Pistol |

## Guardia Brothers

| Hideout | Key loot |
|---|---|
| Saber Shipping Yard | Dundreary Cherry Bomb Chino · The Guardian ES18 Pistol · Office Safe |
| Casa Guardia | Crowex Ambassador · Upstairs Safe · Benefactor Nightlight Schafter · Guardia Brothers FRA Assault Rifle |
| Saber Shipping Facility | Guardia Brothers VF5 SMG · B&G Ark Royal Ashore · Office Safe |

## Other criminals

| Hideout | Key loot |
|---|---|
| Exotic Animals Front | Locked Safe |
| Mill Station Radar Base | Locked Safe · Hostile Super400 Shotgun |
| Industrial Weed Grow | Chronic Vatra SMG · Safe · Vapid Cultivator Sandking |
| Slator Towing Inc | Office Safe · Imponte Bloodbath Phoenix |
| Leonida Carrier Warehouse | Office safe · Crowex Octane Midas · GRX 556 Assault Rifle · Canis Gunrunner Kamacho |
| Cigar Import Front | Locked Safe |
| Chatfield Storage & Logistics | Progen Purple Drank Emerus · Quarter Mile ES9 Pistol · Office Safe |
| Ocean Beach Lab | Zodiac Nipper .38 Pistol · Locked safe |
| Vespucci Mansion | Progen Royal Ruby Emerus · Armory Safe · Kingpin Heathen Assault Rifle |
| Gas Station Meth Front | Safe |
| Walker Farm | Locked Safe |
| Backroom Weed Front | Locked Safe |
| Carter Mining Boathouse | Locked Safe |

## Ultimate Edition bonus

Illegal Goods Store (PTT Youngin$) • Large safe · Eris Fresh DSG SMG · Maibatsu Tropical Manchez

## Five additional task matches

| Hideout | Task ID | Internal name |
|---|---|---|
| Watson Bay Safehouse | `c9248bd0` | `safehouseuniquevehicle` |
| Ocean Beach Lab | `ecae35b5` | `cmp_ectsy_uniqueweapon` |
| Ocean Beach Lab | `49ca61a6` | `cmp_ectsy_safe` |
| Walker Farm | `de7594a6` | `mushroomgrowopensafe` |
| Carter Mining Boathouse | `2fb7076f` | `narcoboatsafe` |

Weed Grow and Vespucci Mansion each have two safe tasks and a single linked safe label. At Vespucci, [the both-safes save](GANG-LOOT.md#vespucci-mansion-and-leonida-carrier-warehouse) shows two resolved safe tasks, one Taken tick and a loot counter of two. Which safe triggers the tick remains unverified. Weed Grow was undiscovered in that save. The standard Moreland 850 at Hog Stars has no separate key loot flag.

## Evidence

The editor uses the save owner and slot label, English game text, the supplied hideout list and location references. The Chino description is PROG_VEHICLES_UNIQUE_POWER_11_DESC. Southside uses Blanc & Giroux label ee789964.

[Variants](https://www.powerpyx.com/gta-6-all-weapon-variants-locations/) · [Watches](https://gtadojo.com/guides/luxury-watch-locations) · [Southside](https://gta6ops.com/money/southside-trap-house/) · [Illegal Goods Store](https://gta6.tours/collectibles/ptt-youngin/mg-1091975-illegal-goods-store)
