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

## Map markers after pickup

Player observation: card and watch markers disappear after pickup. Magazine markers remain after reading. Weapon variant markers still need confirmation. Track inventory, physical pickup and marker visibility separately.

Run 16 added 15 card props and one other linked ClearData prop. The latter was `prop_am_excon_watch_blancgiroux_01a` (`0x4d59533840bd4c6d`), world GUID `0x9dbc627de84cdc5c`. The only changed UniqueCollectibles U entry was `watchblancgiroux001` (`0x7937bce7`) at 18:51:10 UTC. Leon Correo (Gold) followed 12 seconds later with a separate GUID about 12.1 metres away. This supports a watch pickup association. The field controlling marker visibility has not been isolated.
