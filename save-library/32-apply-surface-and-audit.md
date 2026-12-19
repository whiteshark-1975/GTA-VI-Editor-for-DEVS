# 32 — Apply surface & library audit

## Apply surface (complete index)

`generated/apply-modules-index.json` — **55** modules exposing `apply()`.

Use this as the checklist of every writable feature. Pair with domain chapters in [00-index](sections/README.md).

Garage family (16): `generated/garage-modules-index.json`.

## Sample save

Use a copy of `sample-save/SARC0001`. Earlier SARC0000 observations are historical.

## Hash ID queues (honest unknown)

| Queue | Count | File |
|-------|------:|------|
| Unique unidentified | 85 | `unique-unidentified-pool.json` |
| Discovery categories unnamed | 22 | inside `NEEDS-TRANSLATION.json` |
| **NEEDS total** | **107** | `NEEDS-TRANSLATION.json` / `NEEDS-BY-DOMAIN.json` |

Method: [04](04-hash-identification.md). Pins already known: [19](19-unique-unidentified-pool.md), `1010-murals-world.json`.

## Race group membership (engine-limited)

41 race rows; only **VC (9)** fully mapped + **1** Mud Club. Remaining **31** unmapped — not omitted by accident; engine comments say group membership is not in the save. Documented in `race-groups-map.json`.

## Reproduce workflow

[01](sections/format/README.md) + [30](sections/format/README.md).

## Catalog inventory

`generated/CATALOG-INDEX.json` — all generated JSON + sizes.  
`generated/domain-coverage.json` — domain → chapter map.  

## What “complete” means here

- Use the topic guides and editor source for each domain.
- Every `apply()` module is indexed
- Known hashes are catalogued; unknown hashes are queued (not dropped)
- The public source covers local editing only. Console transfer tools are excluded.
- Standing gaps that need **in-game** binary-elim (Unique members, race→group) are explicit — not silently skipped
