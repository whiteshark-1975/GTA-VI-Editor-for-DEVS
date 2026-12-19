# 16 — Stunts, jumps, bridges, flights

## The jump hash and its stats

Each jump hash is the parent. The card reads children on that same hash. Detail and the same rule for races and robberies: [05](05-hard-won.md).

| Child | Meaning |
|-------|---------|
| `found` | The jump is known |
| `completionstate` | `1` landed. `3` landed plus the stunt-jump challenge, or a base jump under par |
| `numtimescompleted` | Repeat count |
| `partimecompleted` | Base jumps only. The par tick |
| `farthestdist`, `fastestspeed`, `maxairtime`, `mostheightgained` | The run. Also `activity_distance_in` where that row exists. `mostflips` and `mostrolls` are on the jumps that have them |

“Mark done” writes `found` and `completionstate` 1. The same edit writes the run when `records` is sent: `[fastestspeed, farthestdist, maxairtime, mostheightgained]`. `[0, 0, 0, 0]` writes a zero run. Leaving `records` out leaves the run as it is. A new save has those rows at 0 until this edit writes them.

Under-the-bridge and knife flights stay at `completionstate` 1. No save holds them at 3, and they have no challenge counter.

### Separate run value

The unqualified Total owner has an `activity_distance_in` int64 per stunt qualifier. The 25 BASE jumps use the stored time in milliseconds. There are also 130 stunt jump and 242 flight rows. In the reviewed late-game save, 24 jump values were positive. Seventeen equalled `maxairtime` and seven differed. All 52 positive flight values equalled `maxairtime`. Many other records had a zero in this field and positive airtime. The Chapter 4 checkpoint had four positive jump values, all equal to airtime. These observations do not establish the units or aggregation rule for the 372 non-BASE rows. Preserve the two fields independently. Never infer metres from the internal name.

Unpaired hash↔name on these lists: [34](34-hash-resolving-methods.md). Checkmark only, or a faked stat read in batches of 40 or 50.

## Stunt jumps (130)

| Need | Value |
|------|-------|
| Found | `completionstate = 1` |
| Challenge | **`3`** (+ challenge counters) |
| Progress lines | discovered / completed / challenges completed |

Hashes, every one named: `generated/named/stunt-jumps.json` (130 place names). The old `generated/ref-stunt-jumps.json` scrape is not the list. 
Editor: `notes/send-explore-editor/stunt-jump-editor.md` 
[Stunt jump pins, hashes and challenges](generated/named/stunt-jumps.json)

## Base jumps (25)

[All 25 jumps, par limits and observed results](sections/stunts/base-jumps.tsv). The maximum edited time is one millisecond under par. Reading preserves existing values. Maven Residences was already known. The other 24 labels were matched by best time.

The in-game cards from the [16 December stream](https://www.youtube.com/watch?v=fcyHOlJIMk4) matched 25 distinct personal bests in SARC0001 session 20261216-192958. Menu position follows the observed distance order. Catalog pins remain stable. Bluegrass showed 1.10:000 (70 s) and Mount Kalaga showed 1.7:000 (interpreted as 67 s).

## Under the bridge (202)

The [242 flight pairings](generated/flight-map-pairings-242.tsv) include 202 bridge flights and 40 knife flights. Save Garage 1.63.1 bundles GTAVIMap data by jeanropke in `ui/map/places.json`. Within each category, the same marker index supplies the hash (`k`), map label (`t`) and marker ID. Each hash set exactly matches its engine list and generated catalog. These are map labels. In-game wording may differ.

## Knife flights (40)

All 40 hashes: `generated/named/knife-flights.json`. Shared pool with the bridge family — see `notes/reference/knife-flights.md`. 
`hasCard: false` style rows: disable card editors.

## Engine / explore UI

`notes/send-explore-editor/explore-editor.md` — unified explore fill rules, `hasCard`, neverTouch Wyman.
