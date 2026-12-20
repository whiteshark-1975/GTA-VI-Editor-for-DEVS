# 35 — Base vehicles by category

### Driving at discovery

A confirmed base model missing from vehicle memory can be added as discovered (flag 1) or discovered and driven (flag 3). The two choices share a single pending record. Clearing Driven leaves discovery staged. Clearing discovery cancels both. Existing flag 1 and 3 entries keep discovery when Driven changes. Count only one discovery per new model. A mixed batch uses engine order and the same page counters, checklist and tracker updates as ordinary discovery. Duplicate conflicting choices fail before writing.

The filters use applied records. Found, not driven requires flag 1. In garage inventory matches model IDs including stored vehicles and shows a location when recorded. A saved car does not prove a discovery, or the reverse. Kit collection is independent. A missing standalone preset does not imply a verified base discovery action.


Every base vehicle on the home Vehicles page, with the library hash. Standout sets are not in this list.

The original rows include model hashes. Use [discovery keys](sections/vehicles/discovery-keys.tsv) for the compendium. Rental Bus, Transgressor, Streamer, Furrow and CB69 use separate keys. A model in this chapter does not guarantee a Progress entry.

Home names: `data/vehicles.json`. Hashes: `engine/garagedata.py` and `engine/vehicles_compendium.py`.

## Progress coverage audit · 17 December 2026

The release and shared sample SARC0001 each contain all 277 base discoveries (157 cars, 29 bikes, 28 watercraft, 16 aircraft, 47 service) and all 281 distinct standout presets across 25 groups. The sets are disjoint. All 558 entries have discovery flag 1 or 3. Seven additional vehicle records sit outside these menus. Four are separate model hashes for Transgressor, Streamer, Furrow and CB69. The others are Police Maverick, Police Lowline and `swampblaster` (`1c09f715`).

Gone Fishing V01 tested DZY, Police Buffalo and '70 Reclaimer Tow. Their model hashes match JOAAT of `dzy`, `buffalo_police` and `reclaimertow` respectively. All three are absent from both complete saves. Adding those hashes with discovery flag 1 increased the test save from 17 to 20 records. The initial check and recheck both showed zero new Progress entries. The test left counters unchanged and included no positive control. Keep these as model references outside the Progress totals. No menu entries are missing.

The in-game breakdown matched all 17 baseline records in V01. There were 11 cars, 1 bike, 2 watercraft, 1 aircraft, 1 service vehicle (Taxi) and 1 standout. The only standout was Devil’s Rope Gauntlet from Hog Stars Garage, independently corroborating preset `9ba7d70c` (flag 3, discovered and driven).

## Sedans

| Name | Model | Hash |
|------|-------|------|
| Obey Animus | animus | `b98738f8` |
| Karin Asterope GZ | asterope2 | `d3d366b1` |
| Bravado Bogan | bogan | `ff2cd77b` |
| '07 Bravado Buffalo | buffalo | `edd516c6` |
| '19 Bravado Buffalo | buffalo6 | `36f2d2cf` |
| Dinka Chavos XS | chavosxs | `16186345` |
| Albany Emperor '85 | emperor | `d7278283` |
| Karin Feroci '98 | feroci | `3a196cea` |
| BF Greta | greta | `edb3aebd` |
| '92 Willard Grouse | grouse | `7eaac5f4` |
| '80 Declasse Impaler | impaler6 | `f55d2f7a` |
| '29 Declasse Impaler | meritlx | `8a6354b8` |
| '95 Declasse Impaler SZ | impaler5 | `e3788bb1` |
| Karin Intruder | intruder | `34dd8aa1` |
| Ocelot Jugular | jugular | `f38c4245` |
| Vapid Lowline | lowline | `57a536c6` |
| '71 Declasse Parkland | parkland | `615872f5` |
| Schyster PMP 700 | pmp700 | `20fe4623` |
| Albany Primo | primo | `bb6b404f` |
| Coil Raiden | raiden | `a4d99b7d` |
| Benefactor Schafter S | schafters | `cff986eb` |
| Vapid Stanier '98 | stanier | `a7ede74d` |
| Vapid Stanier G2 | stanierg2 | `33f2dea5` |
| Dinka Sugoi | sugoi | `3adb9758` |
| '61 Sirius Sungrazer | sungrazer | `cc891feb` |
| Obey Tailgater S | tailgater2 | `b5d306a4` |
| Willard Transient | willard | `fe77eae6 (model 737daec2)` |
| Albany V-STR | vstr | `56cdee7d` |
| '85 Schyster Woodland | woodland | `dcbe2e3f` |

