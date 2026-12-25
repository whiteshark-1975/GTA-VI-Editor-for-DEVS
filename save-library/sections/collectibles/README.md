# Collections and Kenton

## World prop and watch pickup evidence

The prop definitions match 535 saved models. Following GuidData.ClearIndex yields 682 world GUIDs with 724 model and position combinations. 25 GUIDs have multiple combinations. Never infer a unique template from one observation of those GUIDs.

The watch subset contains 13 stable locations in 38 observations across 11 snapshots. Every example had expiration data and bone and container indices of 65535. Keep indexed records consistent. A brand identifies the prop family and does not award a wearable or prove permanent removal.

All 467 mapped card GUIDs agree on model ID with these saved records. The extra d2c8e7da35c2b2cb record shares the exact prop and XYZ of edff1cbe9140e237 in the modified reference only. This provides no independent evidence for another card edition or for changing the current count fallback.

## Optional pocket collection

The pocket-collection table matches 31 documents, ten valuables, two goods and two story items by ID. Across 25 files, one potentially modified save contains all 45 for both people at the catalogue limit. All 90 are single unequipped list 1 leaves in slot dfb35a06 directly under the respective character. The other 24 files have none. This is strong layout evidence and weak evidence for normal story availability.

34 definitions allow one, eight allow ten, the Club VIP Pass allows two, Gems five and Smart Phone 99. Use explicit positive quantities up to the catalogue limit. Bulk additions create one missing copy per selected owner and leave existing amounts alone. Treat the two story items individually. The puzzle dossier fc26258e differs from d4a62854. Repeated photo and note labels use distinguishing descriptions or numbers, not a verified pickup order.

To establish consequences, acquire a single item in a normal playthrough, save, then check the other character, pickup prompt and related objective after reload. Never mark a world pickup cleared or a story step complete based on these rows alone.

## Personal story items

| Reward | Direct award | Item | Observed pocket | Snapshots |
| --- | --- | --- | --- | ---: |
| Rosebud’s Crystal | 6ab09730 | 0dbbeca3 | Jason | 3 of 19 |
| Motel Painkillers | 4587b532 | 3adcab33 | Lucia | 4 of 19 |

Each award contains just one direct item. Every observed item was a single unequipped row without children, in list 1 under its character’s root at slot dfb35a06. Each observed owner had a single matching award in history. The three crystal sightings share an item GUID, so they represent one known acquisition across related saves.

Keep the physical object independent of the history, story triggers and world clear data. Always check both characters before adding. To determine whether a missing item can be restored during its mission, save before receiving it, after receiving it and after the next related interaction. Check the pocket, objective and award history independently on reload.

## Kenton site access and detector range

Shipwrecks 1 through 5 use 5e972853, 50c48cae, cb3a81a4, fd016531 and 377fda29 respectively. The north dive site uses 04424a90 and the west site uses 14aef3b6. In 19 distinct snapshots, 15 had all seven at zero and four had all seven at 2. Detector range extension 3698eb9f was at 2 in only three. All eight targets have individual single-flag unlock rules.

Keep detector range independent from site access. Do not infer completion of the charter, pickup, treasure return or award history. To verify the game display, compare the dive map with only one site changed, then compare detector activation distance at the same uncollected object with just the extension changed.

## Reward documents and ownership

Compare the physical record separately from 767f4a33 / 1234eb01 award history. Among 19 distinct saves, 15 had neither document nor award. Four contained both documents, with one Wyman award for each protagonist and one Old Dossier award for Lucia. All 19 retained zero for the Wyman service flag 7441f71a. The catalogue rule on b8a755da explicitly sets uf_unlocked false.

| Physical item | Direct award | Location in inventory list 1 |
| --- | --- | --- |
| Wyman Tow Service Card 137c39e6 | b8a755da | Shared sp_player 48c58e62 in Lucia’s inventory, slotid_document b0b67f6b |
| Old Dossier d4a62854 | 153b31cb | Lucia’s character root 4f31c2d3, slotid_pocket dfb35a06 |

