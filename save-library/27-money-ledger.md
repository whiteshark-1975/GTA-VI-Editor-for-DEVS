# 27 — Money & ledger

## Sections

| Hash | Role |
|------|------|
| `6296c122` | `money.SEC_LEDGER` |
| `0635cbd9` | Stats (also money earned rows) |
| `d3f59a5e` | Inventory currencies / cash items |

## Constants

| File | What |
|------|------|
| `generated/money-constants.json` | Uppercase `money.*` ints |
| `generated/money-ledger-deep.json` | Limits, slot keys, ledger size (~32 KB on sample), account boxes |
| `generated/money-ledger-keywalk.json` | Sample ledger tree: checking + savings history arrays, Delta/Balance |
| `generated/money-sec-hashes.json` | INV / STAT / LEDGER |

## How to

Cash / bank balances: prefer `money` apply helpers; many “lifetime earned” lines are STAT rows (`earned_*` / Records catalog).

Item-limit / headroom: `ITEM_LIMIT` ~4095 — enforced by `items` applies.

## Pitfalls

- Editing ledger without matching inventory currency rows can desync UI
- Lifetime money stats ≠ pocket cash
- Fencing checklist lines are separate (`fencing-catalog.json`)

## Stats → Money history

The [field inventory](sections/money/history-fields.tsv) identifies lifetime amounts by owner, base and qualifier. Earned, Spent and Lost read `lifetimemoneyearned`, `lifetimemoneyspent` and `lifetimemoneylost`. Total is its own stored value. A missing character cell does not mean zero. Spending qualifier `8da8dc15` has no confirmed description.

Independent controls accept whole dollar amounts from 0 through 9223372036854775807 as decimal strings. Dots separate thousands for display. Changing a history counter does not fund a wallet. Contact sales identify the contact as the owner. Linked sale fields are references here and keep their existing Contacts or Completion controls where available. Supporting records without an established edit route remain read-only. Shared paths occur once in the inventory under the primary route, with other views listed alongside it.
