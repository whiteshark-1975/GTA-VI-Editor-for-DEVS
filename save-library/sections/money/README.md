# Cash and ledger

## DacityCoin

The catalogue maps currency_crypto_coin_01 (0662f5f3) to DacityCoin and slot ce548cf5. Across 25 distinct saves, one additional example contains 2,700 units in a single list 1 leaf below the shared sp_player root in Lucia’s inventory. It is unequipped. This file may be modified. The quantity column is a signed 64-bit integer. Its storage width does not establish a gameplay limit.

| Award quantity | Direct awards |
| ---: | --- |
| 200 | 1ce1aa4f, e4803905 |
| 800 | 1c6391da, d0d47ac5 |
| 1,500 | 3bf04f19, ee20ea90 |

The four recorded grants in the example sum to 2,700. Six other files including the 999% reference record all six awards but contain no matching item. Never reconstruct the balance from history. Display zero when absent and write a new row only for an explicit positive quantity. Preserve personal cash, stacked wallets, bank balances and award history.

To establish normal in-game behavior, save before a coin reward, after claiming it and after spending or selling some. Compare the shared row, inventory quantity, award counts and displayed value after reload.

## Top Fun offers and payments

The 14 named venues have distinct enabled and paid records. Each enable award sets mask 2 on the venue’s offer and adds the shared Top Fun recipient `d16bd277`. Each paid award sets mask 2 on its payment alone. The offer rule does not clear a payment. Adding a recipient once is sufficient for multiple offers. Neither rule provides a cash debit amount.

The separate numbered pair has no established venue. Award `5c5a6668` sets `52ad8bff`, clears `bb522bdb` and includes Top Fun. Award `2e47957f` reverses the two flags. Do not apply that mutual exclusion to the named venues.

All 19 snapshots had the offers off. Three had the 14 named payments set. The numbered pair remained clear. These are catalogue instructions and observed save fields. To confirm the game effect, save immediately before receiving a Top Fun offer, after the offer appears in the bank and after payment. Compare both flags, the recipient and the bank display before starting a race.

## Payment flags and bank recipients

The payment-records table lists 25 pairs. Ten cover the following story payments. Five Wyman offers share one recipient. Both Abe fees reference Abe Gonzales and Lucretia Law Group. Both Lorena payments reference Lorena. The initiation fee references Andy. Top Fun also has an observed bank record, independent of these pairs.

On 19 distinct snapshots, 15 had no recipients and none of these flags. Three had six recipients and all ten story pairs enabled and paid. One modified snapshot had Andy, Lorena and Top Fun with the initiation fee marked paid and Lorena’s first offer enabled but unpaid. This supports separate controls. It cannot establish the normal order of story events.

All observed recipients are single, unequipped rows in the first inventory list under shared sp_player 48c58e62 at slot c83ae766. This root sits in Lucia’s inventory. Never consolidate same-slot currency or stacked wallets. Parole Officer, Selina and the distinct Lucresia spelling have no observed inventory template. Compare the bank screen before an offer, once available and just after paying. Capture the ledger and the next call separately before linking a transaction or story consequence.

## Savings interest thresholds

OpenSix award 70b4654d names the savings account path and currency_cash. Resolve its seven modifier references through /94f14fc3/d3ae52cd and the conditions through /94f14fc3/e7a3009e. Six use the savings path with inclusive lower and upper balances. The remaining modifier 1ff0c4e5 has no balance interval. The savings-interest dataset records the condition and modifier IDs.

| Savings balance | Catalogue baseRate |
| --- | ---: |
| 0–4,999 | 0 |
| 5,000–99,999 | 2,000 |
| 100,000–499,999 | 20,000 |
| 500,000–999,999 | 100,000 |
| 1,000,000–1,999,999 | 200,000 |
| 2,000,000 | 200,000 |

Use the shared savings balance. The early save has zero personal savings counters and no editable shared account. Company Cars has 1,000,000 in shared savings and one personal counter at 500,000. Preserve unrelated discrepancies and all checking stacks. A target changes only the ordinary savings input through the existing wallet writer.

The baseRate is a catalogue parameter. To measure payment timing and amount, compare equal in-game intervals from a common baseline with 4,999 and 5,000 in savings. Avoid deposits, spending and mission payouts. Compare the first labelled interest transaction and total earned on both copies. Verify the cap separately before interpreting a missing credit at 2,000,000.

## Stacked checking balances

Read the saved rows before assigning a limit. The regular full checking tier totals $2,000,000 across boxes of $15,000, $85,000, $400,000 and $1,500,000. Lower tiers can have fewer boxes. The ordinary cash limit is $20,000 per character. Over-limit balances can be intentional. Never infer corruption or delete rows solely from a high total.

| Layout | Evidence and edit consequence |
|---|---|
| Extra rows under box `db44180c` | A modded Chapter 4 checkpoint contained 667 rows under this box, 666 beyond the first. Its total checking balance was $999,885,769. Changing either pocket balance or savings alone preserved the checking totals and row counts. Rewriting checking can zero the extra amounts even when rows remain. |
| Extra rows under box `33894998` | The engine supports explicit $85,000 stacks, subject to the actual box, free inventory entries and reserve. On a working copy, $2,000,001 used two rows in this box. $2,170,000 used three. These are different from the original modded arrangement. |
| Reference save | The 999% file has neither type of extra row. Its current inventory leaves no room within the stacking writer's reserve for a new stack. Do not copy the capacity from a different save. |

Counts include empty rows. On a disposable Chapter 4 copy the separate removal routine eliminated 666 rows but freed 665 entries, changing checking to $1,885,770. This operation is excluded from automatic edits. A successful export proves storage only. To establish practical spending, compare an ordinary payment and a phone payment on separate reloads, record the displayed balance and inspect each box after saving. For stacked pocket cash, obtain a before and after purchase pair from a known over-limit wallet.

[All topics](../README.md) · [AI file list](index.json)

Check balances against ledger records.

## Guides and data

- [27-money-ledger.md](../../27-money-ledger.md)
- [history-fields.tsv](../../sections/money/history-fields.tsv)

## Catalogs

- [fencing-catalog.json](../../generated/fencing-catalog.json)
- [money-constants.json](../../generated/money-constants.json)
- [money-ledger-deep.json](../../generated/money-ledger-deep.json)
- [money-ledger-keywalk.json](../../generated/money-ledger-keywalk.json)
- [money-sec-hashes.json](../../generated/money-sec-hashes.json)

## Reference logic

- [money_history.py](../../../app/money_history.py)
- [money.py](../../engine/money.py)
- [fencing.py](../../engine/fencing.py)

## Constants

- [fencing__BUYERS.json](../../generated/named/full/fencing__BUYERS.json)
- [levels__OWNER.json](../../generated/named/full/levels__OWNER.json)
- [fencing__FENCES.json](../../generated/named/full/fencing__FENCES.json)
- [fencing__LINE_ORDER.json](../../generated/named/full/fencing__LINE_ORDER.json)
- [fencing__LINES.json](../../generated/named/full/fencing__LINES.json)
- [money__CHECKING_BOXES.json](../../generated/named/full/money__CHECKING_BOXES.json)
- [money__K_SUBLISTS.json](../../generated/named/full/money__K_SUBLISTS.json)
- [money__TIERS.json](../../generated/named/full/money__TIERS.json)