## Muscle

| Name | Model | Hash |
|------|-------|------|
| '65 Albany Buccaneer | buccaneer | `d756460c` |
| '55 Declasse Bobcat 500 | declasse500 | `0443b4f4` |
| '72 Declasse Tulip | tulip | `56d42971` |
| '65 Dundreary Chino | chino | `14d69010` |
| '64 Invetero Coquette | coquette2 | `3c4e2113` |
| Vapid Dominator | dominator | `04ce68ac` |
| Vapid Dominator ASP | dominator7 | `196f9418` |
| Vapid Dominator GT | dominator9 | `e5b3aca1` |
| '65 Vapid Dominator | dominatorclassic | `e2234987` |
| '59 Albany Devanity | devanity | `fa9d4065` |
| '70 Vapid Ganado | ganado | `cb84df29` |
| Bravado Gauntlet Hellfire | gauntlet4 | `734c5e50` |
| '69 Bravado Gauntlet Custom | gauntlet5 | `817afaad` |
| '50 Albany Hermes | hermes | `00e83c17` |
| '77 Albany Manana | manana | `81634188` |
| '77 Imponte Phoenix | phoenix | `831a21d5` |
| '72 Declasse Picador | picador | `59e0fbf3` |
| '56 Vapid Slamvan | slamvan | `2b7f9de3` |
| '68 Classique Stallion | stallion | `a6a7128a` |
| '78 Declasse Tulip M-100 | tulip2 | `1004eda4` |
| '74 Declasse Vamos | vamos | `fd128dfd` |
| Declasse Vigero ZX Convertible | vigero3 | `1635c007` |
| '67 Declasse Yosemite | yosemite | `6f946279` |
| '55 Vapid Stanier | stanier55 | `2bd3b846` |
| '72 Schyster Deviant | deviant | `4c3fff49` |
| '67 Sirius Transgressor | transgressor | `59b35f0c` |

## Coupes

| Name | Model | Hash |
|------|-------|------|
| Declasse Akane | akane | `8777ee43` |
| Übermacht Apoc | zion2 | `b8e2ae18` |
| '93 Dundreary Arcturus | arcturus | `32f45821` |
| Dinka Blista '85 | blista2 | `3dee5eda` |
| Übermacht Cypher | cypher | `68a5d1ef` |
| Obey 8F Drafter | drafter | `28eab80f` |
| Annis Elegy '90 | elegy | `0bba2261` |
| Fathom FR36 | fr36 | `e43c11e5` |
| '85 Karin Futo | futo | `7836ce2f` |
| '32 Vapid Hustler | hustler | `23ca25f2` |
| '90 Willard Lasso | lasso | `2a083060` |
| Ascot Paragon | paragon | `e550775b` |
| Maibatsu Penumbra | penumbra | `e9805550` |
| '97 Maibatsu Penumbra FF | penumbraff | `d3be5f0c` |
| Imponte Ruiner '82 | ruiner | `f26ceff9` |
| Benefactor Schutzen | schutzen | `34cfa6fa` |
| Emperor Vectre | vectre | `a42fc3a5` |
| Buckingham Windsor Drop | windsor2 | `8cf5cae1` |

## Sports

| Name | Model | Hash |
|------|-------|------|
| '64 Declasse Mamba GT | mambagt | `63171d46` |
| '85 Ubermacht Sentinel | sentinelclassic2 | `fc878c91` |
| '88 Pfister Comet | cometretro | `c189e231` |
| Bravado Banshee | banshee | `c1e908d2` |
| Emperor Sultan | sultan | `39da2754` |
| Grotti Carbonizzare | carbonizzare | `7b8ab45f` |
| Invetero Coquette | coquette | `067bc037` |
| Invetero Coquette D10 | coquette4 | `98f65a5e` |
| Pfister Comet S2 | comet7 | `440851d8` |
| Pfister Neon | neon | `91ca96ee` |
| Benefactor Schafter V12 | schafter3 | `a774b5a6` |
| Pfister Growler | growler | `4dc079d7` |
| Reynolds Kit Car | wymankitcar | `070da056` |

