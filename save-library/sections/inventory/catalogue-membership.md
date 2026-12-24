# Unlock catalogue membership

The Xbox 1.0.2.1 catalogue lists 28,028 distinct unsigned IDs at catalog_unlocks_sp / d7010b19 / d7010b19. All have a lookup name. The scalar field value is the ID. Preserve it as eight hexadecimal digits.

- 27,114 match the main catalog_sp / 0622eda3 / c53812ff item keys.
- 379 match catalog_sp / awards and the award definition keys. These are disjoint from the main items.
- The remaining 535 belong to neither of those two sets. Of those, 184 also appear in price section e1070ac4. Their lookup names start with costume (107), bundle (72) or garmentset (5). One additional bundle appears in two other price sections. The remaining 350 lack a matching price key. These are lookup prefixes, not verified item types or ownership flags.
- 27,356 appear in at least one price table. Price membership overlaps other sets. It establishes neither purchase eligibility nor ownership.

Use the dataset tables unlock-membership.tsv and catalogue-overlap.tsv to trace a key. Match within the appropriate source and section. An inventory grant still needs its save-side record, owner and any linked state. Never create an inventory entry solely from this list.
