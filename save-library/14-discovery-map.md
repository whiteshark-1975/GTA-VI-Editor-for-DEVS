# 14 — Map Discovery categories

## Section

| Hash | Module |
|------|--------|
| `940e954d` | `discovery.SEC` |

## Catalog

`generated/discovery-categories.json` — **73** categories:

- **51** with names
- **22** unnamed (`known: false`) — hash ID work ([04](04-hash-identification.md))

Each row: `hash`, `size` (bit count / of), `name`, `kind`, `bits`.

Examples:

| Hash | Size | Name | Kind |
|------|-----:|------|------|
| `0f25b442` | 202 | Under the bridge | stunt |
| (see JSON) | … | Stunt / POI / unknown | … |

## How to

Completing a category (or setting its bits) reveals related pins. Keep Discovery consistent with per-location stats (stunts, etc.).

POI prose: [08-poi-discovery.md](08-poi-discovery.md) · `notes/reference/poi-discovery.md`

## Ahol parallel test

[Open ahol](sections/ahol/records.md#ahol-parallel-test)

## WAiNK scan review

[Open waink](sections/waink/records.md#waink-scan-review)

## Unnamed queue

Filter `generated/NEEDS-TRANSLATION.json` where `domain == "discovery-category"`.