## Supercars

| Name | Model | Hash |
|------|-------|------|
| '95 Grotti Cheetah | cheetah2 | `0d4e5f4d` |
| '96 Pegassi Infernus | infernus2 | `ac33179c` |
| Grotti Itali RSX | italirsx | `bb78956a` |
| Pegassi Tempesta | tempesta | `1044926f` |
| Pegassi Vitello | vitello | `78529595` |
| Piccia Furia | furia | `3944d5a0` |
| Progen Emerus | emerus | `4ee74355` |
| Truffade Thrax | thrax | `3e3d1f59` |
| Granforma Zorrusso | zorrusso | `d757d97d` |

## SUVs

| Name | Model | Hash |
|------|-------|------|
| '82 Canis Crawler | crawler | `cf37bcc3` |
| '95 Annis Hellion | hellion | `ea6a047f` |
| Benefactor Dubsta | dubsta | `462fe277` |
| Buckingham Jubilee | jubilee | `1b8165d3` |
| Gallivanter Baller ST-D | baller8 | `cc8a305c` |
| Pegassi Toros | toros | `ba5334ac` |
| Ubermacht Rebla GTS | reblagts | `d77e5276` |
| Vapid Aleutian | aleutian | `fdaebf27` |
| Vapid Montagne XL | montagnexl | `16c43d15` |
| Pfister Astron | astron | `258c9364` |
| Gallivanter Baller | baller2 | `08852855` |
| Declasse Granger 3600LX | granger3600lx | `1677cbb9` |
| Declasse Granger | granger | `9628879c` |
| Dundreary Landstalker XL | landstalker2 | `ce0b9f22` |
| Albany Cavalcade XL | cavalcade3 | `c29f8f4e` |
| Benefactor XLS | xls | `47bbcf2e` |
| Bravado Dorado | dorado | `d2389392` |
| Bravado Gresley XT | gresleyxt | `d7c7b446` |
| Canis Kamacho | kamacho | `f8c2e0e7` |
| Canis Mesa | mesa | `36848602` |
| Karin Allander | allander | `e8ee6ce3` |
| Vapid Montagne | montagne | `e1b7c320` |
| Vapid Riata | riata | `a4a4e453` |

## Pickups

| Name | Model | Hash |
|------|-------|------|
| '95 Bravado Bison 900 | bison900 | `ab092c04` |
| Declasse Yosemite 1500 | yosemite1500 | `8ef5e388` |
| Karin Contender | contender | `28b67aca` |
| Vapid Reclaimer | reclaimer | `39dd8bb8` |
| Bravado Bison | bison | `fefd644f` |
| Declasse Bobcat XL '84 | bobcatxl | `3fc5d440` |
| Vapid Caracara 4x4 | caracara4x4 | `f3a5f200` |
| Karin Rebel '84 | rebel | `b802dd46` |
| Vapid Sandking XL | sandking_4dr | `ddc0337e` |
| '70 Vapid Reclaimer | reclaimerclassic | `b9ab1496` |
| '81 Declasse Walton | walton | `62d848c4` |
| '86 Declasse Rancher | rancher | `52db01e0` |
| Bravado Bison 1800 | bison1800 | `17b17bf8` |
| Bravado Bison 3800 | bison3800 | `50a8bee2` |
| Vapid Montagne Pickup | montagnepu | `4e393796` |
| Vapid Sandking XT | sandkingxt | `5255a737` |

## Off-road

| Name | Model | Hash |
|------|-------|------|
| '77 BF Bandito | bandito | `0b6cd7a4` |
| '67 Vapid Dominator Buggy | dominatorbuggy | `e0011fc7 (model fe6d9e0b)` |
| Mer-Can Blast | blast | `194c4397` |
| '73 BF Injection | bfinjection4 | `44546439` |
| Vapid Marshall | marshall | `49863e9c` |
| Mer-Can Outlaw | outlaw | `185e2ff3` |
| Bravado Swamp Blaster | swamp | `12516aec` |
| HVY Wastelander | wastelander | `8e08ec82` |

