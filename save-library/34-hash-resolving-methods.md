# 34 — Hash resolving methods

Use this when the hash list and the name list are both known and the pairs are not. Two methods. Pick from what the game shows on that row.

## Stateless — checkmark only

The row has no readable number. The only signal is the Complete / Not Complete split list: which names flipped, not a count.

One clean load per test. Only the hashes in that test are marked complete.

### 100 hashes → 20 loads

**Tests 1–10: grouping.** Split the 100 hashes into 10 groups of 10. Each test marks one group complete. The 10 names that flip belong to that group. Inside the group the pairs are still open.

**Tests 11–20: identification.** Take slot 1 from every group (10 hashes, one from each). Mark those complete. Each flipped name can belong to only one group, so the name that flips inside a group is that slot’s hash. Repeat for slots 2 through 10.

| Stage | Loads | Result |
|-------|------:|--------|
| Grouping | 10 | 10 groups of 10 |
| Identification | 10 | 100 hash/name pairs |
| Total | 20 | 100 identified |

Same split for any count: about √N groups, then √N slot passes. 25 names is 5 + 5. 40 is 8 + 5. 202 is 15 + 14.

## With stats — read the number

The list prints a stat (time, speed, distance, height, flips, rolls, count). One load identifies a whole batch.

Write a different readable value on the same child for each hash in the batch. Load. The number next to a name is that hash. Values in the batch must not match a number already on the list.

| Visible stats | One load |
|---------------|----------|
| 1 | 40 or 50 hashes, all on that stat |
| 2 | 40 on stat 1 and 40 on stat 2 (80) |

Each extra stat the list prints is another 40 in that same load.

Jump children the card can print: `fastesttime`, `fastestspeed`, `farthestdist`, `maxairtime`, `mostheightgained`, `mostflips`, `mostrolls`. Field meanings: [16](16-stunts-jumps-flights.md).
