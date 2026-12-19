# 26 — Social posts / missed events

## Engine

`socialposts.py` — re-offer **missed**, time-limited social side activities (experimental).

| File | What |
|------|------|
| `generated/socialposts-engine.json` | Engine constants + sample live read |
| `generated/sample-social-missed-live.json` | Live `events` / chapter from sample SARC0000 |

Prefer `socialposts.read` / `apply` — do not invent posts. States: `missed` / `done` / `open` / `unopened` (chapter-gated).

## Related story

| Module | Role | Dump |
|--------|------|------|
| `storyfixes.py` | Story repair flags | — |
| `storyblock.py` | Mission-sold guns/clothes | `sample-storyblock-live.json` · [31](31-contentpools-bret-story.md) |
| `encounters.py` | Cooldown encounters | — |
| `sidemissions.py` | Side missions / Hit 'n' Run pools | — |
| `heistprep.py` | Heist prep / towers | `heistprep-catalog.json` |
| `fencing.py` | Fence $ lines | `fencing-catalog.json` |

Furry reward kit: Furry DW-9 `879291fc` — remove via gungear if unwanted ([13](13-weapons-discovery.md)).

## Hash ID

Missables often need **news article + social post + inventory reward** together — diff before/after when pinning.
