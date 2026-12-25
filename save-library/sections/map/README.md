# Map, discovery and fog

## Named interior points from OpenSix

LocationNameLookups.meta contains 5,073 entries including 2,280 interior points. Grouping by label ID and exact XYZ gives 1,653 sites, 1,137 with English labels. A display name does not uniquely identify a site. Multiple points may be above each other. Preserve height and the entity references for research.

The coordinates indicate interior locations. They do not establish an entrance, accessibility, a pickup GUID or a discovery bit. Avoid inferring unlocks from proximity. Use the original world coordinates to compare with existing map pins.

## World interactions

Section a59a2a6d stores separate lists for exhausted interactions (7019b244), unlocked interactions (e010903d) and discovered tasks (5e202b2a). Match each e30a73b2 ID within its own list. Jason’s house repairs 9b43ef95 occurs in both exhausted and unlocked on the reference. Never clear one to set the other.

The Chapter 1 wall repair from C01-001 to C01-002 adds only paint_wall 3c7fa243 to discovered tasks in this section. The section stays identical through C01-014, including all three paint choices and later repairs. Discovery alone cannot reproduce a painted or repaired house. Garage purchase interactions are separate from parking access.

Ten exhausted, four unlocked and six discovered entries have identified meanings. Preserve unnamed records, duplicates on rejected edits and the last member when an empty representation is unknown. To test prompt availability, change one discovery on an early copy and revisit the house before completing any repairs.

## Region visits and final trip

The mapregions stats group lists 52 distinct members. Each internal name reproduces the saved qualifier and the set equals fog.REGION_ID. The story-owned discoveredmapregion flags are independent of the map list. In SARC0003, 19 named regions are revealed and two visited. Company Cars has all 889 entries revealed and only ten visits. Keep filtered visits separate from fog writes.

Select a hidden, unvisited named region to leave for a final trip. Preserve the existing map entries, add the other named regions and mark them visited. Add only cells already observed on a map without the selected region. The extra covered cells can extend beyond its borders. No exact cell polygon or trophy trigger is inferred.

All 33 eligible choices on the early save produced 51 named entries and 51 visits. Reapplying each choice made no further change. With Saint Attaway Islands reserved, 682 of 837 cells were revealed. Neither the 999% nor Company Cars save has an eligible region. Test in game by travelling to the remaining region, saving and reloading to check its flag and the surrounding fog.

[All topics](../README.md) · [AI file list](index.json)

Use the discovery section and category key. Fog, discovery and progress flags are independent.

## Guides and data

- [08-poi-discovery.md](../../08-poi-discovery.md)
- [14-discovery-map.md](../../14-discovery-map.md)
- [24-fog-of-war.md](../../24-fog-of-war.md)
- [region-visits-fields.tsv](../../sections/map/region-visits-fields.tsv)

## Catalogs

- [discovery-catalog.json](../../generated/discovery-catalog.json)
- [discovery-categories.json](../../generated/discovery-categories.json)
- [fog-catalog.json](../../generated/fog-catalog.json)
- [fog-meta.json](../../generated/fog-meta.json)
- [fog-named.json](../../generated/fog-named.json)
- [permanent-stat-upgrades-world.json](../../generated/permanent-stat-upgrades-world.json)
- [teleport-catalog.json](../../generated/teleport-catalog.json)

## Reference logic

- [region_visits.py](../../../app/region_visits.py)
- [discovery.py](../../engine/discovery.py)
- [fog.py](../../engine/fog.py)
- [fogdata.py](../../engine/fogdata.py)
- [fogleave.py](../../engine/fogleave.py)
- [teleport.py](../../engine/teleport.py)
- [teleportdata.py](../../engine/teleportdata.py)

## Constants

- [discovery__BLOCKED.json](../../generated/named/full/discovery__BLOCKED.json)
- [discovery__CATEGORIES.json](../../generated/named/full/discovery__CATEGORIES.json)
- [fog__AVOID.json](../../generated/named/full/fog__AVOID.json)
- [fog__LEAVE_PREFER.json](../../generated/named/full/fog__LEAVE_PREFER.json)
- [fog__PLACE.json](../../generated/named/full/fog__PLACE.json)
- [fogdata__CELLS.json](../../generated/named/full/fogdata__CELLS.json)
- [fogleave__SNAPSHOTS.json](../../generated/named/full/fogleave__SNAPSHOTS.json)
- [teleport__AXES.json](../../generated/named/full/teleport__AXES.json)
- [teleport__LEVELS.json](../../generated/named/full/teleport__LEVELS.json)
- [teleport__MARKER_LABEL.json](../../generated/named/full/teleport__MARKER_LABEL.json)
- [teleport__Z_RANGE.json](../../generated/named/full/teleport__Z_RANGE.json)
- [teleportdata__AREA_ORDER.json](../../generated/named/full/teleportdata__AREA_ORDER.json)
- [teleportdata__SPOTS.json](../../generated/named/full/teleportdata__SPOTS.json)
