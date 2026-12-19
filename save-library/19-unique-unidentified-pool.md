# 19 — Unidentified Unique pool (hash ID playground)

## What it is

UniqueCollectibles keys **with no group name** in the engine’s known sets. This is the pool used for binary-elim (1010 murals, playlists, etc.).

## Live export

`generated/unique-unidentified-pool.json`

The reference pool now contains **85** keys. Facial hair scan `ddc7ab2b` is resolved as [Lumberjack](22-outfits-tattoos-styles.md). Of the original 97, five belong to Belpoint Strait and six to Bobcat Dive Site. See [Kenton pairings](generated/kenton-treasures.json). Always re-export from the save you’re editing.

## Known pins

| Thing | Hash | Notes |
|-------|------|-------|
| Vault Radio **poster** Unique | `03b2ce68` | In unnamed pool |
| Vault Radio **station** unlock | `914c61b6` | `radio.VAULT` — **not** Unique |
| Suspected 1010 parent Unique | `071074bd` | Elim; unverified after post theory |
| 1010 murals (SCAN146 #99–103) | `59818da8` … `ae5f1960` | See `generated/1010-murals-world.json` — **not** “the whole pool” |
| collab1010 gallery gate | post `5f5eeb7e` | Snapmatic / social slot 89 |

## Method

Same as [04-hash-identification.md](04-hash-identification.md) / `notes/unidentified85-forget.md`:

1. Export pool hashes
2. Forget half → load → see what vanished
3. Recurse until mural/playlist/dive site pinned
4. Record `hash → label` back into library

## Related

- `notes/1010-murals-and-session.md` — murals are SCAN146, not “gallery Unique-85” as a whole
- `generated/1010-murals-world.json` — 5 named murals + Dealer’s Choice unlock
- Honest ID queue: `generated/NEEDS-TRANSLATION.json` (**unique-unidentified** + discovery unnamed + a few vehicles)
- Script: `tools/edit_workspace/_forget_unidentified85.py` (expects 85 on that baseline)
