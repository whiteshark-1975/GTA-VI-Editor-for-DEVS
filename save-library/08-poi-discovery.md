# 08 — Map Discovery POIs

Hash list also: `generated/discovery-categories.json` (73 categories).

## How to

The Discovery section stores per-category knowledge bits and a list of fully discovered categories.
Completing a category reveals its map pins.

Stunt categories should stay consistent with per-stunt stats (`numfound` / completion counters).

Gang categories relate to gang ops — see gangs.md.

## Stunt category ids

| Id | Label | Size |
|----|-------|-----:|
| `07b59c95` | Stunt jumps | 130 |
| `ec841e35` | Base jumps | 25 |
| `0f25b442` | Under the bridge | 202 |
| `c8c1866f` | Knife flights | 40 |

## place (28)

| Id | Label |
|----|-------|
| `3a15db98` | Banks |
| `973f529a` | Barbers |
| `ce2c423e` | Bargain stores |
| `80409109` | Bars |
| `9978380b` | Car washes |
| `c2286f01` | Clothing stores |
| `0a1d2e2d` | Convenience stores |
| `359a0e32` | Delis |
| `8c1a765c` | Drive-thrus |
| `049177fe` | Electronics stores |
| `e69efb52` | Fast food drive-thrus |
| `a3855b81` | Fast food restaurants |
| `19b39fbd` | Food counters |
| `aa91f7c1` | Food trucks |
| `6a0bf12f` | Gas stations |
| `047430ea` | Gyms |
| `d85c6e4d` | Jewelry stores |
| `fcc7049b` | Kiosks |
| `f2d189b2` | Liquor stores |
| `b8650d01` | Loan stores |
| `8515596a` | Nightclubs |
| `ae8a0040` | Pawn shops |
| `51029d88` | Pawn shops (weapons) |
| `3da6786c` | Pay 'n' Spray |
| `b68e74bd` | Shoe stores |
| `ff992f08` | Shooting ranges |
| `6ddc7642` | Souvenir shops |
| `43d760cb` | Tattoo parlors |

## collectible (6)

| Id | Label |
|----|-------|
| `570bff9c` | Ahol street art |
| `007b0d05` | Basketball hoops: Kelly County |
| `d6327067` | Basketball hoops: Leonard County |
| `08957af2` | Basketball hoops: Lummox County |
| `3b81b871` | Basketball hoops: Mariana County |
| `7cb6fc16` | Basketball hoops: Vice-Dale County |

## gang (9)

| Id | Label |
|----|-------|
| `3a6b47cb` | Final Chapter |
| `d3044985` | Fronts |
| `0f9c45d3` | Gang 0f9c45d3 |
| `9386ea4c` | Gang 9386ea4c |
| `7f850cc4` | Kingfishers |
| `15ec0179` | Kolt & Associates |
| `0869eb84` | La Polilla Negra |
| `10710633` | Other criminals |
| `4bb8431d` | San4San |

## stunt (4)

| Id | Label |
|----|-------|
| `ec841e35` | Base jumps |
| `c8c1866f` | Knife flights |
| `07b59c95` | Stunt jumps |
| `0f25b442` | Under the bridge |

## unknown (27)

| Id | Label |
|----|-------|
| `e4c5d48d` | Ambient bars? (barambient, unconfirmed) |
| `908033a2` | Barbers and makeup? (barbermakeup, unconfirmed) |
| `018c64b6` | Category 018c64b6 (4 locations) |
| `200384af` | Category 200384af (99 locations) |
| `286fa610` | Category 286fa610 (10 locations) |
| `2cddda1c` | Category 2cddda1c (287 locations) |
| `453c1e7c` | Category 453c1e7c (25 locations) |
| `48d6f312` | Category 48d6f312 (6 locations) |
| `49729722` | Category 49729722 (8 locations) |
| `55862f48` | activityloc_fishinghotspots (35) |
| `5a5d0eac` | Category 5a5d0eac (127 locations) |
| `71e580f6` | Category 71e580f6 (48 locations) |
| `741cf5a0` | Category 741cf5a0 (2 locations) |
| `78f795d4` | Category 78f795d4 (6 locations) |
| `809630e3` | Category 809630e3 (4 locations) |
| `83444fce` | Category 83444fce (6 locations) |
| `96da0717` | Category 96da0717 (2 locations) |
| `96ea6837` | Category 96ea6837 (46 locations) |
| `9913b201` | Category 9913b201 (13 locations) |
| `be77c0fd` | Category be77c0fd (9 locations) |
| `c5a7de66` | Category c5a7de66 (2 locations) |
| `c5c374dc` | Category c5c374dc (188 locations) |
| `dd94c23e` | Category dd94c23e (5 locations) |
| `f2011a8f` | Category f2011a8f (4 locations) |
| `fab2dbe2` | Category fab2dbe2 (168 locations) |
| `20cee0c9` | Faux shops? (fauxshops, unconfirmed) |
| `a452f0bf` | piplocation (122), exact membership unverified |

### WAiNK POI rule

The merged names reproduce both discovery hashes. The 35 fishing hotspot bits must stay out of WAiNK edits. The relationship between individual scans and piplocation bits is unverified. See [the scan review](14-discovery-map.md#waink-scan-review).
