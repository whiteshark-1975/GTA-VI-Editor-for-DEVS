# 29 — Misc apply modules (easy to miss)

Indexed in `generated/engine-modules.json`. Short notes for modules not given their own long chapter.

| Module | Role | Caution |
|--------|------|---------|
| `heistprep` | Heist preparation flags | Don’t force final-mission readiness early |
| `hideoutwatches` | Gang hideout watch rewards / stuck repairs | Experimental repairs; verify inventory |
| `teleport` | Player/world teleport state | Optional; refuse if feature flagged off |
| `storyhair` | Story-driven hair locks | Story coupling |
| `lookrepair` / `invrepair` | Repair damaged looks / inventory layouts | Use when `items_layout` / damaged views |
| `invslots` | Slot layout helpers | |
| `removeclothes` | Strip garments | Deny lists: `generated/garment-story-deny.json` |
| `storyblock` | Mission-sold guns/clothes still pending | Historical storyblock observation |
| Bret decks | Target decks counter `a49f352b` / 15 | `generated/bret-target-decks.json` · [31](31-contentpools-bret-story.md) |
| Meditation | `totalmeditations` (PS5-tested) | `generated/meditation-stat.json` |
| `mmchar` | Multiplayer/character bridge bits if present | Story saves may no-op |
| `garagetracker` | Vehicle tracker flags | |
| `assetgrant` | Grant helpers | Prefer domain modules |
| `shopintros` | Shop first-visit intros — `generated/shop-intros.json` | |
| `rangerewards` | Range unlock awards | Pair with range score fills |
| `hideoutwatches` + `gangs` | Watch stuck on board | Clear with gang/hideout repair only when proven |

| `tasks` / `checklist` | Side-task counter + 100% lines | `tasks-catalog.json`, Historical checklist observation |
| `sidemissions` | Optional / Hit 'n' Run style tasks | Historical sidemissions observation |
| `world` | World flags | `world-catalog.json` |
| `phonecontacts` | Contacts list | `phonecontacts-catalog.json` |
| `savebrowse` | Browse/helper (rarely needed) | in `apply-modules-index.json` |
| `teleport` | Map teleport (needs grid data file) | `teleport-catalog.json` |
| `cheatdata` / `trophydata` | Cheats + trophies | [23](23-challenges-cheats.md) |

Always prefer `read` then `apply` with documented choice keys; refuse experimental without opt-in.
