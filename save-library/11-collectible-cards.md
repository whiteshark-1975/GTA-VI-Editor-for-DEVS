# 11 — Collectible cards (480 / 18 sets)

The editor now links the selected collectible IDs to pickup records when granting or marking cards found. **Bulk card progress → Record pickups for found cards** repairs an existing collection without changing ownership. Each transaction uses the [480-edition audit](sections/cards/fixed-card-audit.tsv) and preserves unrelated pickups. A positive pickup count is retained. The [Hotfix booklet](https://borderlands.be/card-booklets/index.html?region=hotfix) covers the 12 count-based sites still awaiting in-game verification.

[Current coverage](sections/cards/world-pickups.md) · [480-edition table](sections/cards/fixed-card-audit.tsv). Older run totals below describe historical evidence.

[Developer TSV with 344 measured pickup associations](generated/card-guid-pairings.tsv) includes historical run observations and the subsequent Genesis pickups. The 15 historical batch_route_order rows also have matching named props and coordinates. Pickup sequence alone never establishes identity. Keep the 64-bit IDs as hexadecimal text.

## World pickup research through Run 25

The [shared world table](generated/card-world.tsv) contains 466 observed world records. Of these, 342 have both collectible and inventory IDs and 124 still lack a complete match. These figures describe pooled research. A player's inventory count and their cleared locations must be read from that player's save separately.

### Run 25 · Pickup retry 01

Chapter 1 Recalibration gained four cards, from 28 to 32. Jason gained Lalo Velasco Silver and Bronze and Ratface Bronze with matching new card props within 3.9–7.6 m. Vanessa Gold entered inventory at Uncle Jack’s Liquor. The reinforced safe 0x298e91b88f725cfb was recorded 5.9 m from the pin. It is not a card GUID. Mario Rugama Deep Red was absent and skipped. No other inventory card changed. The separate revisit raised the inventory from 32 to 33. Mario Rugama Deep Red was the only card added and 0xd3ecc14de3bb0051 was the only new world record. Climb the first ladder by the red door and look beside the chair. This leaves 336 of 351 original stops matched.

### Run 24 · Leonida Keys

The manual save confirms 14 new cards at 15 stops. Thirteen named card props match their pins within 1.2–8.2 m. At stop 8 Jason gained MonaLi$a (Gold) without a matching nearby record. At stop 10 Jason already held Laki Maivia (Bronze). Neither a safe nor another nearby object counts as a card pickup.

The same comparison includes seven earlier Run 23 pickups, taking the personal inventory from 319 to 340 distinct cards. Captain Kreuks (Maroon), spelled Krueks on the route, adds a new match 3.5 m from the pin. Five prior matches repeat. Leroy Rook (Silver) still lacks a card GUID. At that point the shared main routes had 332 of 351 stops resolved.

### Run 23 · Central Leonida

Jason gained 13 cards, bringing the contributor’s total from 103 to 116. Stops 3–14 produced 12 new matching world records within 4.2–12.5 metres of their pins. Captain Krueks (Maroon) was later resolved on a revisit. Leroy Rook (Silver) entered inventory without a matching card or safe record within 50 metres. Revisit Apollo Aggregates on an earlier save and record the safe and pickup separately if possible. No safe interaction was inferred.

All 24 main routes have now been reviewed. Run 25 splits misses and earlier-save checks into booklets of up to 15 and Run 26 checks alternate sites. A stop may yield a repeat or no new evidence. Compare each contributor's save with their own previous capture before pooling the results. Match the collectible timestamp, inventory change, prop, coordinates and world GUID. Keep event and safe GUIDs separate from card identities.

The goal is to suppress verified physical pickups using linked GuidData, ClearData and ExpirationData records. Rebuild references against the destination save. Check the physical pickup and map marker independently after reload, then check for respawn. The controlled Gold Badge result below does not establish that all cards or containers behave alike. Inventory edits alone leave world records unchanged.

## Find a card in the editor

All teams combines the 18 sets. Saved filters distinguish missing, sold, each character's inventory and found cards with no verified holder. Sales count toward Found. An unverified inventory value does not establish an empty inventory.

Show on map uses the collectible ID and opens just that card, including its alternate sites when available. It works for found and missing cards. A card without a dedicated picture can display its location photo with the evidence level. A reported location is a lead. It does not establish a physical pickup or respawn.

Pickup recorded and No pickup record filters use only paired world records. The remaining cards stay outside both filters. Finding, selling and moving a card between inventories do not rewrite world pickup evidence.


## Map location evidence

The map uses one collection entry per card. A card can have multiple candidate pickup sites. Choose a site for routing without changing the saved Found, Sold or inventory values. The location dot and the saved progress ring have different meanings.

| Dot | Evidence for that location |
|---|---|
| Green | High confidence from at least two independent verified pickups |
| Yellow | Medium confidence from one verified pickup |
| Orange | Low confidence from a reported location |
| Grey | Unverified or conflicting attribution |

These are evidence grades. They do not predict spawn rates. A nearby prop does not prove which card was taken. Keep different sites separate. Repeated downloads, autosaves and persistence flags from one pickup do not count as additional observations.

The Run 16 snapshot contains 480 mapped cards, 489 points and 226 matched pickups. The first matching pickup is in `generated/card-world.tsv`. Record repeat observations with separate event IDs, matched inventory IDs, pins, coordinates and evidence. Count the original event once and keep conflicting reports separate for review.

## Catalog

Full list (key → item → team → player → label): 
`generated/collectible-cards.json` (480 rows + `TEAM_NAMES`)

Teams = sets (**18** in world). Checklist only needs **15** sets ([07](07-completion-lines.md)).

Public set titles (same 18): Vice City Flamingos / Narcos / Manatees / Club de Futbol; Liberty City Swingers / Penetrators / Wrath; Los Santos Corkers / Panic / Pounders; Backyard Wrestling; America's Next Top Hooker; Delights / Jack of Hearts / Nine1Nine dancers; Legends of Ratface; Right Wing: America's Hero; Ed Comics Universe.

## What “found” vs “in the box” means

| Layer | Where | Meaning |
|-------|-------|---------|
| Table flags | InfiniteCollectibles / cards table | `5` = found; `7` = sold/returned |
| Counters | Stats `numcollected.collectiblecards` | Checklist / Collections menu |
| **Pocket items** | Inventory `slotid_pocket` under character | Physical cards for box / pawn |
| Set complete trophy | Runtime on pickup | Don’t Touch My Deck needs real incomplete→complete pickups |

**Collections 100% without pocket** = common pitfall. Map pickups stay; box shows only cards still held as items.

## Individual card controls

The editor uses four quick ticks per card across 18 sets. Inbox J and Inbox L mean the character's inventory. The active SARC0001 sample has 480 found, including 2 sold. Jason holds 464 and Lucia holds 14.

| Tick | Effect |
|---|---|
| Found | Set the pickup record. Checking Found alone gives no pocket item. Clearing it resets the timestamp and counts and removes the held item. |
| Sold | Keep Found, set the turned-in count and remove the held item. No cash, ledger or checklist changes. Clearing Sold returns to Found without choosing an owner. |
| Inbox J | Give the item to Jason, mark Found and clear Sold. |
| Inbox L | Give the item to Lucia, mark Found and clear Sold. |

Use the collection key for the InfiniteCollectibles entry and `collectibles2.CARD_ITEM[key]` for inventory. The supported tuples of flags, found count and turned-in count are `(0,0,0)`, `(5,1,0)` and `(7,1,1)`. Preserve a nonzero pickup time when changing a found card. For a new pickup use save time.

Recheck the original timestamp, flags, counts and holder before editing. The individual editor moves one item between owners using `items.drop_pocket_rows` and `items.add_pocket_rows`. Unticking the owner removes the item and keeps Found. Repeated pickups, duplicate holdings and unsupported pocket layouts stay read-only. Reparse and verify both layers before committing one undoable change. Working-copy tests covered transfer, sale, reset, delivery and byte-exact Undo. In-game verification of the individual controls is pending.

## Repair: give missing card items

```python
collectibles2.apply(b, {
 "categories": [],
 "repair": ["card_items"],
 "card_character": "jason", # or lucia
})
```

- Gives one pocket row per **found (5)** card that **this character's pocket** does not hold
- Lucia holding the card does not skip Jason
- Skips sold (`7`) and cards already in that pocket
- Calls `items.add_pocket_rows` (pickup shape)
- Idempotent if already complete

Example: 447 missing → Jason; held 478/478 found; 2 sold (no item).

## Box UI behavior (observed)

- Box navigates **sets that have ≥1 held card** (e.g. 16/18 if two sets never had an original pickup)
- Per-set Left/Right cycles **held** cards only
- If inject is missing from the **loaded** console save, UI matches pre-inject ~31 cards
- Always verify the file that was uploaded (mtime / gym rings / card count)

## Card sets / trophy (experimental)

- `cards: 'sets_but_one'` + `card_items: 'give'` + experimental `cardsets`
- `repair: ['cards_back']` puts one player per set back on the map for real pickups (Don’t Touch My Deck)

## Item ↔ key

`joaat('collectiblecards' + team + player + colour)` → table key; item id from story catalog (`carddata.CARDS`).

## Physical collection check · 17 December 2026

The 15/15 checklist can coexist with 478 distinct cards in inventory. Kyle Lewicki (Teal)
and Laki Maivia (Bronze) were reported absent from the safehouse. Both had
`(stateFlags, foundCounts, turnedInCounts) = (7, 1, 1)` and no inventory item.
Look up the item IDs in `carddata.CARDS` and check both characters before restoring.

For these two single-sale records, retaining the pickup time, setting `(5, 1, 0)` and
adding one unequipped pocket item per missing card to Jason produced 480 distinct
cards on readback. The editor and standalone repair produced identical bytes.
Do not apply this rule to repeated pickups, retained copies or uncollected cards.
The safehouse display after restoration still needs an in-game check.

## Physical pickups and map clearance

[World records](generated/card-world.tsv) covers 351 distinct world GUIDs for 350 card props across 610 distinct readable saves. Treat 64-bit IDs as text. Vicki (Standard) has two different world GUIDs at different coordinates. An Atlas label is a location hint. Single-pickup rows link a collectible and inventory ID by direct before/after comparison. A second incremental run (44 to 59) gave 13 isolated pickups plus Side Effect (Orange) and Jemila (Red) together. The latter two have distinct prop names, locations and collectible timestamps 239 seconds apart. Atlas Light Blue Funny Bones, Dusty Pink Badge and Deep Red Jemila correspond to Blue, Pink and Red in the item catalog respectively. Blank cells mean the link was not measured in that test.

In Persistence (`0x5399d3f4`), follow each GuidData (`0xf4d28191`) entry to ClearData (`0x1abb83d2`) via `0xfdc448ec` and ExpirationData (`0xba974a88`) via `0x041e46a6`. The latter can be 65535 for no entry. Read the world GUID from `0xd8cbe729`, prop from ClearData `0x00e97e62` and position from `0x0c928991`. Indexes are save-specific. Never copy indexes between saves. A controlled Club Futbol Gold Badge test suppressed the pickup in-game after transferring just those three linked arrays between matched copies. Respawn timing remains unverified.

An incremental run from 30 to 44 cards produced 14 separate found transitions and 13 new world GUIDs. Disastrous Duo (Blue) at Spaceship House was one of those 13. Lexi Campbell (Gold) changed collectible `0x514c6370` from 0 to 5 and added item `0x247ef803` to Inventory_2. Only GameClockMinute and GameClockSecond changed in Persistence. The catalog prop `0xfded1a68dcf6f72b` does not establish a world GUID. Track inventory, collection and map clearance separately.

A third incremental run (59 to 75) produced 15 card clearance records, including a repeat observation of Dr. Placebo (Blue). Mateo Caballero (Silver) and Lenora (Pink) share a save interval with distinct props and pickup times. Robbie Stine (Gold) changed collectible `0xe08f15a2` and added inventory item `0x283423cb`, but no new record for catalog prop `0x306c490987430e8b` appeared. The sole new world GUID in that interval belonged to an unrelated bagged item. Do not assign by timing alone.

A fourth run (75 to 90 cards) produced 15 distinct new world GUIDs in one save. All 15 collectible timestamps followed route order, with distinct matching props and locations within 11 metres of the planned pins. This supports batch collection when all three checks agree.

A further batch (90 to 105 cards) added 15 matching world records within 9 metres of their respective pins. Jakob Markic (Yellow) was collected before Blake Balls (Bronze), reversing the planned order. Match by prop and coordinates before relying on order. Georgia (Deep Red) in the Atlas corresponds to Georgia (Red) in the collectible catalog.

A batch from 105 to 119 cards added 14 distinct world records in route order, all within 5.1 metres of the pins. Atlas Junior Taufua (Green) matches catalog Tusi Taufua (Green), collectible `0x7324880e`, prop `prop_am_card_mana_taufua_green_01a`, world GUID `0x8c06b56895ac094f`. Preserve both labels. Lavinia and Kelly use Deep Red in the Atlas and Red in the catalog.

Run 05 branches from the 75-card save at the end of Run 03. All 14 new cards appeared in Jason's inventory in route order, bringing that branch to 89. Thirteen had new matching world records within 7 metres. Quinton Allen (Bronze) changed collectible `0x2a7ad729` and added item `0xc4f5a57b`. Its catalog prop `0x0b0c3515f77dde66` was absent from cleared records. Both nearby records refer to Duke pistols. Leave the card GUID open.

Run 08 follows Run 07 on SARC0013 (119 to 134). All 15 cards were collected, 10 in Jason's inventory and 5 in Lucia's. Fourteen have new matching world records. Stops 6 and 5 were collected in that order. Match by prop and coordinates before using timestamps.

At stop 8 the player confirmed collecting Quinton Allen (Silver) from the Big Day Motel Room 115 event safe on US-35 north of Ambrosia (code 4242). Collectible `0x2e054e23` and inventory item `0x0c673db7` appeared. The new nearby reinforced safe has GUID `0xb0d2bcd0bbf403f4` and prop `0x5b0a420bc93c830c`. Keep that GUID separate from the card. The catalog card prop `0x592a8c51c1ecb9b7` was absent from the cleared records. No separate card GUID was observed.

**Run 09 provenance.** The player confirmed that this SARC0013 save was unmodified. Treat the observed stack and split ownership as examples of normal gameplay. Neither pattern alone indicates an editor change. This confirmation applies to Run 09 only. Save SHA-256 `aef57a082bca66b1cd55437ddff9ac932eb68bbf6c8e5db029649a445d129f6a`.

Run 09 follows Run 08 on SARC0013. All 15 stops matched new world GUIDs, props and inventory gains in route order within 11.2 metres of the pins. Jason gained 10 copies and Lucia gained 5. Unique cards went from 134 to 147 and total inventory quantity from 136 to 151. Burning Desire (White) maps to Flamer & Right Wing (White). Bowery and Rugama use Navy Blue in the Atlas and Blue in the catalog.

Two previously found cards kept flag 5, gained a new timestamp and increased the third collectible field from 1 to 2. At stop 3 Jason's D'Angelou Miles (Standard) stacked to quantity 2 on one row. At stop 15 Lucia gained Zander Paton (Standard) while Jason kept his copy. A second pickup can create either a stack or a separate character row. Both world records were new to this save, so this does not demonstrate respawning.

Run 10 follows Run 09 on SARC0013. All 14 stops added distinct cards in route order. Jason gained 3 and Lucia gained 11. The collection rose from 147 to 161 distinct cards and from 151 to 165 copies. Thirteen new card world records matched their props within 10 metres. Atlas names Red White & Boom (Red), Amie (Deep Red), Elias Delgado (Light Blue) and Ellie Burke (Dusty Pink) correspond to Great Uncle Sam & President Blunt (Red), Aimie (Red), Elias Delgado (Blue) and Ellie Burke (Pink).

At stop 7 Lucia gained Quinton Allen (Gold), collectible `0x2643e352`, item `0x70587277`. Its catalog prop `0xfae5f4234f88eeab` was absent from cleared records. The new small keypad safe nearby has GUID `0xd9e31ee83776825b` and prop `0x422ac5ed6cced611`. The save does not prove which container awarded the card. All three Quinton Allen variants now have observed pickups without separate card GUIDs. Keep these out of standalone world writes.

Run 11 continues the friend's Run 05 collection independently of Run 10. The comparison of SARC0000(4) and SARC0000(5) shows 89 to 103 distinct cards and 91 to 105 copies. Jason gained one copy at each of the 14 stops in route order. All 14 new world GUIDs matched distinct named props within 11.5 metres of the route pins. The item catalog omits Standard for Si-Woo Choo, uses Pink for Dusty Pink, and lists Rion Yapa's Navy Blue and Bright Orange as Blue and Orange respectively.

Run 12 compares SARC0013 in 20261219-090010 and 20261219-104403. All 15 route cards were acquired, 9 by Jason and 6 by Lucia. Fourteen new card GUIDs matched their named props within 10 metres. Atonga Alaalatoa (Standard) matched the pin near (-1653, 2757). The alternate at (1692, 1136) remains unverified. Captain Krueks is spelled Kreuks in the inventory.

Stop 10 gave Jason Leroy Rook (Gold), collectible `0x7f0a9519`, item `0xf77fb98d`. Catalog prop `0xa151d9a2cc72ecf6` has no matching cleared record in this save. Do not assign a standalone GUID. Between stops 12 and 13, Lucia gained Malena (Red), 39 seconds after the makeup scan. This extra pickup links the previously observed Malena (Deep Red) world record to the collectible and inventory IDs.

The comparison shows 161 to 176 distinct cards and 165 to 180 copies. Sixteen additions and one absence account for the difference. Mateo Caballero (Bronze), last in Run 10, is absent from the collection, Lucia's inventory and cleared world records. This does not establish a sale or a respawn. The original pairing remains valid.

Run 13 compares SARC0013 in 20261219-104403 and 20261219-123149. Thirteen of 14 stops added distinct cards, 12 to Jason and one to Lucia. Inventory rose from 176 to 189 distinct cards and 180 to 193 copies. The 13 new GUIDs matched named card props in route order within 16 metres. Ian Harris (Dusty Pink) is Pink in the inventory. Seo-Jun Kim (Standard) has no suffix there.

Stop 3, Mario Rugama (Deep Red), remains open in Run 25. The Red collectible `0x9c327f87` stayed empty and neither inventory contained the card. The cleared prop 24 metres from the pin is a phone box. No card GUID was assigned.

Run 14 compares the archived SARC0013 in 20261219-123149 with the Shuttle download 20261219-165755. All 14 new card GUIDs matched the named props, route order, collectible changes and inventory gains within 4.3 metres. Jason gained eight and Lucia six. The inventory rose from 189 distinct cards and 193 copies to 203 distinct cards and 207 copies. The four Light Blue stops use Blue in the inventory. No skips.

Run 15 compares Shuttle SARC0013 in 20261219-165755 and 20261219-185725. Fourteen of 15 stops yielded inventory and collectible increases, nine for Jason and five for Lucia. Inventory rose from 203 distinct cards and 207 copies to 217 distinct and 221 copies. Twelve pickups matched new named card props, world GUIDs and route coordinates within 14 metres, bringing the shared pool to 211 fully linked pickups. At stop 3 use the Silver Age Betrayal card record, not the closer cash pile.

- Stop 1, Maleek Rivers (Gold), appears as Maleek River (Gold) in inventory. The catalog prop `0xb5a99f1530b87e8a` is absent from ClearData. Nearby GUID `0xa4aa851497581fb9` is a keypad safe.
- Stop 5, Dominic Brizzolato (Bronze), has catalog prop `0x528987932c6a380d` absent from ClearData. Nearby GUID `0x7b4d855c73866d3d` is a reinforced safe. Neither safe is evidence of a separate card GUID.
- Stop 7, Lalo Velasco (Silver), had no collectible or inventory change. The nearby lockbox is separate. Run 25 includes this revisit and the two earlier-save checks above.

The player normally opens safes on these runs to collect cards. Treat the two Run 15 safe associations as likely containers. Their role in pickup suppression remains untested.

Run 16 compares Shuttle SARC0013 in 20261219-185725 and 20261219-195952. All 15 stops matched the collectible timestamps, separate inventory gains and new named card props within seven metres of the pins. Jason gained eight and Lucia seven. Inventory rose from 217 distinct and 221 copies to 232 distinct and 236 copies. The shared pool now has 226 fully linked pickups. Atlas Amie (Purple), Oskar Wolff (Dusty Pink) and Burning Desire (Red) match inventory Aimie (Purple), Oskar Wolff (Pink) and Flamer & Right Wing (Red). Stop 10 is Lalo Velasco (Gold). The Silver copy missed in Run 15 is still on the cleanup route. At stop 11 the nearby Blanc & Giroux watch prop is separate from Leon Correo (Gold).

Location references adapted from [GTADB](https://map.gtadb.org) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Coordinates in the table come from saves.

## Related stats

- `totalprogressmade.soldsportscards`
- `lifetimemoneyearned.soldsportscards`
- `numcollected.sportcardsetscompleted` (`3207163f`) — set completions from real play

### Run 17 · Vice City

All 15 stops yielded a new named world record within 10.1 metres of its pin, a collectible change and a matching inventory gain. Jason gained nine copies and Lucia six. Total copies rose from 236 to 251 and distinct cards from 232 to 246. Charlie Spears (Standard) was a second copy, one per character. This does not establish a respawn at the same site.

Kadisha (Pink) preceded Femi-Nemesis (Silver) in the save despite their route order. Match by identity, position and inventory before using timestamps. Rightwing is Right Wing in inventory. The Deep Red variants of Samuel Buono and Christian Freeman display as Red.

The 17 reviewed routes contain 249 stops. Of these, 236 have a linked world pickup and 13 need review. Five were missed and eight were already collected without a confirmed standalone match. The wider pool includes five linked sites outside these route stops. Keep completed routes separate from per-site confidence.

### Run 18 · Vice City

Fourteen distinct additions raised the inventory from 246 to 260 different cards and from 251 to 265 total copies. Lucia gained 12 and Jason two. Stops 2–14 each matched a new world GUID, inventory gain and collectible change within 11 metres of the pin.

Stop 1, Gerry Northgate (Standard), was already in Jason’s inventory. Collectible `0x4f602f8c` was unchanged. Keep it on the earlier-save list. Lance (Standard) was a separate pickup about 207 metres from Gerry’s pin and 9 metres from Lance’s own pin. It paired existing world GUID `0xc65893e382e3bb0a` with collectible `0x44dae8b3` and item `0xcadf0a03`.

Stop 12, Noah Marcus (Silver), has its own GUID `0x818e77cc22e3d858`. See the separate [High Rollerz magazine observation](10b-magazines-watches-flamingos.md#high-rollerz). The 263 route stops now have 249 confirmed sites and 14 open checks. Off-route evidence contributes six more linked sites.
