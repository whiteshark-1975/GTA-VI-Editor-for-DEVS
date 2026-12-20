# 10b — Magazines, watches, flamingos, doubloons, hoops, Ahol

Named UniqueCollectibles sets from `collectibles2` (not the unidentified pool).

## Catalog

`generated/collectibles2-named-sets.json`

| Set | Count | File field |
|-----|------:|------------|
| Magazines | 11 | `MAGAZINES` |
| Magazine unnamed | 1 | `MAGAZINE_UNNAMED` |
| Watches | 34 | `WATCHES` |
| Mag styles | 39 | `MAGSTYLES` |
| Flamingos | 125 | `FLAMINGOS` |
| Book swaps | 7 | `BOOKSWAPS` (experimental) |
| Wyman cars | 5 | `WYMAN` — **neverTouch** in explore |
| Kenton treasures | 30 | `KENTON_TREASURES` |
| Gold doubloons | 99 | `GOLD_DOUBLOONS` |
| Hoops | 100 | `HOOPS` (+ `hoops-county.json`) |
| Ahol street art | 112 | `AHOL` |

## Apply

Via `collectibles2.apply` categories `magazines` / `watches` / … with required `watch_items: 'skip'` (garments not auto-given). Mag style unlocks: experimental repairs + `magstyleunlocks`.

Flamingos / bookswaps need `experimental` opt-in in choice.

## High Rollerz

During card Run 18 the player reported reading High Rollerz around stop 12 (Noah Marcus, Silver). The only changed UniqueCollectibles U entry was `collectiblemagazinewealth` (`0xdbbb16b1`, engine topic `wealth`), from `(0, 0)` to `(1, 5)`. This supports the display name association. The entry does not establish a timestamp or a magazine location. All 14 new linked ClearData props were cards. Keep the magazine separate from Noah’s card GUID.

The player reports that magazine markers remain visible after reading. In Run 18, no retained GUID changed its linked ClearData payload. Track **Read** from the magazine entry independently of map visibility. No magazine-specific ClearData link was observed in this comparison. Do not require a GUID to count a read, remove a marker automatically or add it to card cleanup. Other magazines may need separate evidence.
