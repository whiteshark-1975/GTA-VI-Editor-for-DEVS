# Ahol street art

## Ahol parallel test

R10 complete. All 112 hashes were covered. G8–G14 and R2–R10 supplied 16 complete reports. R1 was stored with 12 of 14 and excluded from the exact solver. Piece 008 (f62d8090) is Wheels by direct observation. The other 111 still admit multiple categories. The solver does not identify individual map pins.

[Filter the 112 hash rows by possible category](../../generated/ahol-hash-candidates.tsv). Multiple options indicate ambiguity.

Run `python -B save-library/tools/ahol_candidates.py` with SciPy to rebuild both tables. An optional path to the counter's exported counts TSV supplies newer stored runs. The solver assigns each piece exactly one category and enforces the category counts in every complete run. It retains each assignment that appears in at least one feasible solution. It skips partial runs and does not assume the disputed map totals. The Ahol counter's live filter checks category presence across stored complete runs, so it may show more possibilities than the solver.

### Follow-up batches

After collecting all run counts, use each hash's two scheduled appearances to narrow its possible categories. Keep inconsistent runs such as R1 separate. A category assignment is forced only when all valid solutions agree. For follow-up tests, select at most one piece per category per load. Prefer hashes with disjoint candidate categories so the observed counters identify which hash produced each change.

For unresolved batches with one hit in each of several categories, give each hash a distinct nonzero four-bit number (1–11). In four additional loads on the clean baseline, enable a hash when its corresponding bit is set. The four readings for a category identify its hash if the readings are reliable and each category occurs once. Recheck collisions and missing results. Exact map positions require separate marker evidence.

Using current map counts, 15 loads cover 112 known-category pieces with at most one per category. Containers determine the minimum. The TV total remains provisional. Do not schedule a specific piece as confirmed based only on a guessed assignment.

For player Ahol count reports, treat omitted categories as zero. [Round 1](../../generated/ahol-tracker-r10.json) totals 12 against 14 active records. Keep the two-piece difference unresolved.

[G10 observations](../../generated/ahol-tracker-r10.json) account for all 13 active pieces, including four Chairs. G9 and G10 together cover all 11 category labels. G10 supplied counts only, so the in-game Chairs denominator remains unconfirmed.

[G9 observations](../../generated/ahol-tracker-r10.json) account for all 13 active pieces across ten visible categories, superseding the initial estimate of nine categories. Chairs appears in game text and the map but was absent from the report. TVs showed 1/6 against eight map markers. Keep the discrepancy open. G8 piece 008 was inactive, so the G9 Wheels result belongs to another piece. No G9 individual pairings are established.

G8 showed **Wheels 1/9** with only Ahol 008 (`0xf62d8090`) active. Later observations used 11 labels. The initial estimate of nine categories is superseded. The individual Wheels marker remains unknown.

The [112 Ahol keys and planned runs](../../generated/ahol-hash-candidates.tsv) are independent of SCAN146. The [112 map markers](../../generated/ahol-map-markers.tsv) come from Save Garage 1.63.1, GTAVIMap street-art data. The 11 repeated labels require precise marker locations. Never join these files by row order. No individual pairing is confirmed by the schedule.

G8 isolated Ahol 008 alongside ten WAiNK records. A previous save linked piece 008 with discovery bit 7. The Gone Fishing baseline had no Ahol discovery record. The test left that section untouched. A category count alone cannot identify the pin.