## Vans

| Name | Model | Hash |
|------|-------|------|
| '78 Osprey Journey | journey | `f8d48e7a` |
| '79 Bravado Youga XL | yougaxl | `1779bdf3` |
| '98 Declasse Burrito | burrito | `afbb2ca4` |
| Brute Boxville | boxville | `898eccea` |
| Vapid Rumpo | rumpo | `4543b74d` |
| Vapid Speedo | speedo | `cfb3870c` |
| Bravado Youga '74 | youga2 | `3d29cd2b` |
| Vapid Shuttle | shuttle | `875550ce` |
| Vapid Shifter | shifter | `ae679517` |
| Benefactor Spritz | spritz | `5f1cde43` |
| Bravado Sojourn | minivan | `ed7eada4` |
| Karin Vivanite | vivanite | `ae2cc02a` |
| Willard '83 Moocher | moocher | `3e5dc117` |
| Willard '95 Trotter | trotter | `11598105` |

## Bikes

| Name | Model | Hash |
|------|-------|------|
| '72 Dinka Enduro | enduro | `6882fa73` |
| Maibatsu Boomazoom | mobilityscooter | `b16e0de6 (model a9cd7aa5)` |
| Maibatsu Manchez | manchez | `a5325278` |
| Maibatsu Sanchez | sanchez | `2ef89e46` |
| Nagasaki Carbon RS | carbonrs | `00abb0c0` |
| Nagasaki SFB 1000 | sfb1000 | `4e4efe36` |
| Principe Alvino V1 | alvinov1 | `2d6d913b` |
| Tuff BMX | bmx | `43779c54` |
| Western Nightblade | nightblade2 | `4b70d427` |
| Western Zombie Bobber | zombieb | `de05fb87` |
| Nagasaki Street Blazer | blazer4 | `e5ba6858` |
| Dinka Double-T | double | `9c669788` |
| Principe Esskey | esskey | `794cb30c` |
| Dinka Verus | verus | `11cbc051` |
| Blade 500 | blade500 | `3c7261b2` |
| Del Perro Erode | erode | `7324e3d9` |
| Del Perro Scorcher | scorcher | `f4e1aa15` |
| LCC Avarus | avarus | `81e38f7f` |
| Nagasaki Nimbe | nimbe | `a91f52d1` |
| Shift-E Fan-E | eboost | `015e402d` |
| Taci Ragno | ragno | `8a7c7ac3` |
| Walter Cruiser | cruiser | `1aba13b5` |
| Western Sovereign 107 | sovereign107 | `0aaa8b43` |

## Watercraft

| Name | Model | Hash |
|------|-------|------|
| Airboat 09 | airgator | `e54c8bcf (model 32e37f93)` |
| Bombora S23 CCS | bombora | `1b0b0c83 (model 270b486f)` |
| Crest Kayak | kayak | `e593f7e3` |
| Shitzu Squalo | squalo | `17df5ec2` |
| Speeder 700 GT | speeder700gt | `7c0d5fbd` |
| Rugger Hemming | hemming | `4912da6a` |
| Rugger Cretacean | cretacean | `68874308` |
| Lure Predator L20S | skivvy | `928c8bbc` |
| Hulls Pontoon | pontoon | `220b7718` |
| Seashark Hydroblast | seashark | `345b8f37 (model c2974024)` |
| Calder Torlan | torlan | `aa8e730d` |
| Calder Yakuruna | yakuruna | `c50e1fdc` |
| Clarion | clarion | `69f61675` |
| Dingus Como | dinghy | `3d961290` |
| Dingus Nepa | nepa | `8c308d16` |
| Hulls Sea Enchantress | seaenchantress | `7d7c88c0 (model 65ec9656)` |
| Lure Predator L35P | lurepredator | `ba1a380d (model 8332a49a)` |
| Nagasaki Tao | tao | `bdfea41a` |
| Rugger Fortune | fortune | `255fc509` |
| Rugger Rhode | rhode | `f219af13` |
| Seashark Azure | azure | `b66ead61` |
| Seashark Sedna | sedna | `e36b87a2` |

