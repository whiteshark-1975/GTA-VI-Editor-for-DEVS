# 02 — Save format & sections

## Container

Decrypted story save is a **multi-section** blob (`featurelib.Save`):

- `ents[]` — per section metadata (hash + layout fields)
- `secs[]` — section **text** (JSON-like / typed save text the engine parses)
- `build()` / `set_text(sec_hash, text)` — rewrite one section

Live inventory (session `20261215-020936`): **82** sections, file ~2.55 MB — **all labeled** (savekeys + engine aliases + content-inferred). 
Catalogs: `generated/sarc-sections.json`, `generated/section-aliases-live.json`

## Named vs unnamed sections

| Source | Count | File |
|--------|------:|------|
| `savekeys.SECTION_NAMES` | 65 | `generated/section-names-catalog.json` |
| Key field names | 613 | `generated/key-names-catalog.json` |
| Unnamed in SECTION_NAMES but known in engine | see below | — |

### Critical section hashes (engine / money)

| Hash | Role | Module |
|------|------|--------|
| `d3f59a5e` | **Inventory** | `money.SEC_INV` — guns, kits, pocket, wardrobe |
| `0635cbd9` | **Stats** | `money.SEC_STAT` — Records, wanted times, counters |
| `6296c122` | **Ledger** | `money.SEC_LEDGER` |
| `940e954d` | **Discovery (map)** | `discovery.SEC` |
| `dbf71c51` | **Compendium** | `compendium` / `vehicles_compendium` |
| `6df5d2cf` | UnlockItem packed block 0 (id array + one state per id) | `weaponunlocks` |
| `7f587594` | UnlockItem packed block 1 (same pair of arrays) | `weaponunlocks` |
| `038b7dfc` / `84ca8078` | Unlock blocks 2–3 (usually empty) | `weaponunlocks` |
| `3000010d` | Challenges | `challenges.SEC` |
| `1ed95b5e` | Radio | `radio.SEC` |

Full live dump with sizes: `generated/sarc-sections.json`. 
Unresolved section labels: entries in `generated/NEEDS-TRANSLATION.json` with `domain: sarc-section`.

## Big pieces (logical)

| Area | What | Typical section |
|------|------|-----------------|
| DiscoverableMemory | Typed hash+flag lists (animals, vehicles, weapons, …) | (see engine / reference) |
| UniqueCollectibles | Fixed keys, `timestampsSec` + `stateFlags` | collectibles2 tables |
| InfiniteCollectibles | Counted cards / doubloons / … | collectibles2 |
| Discovery map | Category bits / completed list | `940e954d` |
| Stats | Counters + `totalprogressmade.*` | `0635cbd9` |
| Inventory | Characters’ item trees | `d3f59a5e` |
| Enterprises / gangs | Op records | gangs / enterprises |

## Flags cheat-sheet

| Domain | Found / done | Notes |
|--------|--------------|-------|
| UniqueCollectibles | `stateFlags = 5` | `7` = returned / sold-style |
| DiscoverableMemory animals/vehicles | often `3` examined | `1` = seen |
| Weapons DM | often `1` | |
| Unlock lists | **15** new + owned, **14** seen | The state is the child of the item id. `weaponunlocks` does not insert a missing id. [05](05-hard-won.md) |
| Stunt jumps | found `1`, challenge **`3`** | counters must match |
| Collectible cards table | `5` held-found | `7` sold/returned |
| Unlock variant owned | state **`15`** | `0` = not owned / stripped |

## Joaat

Many keys are `joaat("some_internal_string")`. Standout vehicles **must** be:

```text
joaat("vehiclepreset_" + preset_id)
```

Bare preset id is wrong. See `notes/reference/unique-vehicles.md`.

## Editing rule

Prefer engine `read` / `apply` over hand-patching section text. Hand edits corrupt layouts easily (inventory especially).
