# Collectible cards

[Card definition and inventory cross-check](../collectibles/group-evidence.md) · All 480 pairs match. World pickup evidence stays separate.

The [480-edition audit](fixed-card-audit.tsv) covers 467 linked world records and 13 count-only entries. One count-only result was confirmed in game. Twelve remain experimental. See [field tests](final-14.md) and [run comparisons](foundcount-runs.tsv).

[All topics](../README.md) · [AI file list](index.json)

Read discovery, found, sold and each inventory separately.

[World pickup research](../../11-collectible-cards.md#world-pickup-research-through-run-25) · Distinguish inventory changes from cleared locations.

[Matched GUIDs and cards](../../generated/card-guid-pairings.tsv)

## Guides and data

- [11-collectible-cards.md](../../11-collectible-cards.md)
- [card-world.tsv](../../generated/card-world.tsv)

## Catalogs

- [carddata-catalog.json](../../generated/carddata-catalog.json)
- [collectible-cards.json](../../generated/collectible-cards.json)
- [cards.json](../../generated/named/cards.json)

## Reference logic

- [card_inventory.py](../../../app/card_inventory.py)
- [card_world.py](../../../app/card_world.py)
- [carddata.py](../../engine/carddata.py)

## Constants

- [carddata__CARDS.json](../../generated/named/full/carddata__CARDS.json)
- [carddata__TEAM_NAMES.json](../../generated/named/full/carddata__TEAM_NAMES.json)

## Additional references

- [card-family-definitions-without-exported-point.tsv](card-family-definitions-without-exported-point.tsv)
- [card-family-world-points.tsv](card-family-world-points.tsv)
- [card-retest-leads.tsv](card-retest-leads.tsv)

## World pickups

[Pickup evidence and cleanup tests](world-pickups.md) cover the shared Run 25 pool, earlier saves and separate safe, chest and card checks.

## Save health review

For found or sold cards, compare the assigned pickup evidence independently from current possession. Report the 467 world-record mappings separately from the 13 count-based mappings. Unknown evidence is not a missing record. Review any proposed repair from Collections. A count does not prove that a world pickup has disappeared.