## Aircraft

| Name | Model | Hash |
|------|-------|------|
| Bottcher 015A | jet2 | `8e6971d3` |
| Bottcher 020 | jet | `3f119114` |
| Lapwing 300-H | duster2 | `05071b2d` |
| Decker Crake | crake | `aae49679` |
| Mammoth Dodo | dodo | `ca495705` |
| Bottcher Duster | duster | `39d6779e` |
| Lapwing Mallard | mallard | `8c0b8052` |
| Lapwing Mammatus | mammatus | `97e55d11` |
| Buckingham Maverick | maverick | `9d0450ca` |
| Lapwing Nimbus | nimbus | `b2cf7250` |
| Nagasaki Sea Sparrow | seasparrow | `d4ae63d9` |
| Buckingham Shamal | shamal | `b79c1bf5` |
| Lapwing Streamer 216-C | 216cstreamer | `8316534f` |
| Buckingham SuperVolito | supervolito | `881b4b5a (model 2a54c47d)` |
| Buckingham Swift | swift | `ebc24df2` |
| Buckingham Volatus | volatus | `920016f1` |

## Trucks

| Name | Model | Hash |
|------|-------|------|
| '81 Jobuilt Phantom Custom | phantom3 | `0a90ed5c` |
| Interstate Benson '97 | benson | `7a61b330` |
| Vapid Guardian TX2 | guardiantx2 | `70cb15b3` |
| Maibatsu Mule | mule | `35ed670b` |
| '80 Interstate Yankee | towtruck | `b12314e0` |
| Declasse D7700 | tiptruck | `02e19879` |
| MTL Packer | packer | `21eee87d` |

## Utility

| Name | Model | Hash |
|------|-------|------|
| HVY Airtug | airtug | `5d0aac8f` |
| Maibatsu Caddy | caddy | `44623884` |
| '82 Maibatsu Caddy | caddy2 | `dff0594c` |
| Vapid '32 Golfer | golfcarthotrod | `77f52591` |
| Lifta | forklift | `58e49664` |
| Brute Ripley | ripley | `cd935ef9` |
| Brute Taco Van | taco | `744ca80d` |
| TH42 Telehandler | telehandler | `5dbbf4ba` |
| '80 Interstate Yankee | towtruck | `b12314e0` |

## Emergency

| Name | Model | Hash |
|------|-------|------|
| Declasse Ambulance | ambulance | `45d56ada` |
| Interstate Ambulance | ambulance2 | `d09e6bcd` |
| Hauners Brigade | brigade | `5a9ec131` |
| MTL Pumper | firetruk2 | `65bca221` |
| Dingus Garda | coastguard | `f0e46aee` |
| Brute Police Riot | riot | `b822a1aa` |
| '99 Interstate Stockade | stockade | `6827cf72` |

## Military

| Name | Model | Hash |
|------|-------|------|
| Hauners APC | apc | `2189d250` |
| Bottcher Buzzard | buzzard | `2f03547b` |
| Hauners Cargobob | cargobob | `fcfcb68b` |
| Hauners P-996 Lazer | lazer | `b39b0ae6` |
| '92 Mammoth Patriot | patriot3 | `d80f4a44` |
| Hauners Rhino Tank | rhino | `2ea68690` |
| Hauners Ridgway | ridgway | `45990315` |
| Buckingham Valkyrie | valkyrie | `a09e15fd` |

## Industrial

| Name | Model | Hash |
|------|-------|------|
| HVY Bulldozer | bulldozer | `7074f39d` |
| MTL CR5013 | crane | `5e2e6cb6` |
| Dump | dump | `810369e2` |
| B3000 Excavator | digger | `a63b5647 (model 0bee388d)` |
| Stanley Furrow TC 2350 | furrowtc2350 | `375e35b9` |
| '99 Jack Sheepe Fieldmaster | tractor2 | `843b73de` |

## Transport

