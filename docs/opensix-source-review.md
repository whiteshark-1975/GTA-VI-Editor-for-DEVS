# OpenSix source review · 25 December 2026

## What the archive supplied

| Source | Evidence | Editor consequence |
| --- | --- | --- |
| VehiclePerformanceData_water.meta and VehiclePerformanceData_nonWater.meta | 285 exact model IDs with ten parameters each | Compare current, selected and candidate models. 144 exact picker choices. All 34 watercraft are comparison references. |
| LocationNameLookups.meta | 2,280 interior rows, 1,653 distinct label and coordinate combinations, 1,137 with English labels | Search and focus interior points and open the nearest existing Atlas pin. No marker is auto-cleared. |
| Loot container and item catalogues | 12 special valuables and three additional pocket documents | Edit one or grant a filtered group for either character. The 76 Pocket IDs are accounted for. The catalogue establishes the slot and quantity limit. Game use still needs confirmation. |
| compressedRecipeTints.meta and livery rules | 307 secondary names linked by exact model and brand to 783 distinct model and part pairs | Identify related parts. Only the existing same-model and same-slot controls can replace them. The packed tint array does not establish a saved paint code. |

## Where the evidence came from

Bedroom paint choices and the repair sequence came from the player's Chapter 1 checkpoints. Playback state, message status, phone presets and schedule pairs came from saved records. They are separate from archive-derived improvements. Reusing an existing name in a newly established relationship does not count as a new hash.

## Inventory and limits

The source inventory includes 10,654 paths. They comprise 6,766 metadata files, 2,347 English resources, 746 scripts and 795 archive or media entries retained as inventory only. Repeated metadata accounts for the difference between 6,766 paths and 6,577 unique payloads.

| Retained metadata | Unique payloads | Scope |
| --- | ---: | --- |
| XML | 433 | 165 distinct roots. The dataset indexes all 433 by archive label, checksum and root. |
| PSIN | 4,135 | Structured binary. A file count alone does not demonstrate decoded coverage. |
| Zero prefix | 1,942 | Includes nonempty binary structures. A zero prefix does not indicate an empty resource. |
| RBF0 | 24 | Separate binary layout. |
| JSON | 20 | Export and entry manifests. |
| Other | 23 | Format undetermined. |

The retained decoded database contains 23 documents with 173,757 indexed entries across 21 populated documents. The other two contain empty loot arrays. See the dataset tables plain-xml-sources and decoded-sections. The private evidence ledger stays outside the release. No original archive is required to reproduce the XML comparison from the retained SQLite database.

The 43 distinct readable save snapshots include related checkpoints and modified saves. Of 197 observed bag contents, 194 belong to trunks and two to one carried bag. A third holder context contains the remaining row. Preserve all three contexts independently.
