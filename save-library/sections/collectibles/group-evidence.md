# Collection membership

[Group counts](collection-groups.tsv) · [Definitions and inventory IDs](collection-membership.tsv) · [Evidence and exceptions](../challenges/progression-evidence.md#collectibles)

Read Definition as a metadata key. Resolve Category first, then expand group references recursively. Keep card inventory IDs separate from the world pickup records. A blank card inventory cell means the row has no card mapping in this table. Group sizes alone do not set completion requirements.

## Verified discovery fields · 24 December 2026

The editor matches 43 more unique definitions to a single row each in the unique collectibles table. These cover 16 ambient books and comics, seven music mix locations, 14 accessories and six facial hair discoveries. The 16 include Pyramid, the previously observed A1 entry bddb04f2, plus the 15 ambient books outside the earlier named pools. The internal names identify the records. Short English labels are descriptions, not verified cover titles.

All 43 had zero time and state 0 in the early test save. All 43 carry state 5 in the v1.0.3 reference. For a new discovery, use the working save time with state 5. Clearing restores zero time and state 0. Preserve unknown states and ambiguous rows. The bulk export test compared every unique row and every infinite-collection column, then verified byte-exact Undo. Do not equate discovery with inventory, wardrobe ownership, a world pickup removal or an increase in checklist completion.

## Collection review by category

The OpenSix membership table contains 1,085 definitions across 56 categories. The 480 card definitions use the team editor. The other 605 belong to 38 categories. Match each definition to one position across both the unique and repeatable tables in section `e4fcc5fa`. Require an unambiguous definition and the existing edit route for that type.

| Save | Found | Returned or sold | Not found | No matching row |
|---|---:|---:|---:|---:|
| Early SARC0003 | 3 | 0 | 598 | 4 |
| Reference v1.0.3 | 558 | 43 | 0 | 4 |

The same four definitions have no direct row in either save. They are `19bac7db` (pink flamingos), `f4697244` (gold doubloons), `364e85a0` and `6f99fad6`. Leave these unmatched. The flamingo category definition cannot represent 125 individual objects. All 100 basketball definition IDs match the hoop names used in Sports. Use its found and scored fields for those locations.

Select missing preserves earlier discoveries and returned or sold records. Check the original value and timestamp before writing a unique discovery. A blank discovery becomes state 5 at the save time. Respect the separate rules for scans, watches and linked styles. Preserve pending date changes and reject stale edits.
