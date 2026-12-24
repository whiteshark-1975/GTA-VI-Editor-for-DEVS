# Shooting ranges

## Range waiver documents

Two business records reference the exact documents used in the inventory. In block 85b4c631 the typed value 0x105 and field 9c7599f7 precede the item. SHOOTINGRANGE_ID_24_SG79967 references 7db06b59 (Griffin) at byte 1220. SHOOTINGRANGE_LO_SHC_01_SG8789 references f73e3b89 (Rodgers Ranch) at byte 1380. The parallel gym field e24679ea has nine references to eight documents.

The early save has neither waiver, the modded Chapter 4 checkpoint has Griffin only and the reference has both. Every observed waiver has quantity one under the inventory zero player root at slot b0b67f6b. Keep these shared documents separate from course results, gym counts and rewards. For a persistence check add only Griffin to an early copy, visit each desk before starting a course and compare the waiver prompt after a reload.

[All topics](../README.md) · [AI file list](index.json)

Two venue summaries and twelve courses. Check difficulty qualifiers and reward records independently.

## Guides and data

- [records.md](../../sections/ranges/records.md)
- [field-guide.md](../../sections/ranges/field-guide.md)
- [shooting-fields.tsv](../../sections/ranges/shooting-fields.tsv)

## Catalogs

- [contentpools-race-range-map.json](../../generated/contentpools-race-range-map.json)
- [range-rewards.json](../../generated/range-rewards.json)
- [rangerewards-catalog.json](../../generated/rangerewards-catalog.json)

## Reference logic

- [range_access.py](../../../app/range_access.py)
- [range_awards.py](../../../app/range_awards.py)
- [range_counters.py](../../../app/range_counters.py)
- [rangerewards.py](../../engine/rangerewards.py)

## Constants

- [rangerewards__PICK.json](../../generated/named/full/rangerewards__PICK.json)
- [rangerewards__REWARDS.json](../../generated/named/full/rangerewards__REWARDS.json)
