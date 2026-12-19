# 03 — Engine modules (apply surface)

Bundled (GPL) feature modules:

`engine/` — see [LICENSE](engine/LICENSE), [NOTICE](engine/NOTICE) and [bundle notes](engine/README.md).

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage) — this is a modified redistribution, not the official app.

## Index

Use [packaged-engine.tsv](sections/format/packaged-engine.tsv) for this release. The build checks every listed module against the bytes in the archive. A 1 means a top-level function named read or apply exists. A 0 can still indicate a helper or a module with specialized entry points.

## Which rules govern an edit?

For a named editor operation, follow its local handler and the modified engine functions it actually calls. For an engine script, inspect the packaged module and the selected options. An upstream guide can explain intent but cannot establish which bytes this build writes. Compare the module digest before carrying a rule across releases.

The [field index](sections/stats/field-index.tsv) describes stored rows. The [activity guide](sections/activities/field-guide.md) describes how several operations combine those rows. The editor handlers in the project under `demo/` are separate from the engine shipped here. A Mode value names an editor dispatch path, not a callable engine function.

When documenting a change, identify the operation, source section, complete key, type, accepted inputs, linked writes and verification method. Separate a code observation, a successful save round trip and an in-game result. Keep an untested reward dependency explicit.

## Import

```python
import sys
sys.path.insert(0, "engine")  # Run from the extracted library root.
```

## Core apply modules (by domain)

| Domain | Modules |
|--------|---------|
| Collectibles | `collectibles2`, `hoops`, `fencing` |
| Discovery / map | `discovery`, `fog`, `compendium`, `vehicles_compendium` |
| Stats / money | `savedit`, `money` (section IO), `player`, `levels`, `growth` |
| Inventory / guns | `items`, `guns`, `gungear`, `weaponunlocks`, `ammo`, `consumables` |
| Activities | `activities`, `activities2`, `gyms`, `rangerewards`, `robberies`, `gangs` |
| Story / social | `socialposts`, `storyfixes`, `storyblock`, `sidemissions`, `encounters`, `tasks` |
| Appearance | `outfits`, `outfiteditor`, `tattoos`, `barber`, `nails`, `charlooks` |
| World / phone | `world`, `newsapp`, `radio`, `phonecontacts` |
| Vehicles garage | `garage`, `garagestock`, `garagepaint`, … |

## Generated per-module dumps

| Index | What |
|-------|------|
| `generated/apply-modules-index.json` | Historical apply scan with sample keys |
| `generated/garage-modules-index.json` | Historical garage scan |
| `generated/<module>-catalog.json` | Consts + live read when available |
| `generated/domain-coverage.json` | Domain → chapter map |

Historical dumps can include modules outside the distributed subset. Check the packaged list before importing one. Billiards uses `activities2` and the Pool records. The upstream poolrouting module concerns network services.

## Rule

If a module has `read`/`apply`, **use it**. Hand-editing section text is last resort and high risk (especially Inventory `d3f59a5e`).
