# 32 — Apply surface & library audit

## Apply surface (complete index)

`generated/apply-modules-index.json` — **55** modules exposing `apply()`.

Use this as the checklist of every writable feature. Pair with domain chapters in [00-index](sections/README.md).

Garage family (16): `generated/garage-modules-index.json`.

## Sample save

`sample-save/SARC0000` is a reference save. **Read only.** Most `generated/sample-*-live.json` files are already reads of that blob.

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
`generated/LIBRARY-AUDIT.json` — machine audit (sample present, apply count, NEEDS, branding scan).

## What “complete” means here

- Every major domain has a chapter + engine/live extract
- Every `apply()` module is indexed
- Known hashes are catalogued; unknown hashes are queued (not dropped)
- Operator reproduce path (editor session + PS5 shuttle) is written end-to-end
- Standing gaps that need **in-game** binary-elim (Unique members, race→group) are explicit — not silently skipped
