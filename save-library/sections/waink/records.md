# WAiNK and underwater discoveries

## WAiNK scan review

### R10 reconciliation · 17 December 2026

[All 140 rows](../../generated/waink-r10-crosswalk.tsv) · [24 test manifests](../../generated/waink-test-manifests.tsv)

Each Phase 1 group contains ten hashes. Each Phase 2 round takes one position from every group. A name seen in both identifies their intersection. The 84 tracker pairs and eight independently recorded G6 names match distinct round positions. These account for all 31 landmarks, 35 curiosities, 23 sculptures and three named billboards. G6 had two missing observations, so its two residual underwater classifications rely on the round counters.

G2 R5 (998181d6) is the remaining billboard. Leonard, Lummox and Mariana occurred in R6, R7 and R8. Vice-Dale is inferred by exclusion. Verify the county before promoting it.

G12 had two named locations in R1 and R2, then eight tag slots. The remaining seven tag counts fall in G13 R1–R7. G13 R8 is underwater and R9–R10 are named. Across all rounds 32 underwater records match the reported counters. Add the separate known underwater record 046 for 33. No numbered beach tag or individual underwater marker was assigned from counts.

Rebuild the snapshot with `python -B save-library/tools/reconcile_r10.py` from the project root using the original 24 test workspaces. This uses the archived [WAiNK](../../generated/waink-tracker-r10.json) and [Ahol](../../generated/ahol-tracker-r10.json) tracker results. The historical scan146 session TSV keeps its pre-test classification to reproduce the original schedule.

### Original observations

Round 5 included one Peewees Billboard with unknown address. Treat the selected county as a placeholder and retain only the count until verified.

Gone Fishing showed eight No Flusher tags in G12 and seven in G13, accounting for all 15 map markers by count. The manual ticks represent counts only. Neither the chosen marker numbers nor the beach assignments establish group membership. Exclude these placeholders from individual pairing and elimination until independently verified.

The player also reported Junkyard T-Rex under Exploration as a standalone entry. Save Garage lists it under Sculptures. Both tracker filters use the same location 072 (map marker `17a46pl`, text ID `c4f3d559`). It contributes once and is outside the 33 underwater entries. This observation does not identify a scan hash.

On the Group 3 test, the player confirmed **1/33** under **Exploration → Underwater Discoveries**, next to the WAiNK tab. The total agrees with the 33 map markers and the library checklist. The counter alone does not identify the location or its scan key.

The pairing checklist includes 141 possible answers. IDs 001–108 keep the original map order. IDs 109–141 are [Exploration / Underwater Discoveries](../../generated/waink-exploration-33.tsv) from Save Garage 1.63.1, in the order of the underwater markers in ui/map/places.json. All names and marker IDs are distinct across the two lists. See the R10 table above for matched names.

The 14 groups of ten skip five known murals and underwater scan 046 (`0xe1551980`). Test 046 separately to verify its name. Keep the existing group order. [Group 1](../../generated/waink-phase1-group-01.json) and [Group 2](../../generated/waink-phase1-group-02.json) each have ten observed locations. The R10 table above supersedes the initial group-only records.

[Progress labels](../../generated/waink-progress-labels.tsv) lists 89 names with matching description keys in core/0898. The catalog groups them into 31 landmarks, 35 curiosities and 23 sculptures. Text IDs identify strings. The [shared scan list](../../generated/scan146-session-20261216-192958.tsv) gives the separate record IDs and timestamps for SARC0001 session 20261216-192958. All 146 numbered internal names reproduce their hashes.

The 99 retired provisional editor rows included 89 location names plus ten numbered No Flusher placeholders. The [Save Garage 1.63.1 map list](../../generated/waink-save-garage-108.tsv) contains 108 distinct markers across 31 landmarks, 35 curiosities, 23 sculptures, four Peewees billboards and 15 No Flusher tags (five Washington Beach and ten Ocean Beach). All 89 individual Progress labels matched by name and category ignoring capitalization. Marker data comes from [GTAVIMap](https://jeanropke.github.io/GTAVIMap/) by jeanropke, fetched 2026-12-06 for Save Garage ui/map/places.json. Marker IDs and text IDs are separate from save keys.

Running the installed 1.63.1 engine collectibles2.read on the 19:29:58 SARC0001 working copy returned 100/100 WAiNK checklist, 33/33 underwater checklist and 146/146 shared records. It declares 108 WAiNK entries and zero individually identified WAiNK keys. Its zero found placeholder cannot measure actual WAiNK progress. All 146 numbered keys agree with the library in order. The checklist target of 100 cannot resolve these totals. Confirm individual names with an isolated named scan or matching evidence before relying on them for edits.

The 115 decrypted session saves reviewed on 16 December had 12 distinct active scan sets including timestamps. The five consecutive single additions on 14 December from 11:12:35 to 12:35:40 were the known 1010 murals. In the 19:29:58 reference session, 107 entries share one timestamp and 33 unresolved entries have unique timestamps. The earlier 09:42:08 session has 146 distinct timestamps, but 142 consecutive gaps are exactly three seconds. Treat those times as potentially generated.

`activityloc_fishinghotspots` hashes to `55862f48` and `piplocation` hashes to `a452f0bf`. The 35-bit fishing group was previously mistaken for curiosities. Do not write it for WAiNK.

Scan via WAiNK app (RB/R1). Completing checklist ≠ filling every named pin if extras exist.