Each is a single unequipped item. Restore only missing rows. Preserve both award lists and the service flag. Never add a second card under Jason because his award history mentions it. Compare the same player immediately before receipt, after receipt and after trying to use the document to establish any independent story effects.

## Pocket treasures

Use the main inventory list, the character root as parent and Pocket (dfb35a06). Gold Doubloon fceaca6e and Meteorite 11fc3a9d are physical items. Do not select c20b6692 by its matching display label. A change to quantity alone preserves the row GUID. Individual collectible records, Kenton sales, wallet balances and acquisition history are independent.

The 999% reference has one meteorite in Jason’s pocket. Its acquisition award da447903 shows count 2 for Jason and 1 for Lucia. Neither character carries a gold doubloon or has award ffeb61ae. Never derive possession from these awards. The catalogue reports -1 under another slot for both items. This supplies no usable pocket cap. The engine's pickup comparison observed a stack of three doubloons increasing by one and four meteorites increasing by one.

To check retention, put one piece in a previously empty pocket, reload, sell it to Kenton and save again. Compare inventory quantity, award counts and fence counters separately. For high quantities compare before and after the next pickup with space remaining in the inventory.

[Read the metadata evidence](group-evidence.md) · [collection-groups](collection-groups.tsv) · [collection-membership](collection-membership.tsv)

[All topics](../README.md) · [AI file list](index.json)

Keep pickup, sale, site and search task IDs distinct. The Book Swap pilot is a test plan.

## Guides and data

- [KENTON-PAIRINGS.md](../../sections/collectibles/KENTON-PAIRINGS.md)
- [10-collectibles.md](../../10-collectibles.md)
- [10b-magazines-watches-flamingos.md](../../10b-magazines-watches-flamingos.md)
- [19-unique-unidentified-pool.md](../../19-unique-unidentified-pool.md)
- [exploration-fields.tsv](../../sections/collectibles/exploration-fields.tsv)

## Catalogs

- [kenton-treasures.json](../../generated/kenton-treasures.json)
- [progress-counts.json](../../sections/collectibles/progress-counts.json)
- [1010-murals-world.json](../../generated/1010-murals-world.json)
- [book-swap-parallel-pilot.json](../../generated/book-swap-parallel-pilot.json)
- [collectible-cards.json](../../generated/collectible-cards.json)
- [collectibles2-catalog.json](../../generated/collectibles2-catalog.json)
- [collectibles2-meta.json](../../generated/collectibles2-meta.json)
- [collectibles2-named-sets.json](../../generated/collectibles2-named-sets.json)
- [collectibles2-sets.json](../../generated/collectibles2-sets.json)
- [ref-collectibles.json](../../generated/ref-collectibles.json)
- [unique-unidentified-pool.json](../../generated/unique-unidentified-pool.json)

## Reference logic

- [collectibles2.py](../../engine/collectibles2.py)
- [kentondata.py](../../engine/kentondata.py)

## Constants

