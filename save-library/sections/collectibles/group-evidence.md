# Collection membership

[Group counts](collection-groups.tsv) · [Definitions and inventory IDs](collection-membership.tsv) · [Evidence and exceptions](../challenges/progression-evidence.md#collectibles)

Read Definition as a metadata key. Resolve Category first, then expand group references recursively. Keep card inventory IDs separate from the world pickup records. A blank card inventory cell means the row has no card mapping in this table. Group sizes alone do not set completion requirements.

## Verified discovery fields · 24 December 2026

The editor matches 43 more unique definitions to a single row each in the unique collectibles table. These cover 16 ambient books and comics, seven music mix locations, 14 accessories and six facial hair discoveries. The 16 include Pyramid, the previously observed A1 entry bddb04f2, plus the 15 ambient books outside the earlier named pools. The internal names identify the records. Short English labels are descriptions, not verified cover titles.

All 43 had zero time and state 0 in the early test save. All 43 carry state 5 in the v1.0.3 reference. For a new discovery, use the working save time with state 5. Clearing restores zero time and state 0. Preserve unknown states and ambiguous rows. The bulk export test compared every unique row and every infinite-collection column, then verified byte-exact Undo. Do not equate discovery with inventory, wardrobe ownership, a world pickup removal or an increase in checklist completion.