| Name | Model | Hash |
|------|-------|------|
| Whiffler Airport Bus | airbus | `4c80eb0e` |
| Whiffler Bus | bus2 | `f57463bb` |
| Whiffler Dashound | coach | `84718d34` |
| Brute Rental Bus | rentalbus | `be819c63` |
| Hulls Seacab | seacab | `9a0dc77f` |
| Taxi |  | `865b7f60` |

## Not in Progress library

| Name | Model | Hash |
|------|-------|------|
| Inflatable Flamingo | inflatableflamingo | `b91f76b2` |
| Benefactor Shafter V12 | schafter3 | `a774b5a6` |
| Venturas Blvd Elegy | elegy | `fdc63d86` |
| Grandforma Zorrusso | zorrusso | `d757d97d` |
| Benefactor Pubsta | dubsta | `462fe277` |

Same car, different home-page spelling: Pubsta is Dubsta, Shafter V12 is Schafter V12, Grandforma is Granforma. '29 Declasse Impaler is the '20 Impaler (`meritlx`). Astra and Save Garage have no '29 model, and the '80 and '95 Impalers are already other rows.

Venturas Blvd Elegy is the standout kit `fdc63d86` on the elegy. The base '90 Elegy stays `0bba2261`.

The garage file labels both ambulances Ambulance. Astra names `ambulance` Declasse and `ambulance2` Interstate.

## Engine models the home page does not list

| Category | Model | Game name | Hash |
|----------|-------|-----------|------|
| SUVs | riataclassic | '70 Riata | `457926d1` |
| Pickups | bison4 | '95 Bison | `a5be6c3c` |
| Bikes | aphid | Aphid | `afca1a4f` |
| Bikes | cliffhanger | '72 Cliffhanger | `17420102` |
| Bikes | crusher | Crusher | `20898aff` |
| Bikes | fcr | FCR 1000 | `25676eaf` |
| Bikes | lectro | Lectro | `26321e67` |
| Bikes | lombike | Lombike | `4ec25b53` |
| Bikes | tribike | Aerobike | `4339cd69` |
| Bikes | pulsebike | Pulsebike | `0535315e` |
| Watercraft | calder | CB69 | `6c2bb75f` |
| Watercraft | dibnah | Dibnah | `50f2d941` |
| Watercraft | flatdeck | Flatdeck | `0273c534` |
| Watercraft | marquis | Marquis | `c1ce1183` |
| Watercraft | shasa | Shasa | `5f677ec0` |
| Aircraft | dzy200 | DZY 200 | `c9c60901` |
| Aircraft | dzy80 | DZY 80 | `635d0e90` |
| Aircraft |  | DZY | `b18b6fb0` |
| Aircraft | polmav | Police Maverick | `1517d4d9` |
| Police |  | Police Buffalo | `48434af0` |
| Police |  | '70 Reclaimer Tow | `6e7590fc` |
| Police |  | Police Lowline | `7fc98542` |
| Police | montagne_police | Police Montagne | `9d45fc69` |
| Trucks | biff | Biff | `32b91ae8` |
| Trucks | hauler | Hauler | `5a82f9ae` |
| Trucks | iota | Iota | `2954a08a` |
| Trucks | mb210 | MB2-10 | `9c46d824` |
| Trucks | rubble | Rubble | `9a5b1dcc` |

`bison4` is the police '95 Bison. The home-page '95 Bison 900 is `bison900` `ab092c04`.

Blank Model cells preserve the source table. See the coverage audit above for the three tested model strings. Police Lowline `7fc98542` is present in vehicle discovery memory under the name `lowline_police`.

Astra also has rail stock and trailers. They are not garage cars, so they are not in this table.

## Driving stunts and model history

Vehicles → Driving history → Driving stunts edits four shared records for Wheelie (wheelie), Stoppie (stoppie), Two-wheel driving (twowheel) and Vehicle jump (vehiclejump). Each has longestdist and totaldist as floats, longesttime and totaltime as int64. Times use whole saved units and retain full integer precision. The physical units have not been verified. See [Driving fields](sections/vehicles/driving-fields.tsv) for game addresses.

Sort models by travel time, either character's driving time, distance, top speed or modifications. The Owned now filter reads the saved ownership flag. Driving time recorded checks for positive travel time or either player's positive driving time. Neither filter establishes what is parked in Garage.