- [collectibles2__ALL_SETS.json](../../generated/named/full/collectibles2__ALL_SETS.json)
- [collectibles2__CARD_CHARACTERS.json](../../generated/named/full/collectibles2__CARD_CHARACTERS.json)
- [collectibles2__CARD_SETS_DONE.json](../../generated/named/full/collectibles2__CARD_SETS_DONE.json)
- [collectibles2__CATEGORIES.json](../../generated/named/full/collectibles2__CATEGORIES.json)
- [collectibles2__EXPERIMENTAL.json](../../generated/named/full/collectibles2__EXPERIMENTAL.json)
- [collectibles2__GATE_NEEDS.json](../../generated/named/full/collectibles2__GATE_NEEDS.json)
- [collectibles2__GATED.json](../../generated/named/full/collectibles2__GATED.json)
- [collectibles2__HIDEOUT_WATCHES.json](../../generated/named/full/collectibles2__HIDEOUT_WATCHES.json)
- [collectibles2__KENTON_SETS.json](../../generated/named/full/collectibles2__KENTON_SETS.json)
- [collectibles2__KENTON_TREASURES.json](../../generated/named/full/collectibles2__KENTON_TREASURES.json)
- [collectibles2__LINE_LABELS.json](../../generated/named/full/collectibles2__LINE_LABELS.json)
- [collectibles2__LINE_SETS.json](../../generated/named/full/collectibles2__LINE_SETS.json)
- [collectibles2__MAGAZINE_TOPICS.json](../../generated/named/full/collectibles2__MAGAZINE_TOPICS.json)
- [collectibles2__MAGAZINE_UNNAMED.json](../../generated/named/full/collectibles2__MAGAZINE_UNNAMED.json)
- [collectibles2__MAGSTYLE_BACK_DEFAULT.json](../../generated/named/full/collectibles2__MAGSTYLE_BACK_DEFAULT.json)
- [collectibles2__MAGSTYLE_GROUPS.json](../../generated/named/full/collectibles2__MAGSTYLE_GROUPS.json)
- [collectibles2__MURALS_1010.json](../../generated/named/full/collectibles2__MURALS_1010.json)
- [collectibles2__N_ENTRIES.json](../../generated/named/full/collectibles2__N_ENTRIES.json)
- [collectibles2__NO_SELECT.json](../../generated/named/full/collectibles2__NO_SELECT.json)
- [collectibles2__OCIO_COUNTS.json](../../generated/named/full/collectibles2__OCIO_COUNTS.json)
- [collectibles2__REASONS.json](../../generated/named/full/collectibles2__REASONS.json)
- [collectibles2__REPAIR_EXP.json](../../generated/named/full/collectibles2__REPAIR_EXP.json)
- [collectibles2__REPAIRS.json](../../generated/named/full/collectibles2__REPAIRS.json)
- [collectibles2__SEL_CODES.json](../../generated/named/full/collectibles2__SEL_CODES.json)
- [collectibles2__SHAPES.json](../../generated/named/full/collectibles2__SHAPES.json)
- [collectibles2__UNDERWATER_KNOWN.json](../../generated/named/full/collectibles2__UNDERWATER_KNOWN.json)
- [collectibles2__WATCH_BRANDS.json](../../generated/named/full/collectibles2__WATCH_BRANDS.json)
- [collectibles2__WRITABLE.json](../../generated/named/full/collectibles2__WRITABLE.json)
- [collectibles2__WYMAN_SHELLS.json](../../generated/named/full/collectibles2__WYMAN_SHELLS.json)
- [collectibles2__WYMAN_SHELLS_ALL.json](../../generated/named/full/collectibles2__WYMAN_SHELLS_ALL.json)

## Additional references

- [bottles-fields.tsv](bottles-fields.tsv)

## Review collection progress in bulk

Choose a team or category and open its bulk review. Use the current filters, the whole group, the entire tab or hand-picked records. Cards can be marked found or given to Jason or Lucia. Existing holders, stacks and sold cards are preserved. Review any linked rewards on Apply.

Card history, inventory and world pickup evidence are separate. A missing pickup record does not prove a card is still on the map. Scan review skips unverified pairings and records without a usable save time.

Four fixtures exposed 480 distinct cards per save. Count all rows, including read-only stacks. The Company Cars copy started with 480 found, 474 unheld, two held by Jason and four by Lucia. Giving Jason the 474 unheld cards preserved every existing holder and quantity, including the ×99 stack. On an empty collection, the 480-card grant offered the Bubblegum reward. Declining it still delivered the cards. Both browser exports retained the original world pickup section and Undo restored the input bytes. Release v1.0.2 already held all 480 cards, split 466 and 14.

## Inspect individual Ocio pickups

Open **Collections → Kenton Treasures → N.S. del Ocio** to inspect four pickups, see their UTC times and preview a change to the doubloon total. Pick a recorded amount and use the global **Apply changes**. Zero clears that pickup and its time. New pickups use the save time. In Exploration the bulk dialog now starts on the action for the group you opened.

The four pickup records are separate from the 41 treasures at seven dive sites. The development, earlier and empty fixtures show 3/3/3/1, 3/1/3/1 and 0/0/0/0 respectively. Pickup numbers use the engine order and do not imply geographic locations. Editing a positive amount preserves its recorded time. Browser checks cover individual edits on empty and full saves, export and Undo. Console persistence still needs a game reload.
