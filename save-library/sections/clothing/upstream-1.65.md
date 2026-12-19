# Save Garage 1.65.0 appearance reference

The [release notes](https://github.com/NotHGM/save-garage/releases/tag/v1.65.0) describe a searchable 3D catalogue including unowned items, entry by item code and experimental NPC outfits. Preview availability is separate from ownership.

Upstream forcelooksdata.py and charlooks.py describe Alien and Mangrove as experimental worn records. Their source data lacks a head kit and model. This path writes the worn record, outfit pointers and look-specific render cache while leaving the head record unchanged. Cache overrides are scoped to one application because other characters can share kits. The Alien preset omits hair kit 0x83675bce. This is a source comparison only. An unplayed save containing those cache entries cannot establish a successful in-game load.
