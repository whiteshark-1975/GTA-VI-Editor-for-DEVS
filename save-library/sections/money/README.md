# Cash and ledger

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
