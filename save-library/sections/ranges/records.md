# Shooting ranges

## Race Challenges

The [13 medal events](../../generated/named/race-challenges.json) include ten timed trials and three scored stunt runs. Each internal name hashes to its Stats qualifier under owner `story000`. The table follows map order. Keep the engine's positional edit order separate and join by qualifier. These IDs do not identify individual competitive races.

| Venue | Challenge | Hash | Internal name | Map result | Stats value |
|---|---|---|---|---:|---:|
| Waning Sands | Motocross Stunt Run | `5d16f293` | `waningsandsmx` | 900 points | 900 points |
| Hamlet | BMX Stunt Run | `4f1f599e` | `hamletbackyardbmx` | 1500 points | 1500 points |
| Mount Kalaga | Cycling Trial | `e656ded1` | `mountkalagadownhillmtb` | 70000 ms | 70000 ms |
| Thrillbilly Mud Club | Air Time Stunt Run | `1dcf1743` | `mudclubairtime` | 120 points | 120 points |
| Thrillbilly Mud Club | Swamp Run Trial | `51fbd5e3` | `mudclubswamprun` | 28000 ms | 28000 ms |
| Thrillbilly Mud Club | Hill Climb Trial | `db9cc39d` | `mudclubhillclimb` | 25000 ms | 25000 ms |
| Thrillbilly Mud Club | Dirt Track Trial | `9caae678` | `mudclubmxambienttimetrial` | 150000 ms | 62643 ms |
| Thrillbilly Mud Club | Oval Trial | `5f1c728d` | `mudclubmudovalambienttimetrial` | 18000 ms | 18000 ms |
| Thrillbilly Mud Club | Drag Trial | `90bfb16a` | `mudclubdragstrip` | 8500 ms | 8500 ms |
| Boone Speedway | Speedway Trial | `751cc590` | `hamletambienttimetrial` | 27000 ms | 27000 ms |
| Gellhorn Raceway | Raceway Trial | `f1ce4060` | `gellhornracewayambienttimetrial` | 40000 ms | 40000 ms |
| Gellhorn Raceway | Dragway Trial | `ac802adf` | `gellhornracewaydragstrip` | 8500 ms | 8500 ms |
| Ambrosia Raceway | Raceway Trial | `83bc934e` | `ambrosiaambienttimetrial` | 12000 ms | 12000 ms |

Values are reference observations, never defaults. All 13 had `highestmedal = 4`. Twelve map cards showed gold. Swamp Run's result comes from the map export and Stats only. Its on-screen time remains unchecked.

Dirt Track Trial displayed 2:30.00, matching the exported map value of 150000 ms. Stats held 62643 ms (1:02.643). Preserve both values independently. Read the map record from ScriptContentPersistent where its key is known, and use `besttime` or `bestscore` for Stats. The two drag trials share a time, so time alone cannot identify an event.


## Shooting Ranges menu and course hashes

Progress shows **14 cards** in menu order. Read the Stats section `0635cbd9`
with `Stats.value(base, qualifier, owner)`. Use qualifier zero for each venue.

| Slot | Venue | Owner | Owner hash | Time at range (stored ms) | Shots fired | Ranges unlocked | Medals |
|---|---|---|---|---|---:|---:|---:|
| 1 | Rodgers Ranch & Shooting Range | `rodgers` | `a510dffc` | 00:04:12 (252366) | 169 | 6/6 | 72/72 |
| 8 | Griffin Shooting Range | `griffin` | `7267abb1` | 00:32:44 (1964115) | 346 | 6/6 | 54/54 |

The four venue fields in table order are `totalplayingtimems` (`fcf37417`),
`shots` (`bac2b791`), `shootingrangecoursesunlocked` (`b39d03a1`) and
`shootingrangetotalmedals` (`cc1c74f4`). Read venue shots directly.
Course shots use the same base with a difficulty qualifier and a course owner.

### Course cards

The two venue cards occupy slots 1 and 8. The first difficulty on each of the
12 course cards matched exactly one saved record by difficulty, gold medal,
displayed result, bullseyes and rounded accuracy. Other difficulties were not
individually checked on screen. The hash identifies the owner and the tier is
the qualifier.

