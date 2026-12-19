# Racing and race challenges

## Engine modules

| Module | Collections (approx) |
|--------|----------------------|
| `activities.py` | SPOTS 18 |
| `activities2.py` | drones 42, races, ranges, ContentPools |
| `fencing.py` | FENCES 9 |
| `hoops.py` | 100 — `generated/hoops-county.json` |
| `gyms.py` | 8 — `generated/gyms.json` |
| `rangerewards.py` | awards/rewards — `generated/range-rewards.json` |


## Progress → Activities → Racing

The six Progress screens and map filters agree on 40 unique races. In menu order,
the reference save displays the following values. Both unique columns show full
completion for each group. The other columns count repeat attempts and earnings.

| Group | Unique entered and won | Entered | Won | Cash won | Lost | Map split |
|---|---:|---:|---:|---:|---:|---|
| Hit 'n' Run VC | 9/9 | 84 | 73 | $226,738 | 11 | 3 + 2 + 2 + 2 |
| Animal Crackers | 8/8 | 73 | 58 | $212,454 | 15 | 2 + 2 + 2 + 2 |
| Gellhorn International Raceway | 11/11 | 155 | 129 | $540,510 | 26 | Keep It PG 5, Supercar 3, Superbike 3 |
| Boone Speedway | 2/2 | 24 | 22 | $37,400 | 2 | Elimination 2 |
| Ambrosia Raceway Park | 2/2 | 19 | 17 | $42,925 | 2 | Demolition 2 |
| Thrillbilly Mud Club | 8/8 | 89 | 77 | $232,001 | 12 | Dirt Track 6, Oval Track 2 |

The saved VC unique win counter is 10 while Progress shows 9/9. Keep the saved
counter intact. This example does not establish how the game handles every overflow.
Preserve all 41 individual race records. The group totals alone cannot identify
which record accounts for the difference.


## Race reward repairs

Both unlocks were confirmed in-game on a repaired copy of the active sample. All 13 individual medals were already gold while both reward states were still 13. The medal records, shop unlocks and fitted vehicle parts are separate.

| Reward | Gold requirement | Unlock section | Unlock ID | Locked → unlocked |
|---|---|---|---|---|
| Coal Roll | All six Thrillbilly Mud Club challenges | `7f587594` | `6652b187` | 13 → 14 |
| Red Headlights (Red LEDs) | All seven challenges outside Mud Club | `6df5d2cf` | `cbb3299d` | 13 → 15 |

Session `20261216-192958`, SARC0001 shows Red Headlights at 14 after the in-game unlock was confirmed. Both 14 and 15 have the unlock bit set. Preserve either unlocked state when reading. The verified repair target from 13 remains 15.

Read each challenge below from Stats `0635cbd9`, base `highestmedal` (`88b7a27f`), owner `story000` (`5b5eeffe`). Require value 4 for each relevant qualifier. Match the reward ID in `UnlockItemHashArray` (`c17a88eb`) and use the same position in `UnlockItemPackedDataArray` (`d681b464`). Positions vary by save. [Reward catalog](../../generated/race-rewards.tsv)

The standalone Windows hotfix accepts a decrypted JSAV under any slot name. Only a supported locked state of 13 qualifies. Skip absent, unfamiliar or already unlocked records. Preserve all unrelated bytes, verify by reading the output back and write a separate copy with the original filename. The two verified changes together alter exactly two bytes on the active sample. The Red LEDs shop entry is under Front Tint. Item `1519d9c1` and part `701cdf46` are distinct from the unlock ID.


## Named range pools (sample = all 12 present)

`generated/contentpools-race-range-map.json`

| Venue | Courses (pool ids) |
|-------|--------------------|
| **griffin** (Balsero) | 3point `04568609`, hook `221f58b9`, loop `29599ac6`, compound `497a0275`, maze `63acff42`, villa `757835cd` |
| **rodgers** (Port Gellhorn) | alien `7dd2739b`, copsandrobbers `b3583c6e`, hunting `b4f50292`, market `d18158f7`, saloon `e4621753`, undead `eafc3832` |

Gold medals line = **42** (= sum of tier challenges). All-gold rewards: Nightmare KZ-59 (Rodgers), Pocketblast DSG (Griffin), M306 TMR (Gear Up + all).


## Race groups

`generated/race-groups-map.json` — **41** race hashes from sample + engine.

| Group | Size | Mapped races | Source |
|-------|-----:|-------------:|--------|
| Hit 'n' Run VC (`vcgroup`) | 9 | all 9 in `VC_RACES` | stats screen |
| Thrillbilly Mud Club | 8 | 1 known (`ff7f818a`) | guides |
| Gellhorn Raceway | 11 | 0 | guides |
| Boone Speedway | 2 | 0 | guides |
| Ambrosia | 2 | 0 | guides |
| Animal Crackers (`lcgroup`) | 8 | 0 | elimination |
| *(outside groups)* | 1 | — | 41 rows vs 40 group sum |

Checklist needs **30** unique wins. Sample SARC0000: `uniqueraceswon` = 41 (all rows).

Race challenges + known medal ints: same JSON (`challenges` array). Unlocks: `unlock_racing_*` / `unlock_race_challenge_*` / drone payment flags.