| Slot | Course | Owner hash | First tier | Best score or time | Bullseyes | Accuracy |
|---|---|---|---|---:|---:|---:|
| 2 | Saloon (rodgerssaloonrange) | `ab5f3da1` | Beginner | 2099 | 5 | 83% |
| 3 | Hunting (rodgershuntingrange) | `39c71eea` | Beginner | 1200 | 5 | 88% |
| 4 | Zombie (rodgersundeadrange) | `8e14fb43` | Beginner | 3300 | 10 | 65% |
| 5 | Cops & Robbers (rodgerscopsandrobbersrange) | `4f07285c` | Beginner | 1275 | 10 | 80% |
| 6 | Market (rodgersmarketrange) | `c74f6967` | Beginner | 00:01.87 | 8 | 86% |
| 7 | Alien (rodgersalienrange) | `646a68fc` | Beginner | 2124 | 5 | 86% |
| 9 | 3-Point (griffin3pointrange) | `2da06564` | Beginner | 00:27.01 | 34 | 90% |
| 10 | Hook (griffinhookrange) | `00167f88` | Beginner | 00:34.37 | 10 | 83% |
| 11 | Loop (griffinlooprange) | `e93f1518` | Beginner | 00:59.68 | 9 | 88% |
| 12 | Maze (griffinmazerange) | `d7e7a910` | Intermediate | 00:58.60 | 10 | 87% |
| 13 | Compound (griffincompoundrange) | `9d80e001` | Intermediate | 01:10.50 | 6 | 84% |
| 14 | Villa (griffinvillarange) | `29e41e4c` | Intermediate | 00:37.79 | 9 | 56% |

Market and all Griffin courses use `bestscore` as milliseconds. Display
hundredths by truncating the last millisecond digit. Villa measures remaining
time. Keep the full stored precision when editing. Zombie uses the internal
name `rodgersundeadrange`.

### Difficulty qualifiers and result fields

| Menu slots | Courses | Difficulty order | Saved records |
|---|---|---|---:|
| 2–7 | All six Rodgers courses | Beginner, Intermediate, Advanced, Master | 24 |
| 9–11 | 3-Point, Hook, Loop | Beginner, Intermediate, Advanced | 9 |
| 12–14 | Maze, Compound, Villa | Intermediate, Advanced, Master | 9 |

The qualifier hashes are Beginner `51af2b7e`, Intermediate `f2be5437`,
Advanced `0b71a8a7` and Master `f21da8b2`. Resolve each record by owner and
qualifier. Engine iteration order differs from menu order.

Both reference saves contain all ten fields below on all 42 course difficulties.

| Stats base | Base hash | Meaning |
|---|---|---|
| `highestmedal` | `88b7a27f` | 0 none, 1 passed, 2 bronze, 3 silver, 4 gold |
| `bestscore` | `28c2ae44` | Points or milliseconds according to the course |
| `recentscore` | `dbf11358` | Most recent result, separate from the best |
| `bullseyes` | `d47646d8` | Bullseye count |
| `accuracy` | `9eee75df` | Stored percentage, displayed rounded to a whole percent |
| `shots` | `bac2b791` | Shots on this difficulty |
| `hits` | `bcb81c29` | Hits on this difficulty |
| `timescompleted` | `6fb7dc51` | Completion count |
| `timescancelled` | `d0a17c70` | Cancellation count |
| `unlocked` | `19759604` | Difficulty unlock flag |

For example, `Stats.value("bestscore", "beginner", "griffin3pointrange")`
returns 27017 in the sample. The menu shows 00:27.01. Neither save has
`besttime` (`8a04ad88`) for any of the 42 range difficulties.

Each gold difficulty contributes three cumulative medals, silver two and bronze
one. None and passed contribute zero. This gives 24 × 3 at Rodgers and 18 × 3
at Griffin. The checklist counts **42 gold difficulties**. For individual edits,
compare `activities2._medal_counts` before and after the change and verify the
affected totals after rebuilding. Crossing zero completions also changes
`uniquechallengescompleted` for the course and venue.


## ContentPools / venues (critical)

Full dump: `generated/activities2-pools.json`

| Pool | Id (hex) | Content |
|------|----------|---------|
| Drone | `49400941` | 42 courses |
| Vice City | `84f50707` | 7 |
| LC | `baa70621` | 8 |
| Gellhorn | `bfaffcf7` | 4 |
| Offroad | `9ec1083f` | — |

Also: `RACE_POOL` / `RACE_CONTENT`, `RANGE_CONTENT` (12), `MUD_CONTENT`, `POOL_NAME` (19), `POOL_PLACES`, `POOL_VENUES`.

Full sets the unlock-list bit for a race, range, or drone the lists already contain. A ContentPools object the save does not already have is not created. That object is what a first visit adds. The apply does not invent it ([06](../../06-completion-dead-angles.md)).

Bret / story / meditation: [31](../../31-contentpools-bret-story.md).

