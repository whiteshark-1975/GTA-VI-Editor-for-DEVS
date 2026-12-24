# Mission index and branch evidence

[Mission keys](mission-keys.tsv) · [Evidence by relationship](story-links.tsv)

## How to read the records

The Xbox 1.0.2.1 common archive contains 145 distinct UniqueMissionIndex values in data/missions.meta. They agree with all 145 MissionIndex names in the existing lookup. The range ends at 146 and skips 128. Keep that gap. The numeric index is distinct from the lowercase 32-bit JOAAT of MissionId. Description and TextureName are presentation keys. All 145 descriptions resolved in the English tables.

99 names directly match editor catalogue IDs. 137 hashes occur as a member or owner in the combined matrix. These tests overlap. The eight outside the matrix are robbergetawaydriverprep, CTI_MECH_STFC, AO_DEAL_T_SYNTH, CTI_SHOW_HATH, AO_SHOW_L_EXP, FT_BAN_DISTR, ANT_GIVE and BIL_FINALE_M. Preserve their original spelling.

## Different evidence answers different questions

- **Editor pairing** records the current 115 catalogue assignments.
- **Decoded group** records 39 memberships in 17 groups from stats_story000 (e9512ea7a3eb8362), root / 7953b1b8 / value / d05707e4. Group field 26516057 and member list 68eb1b31 must be read together.
- **Paired tables** records 29 observed alias and owner relationships from 2df2f9204443fc32, including eight beyond the editor list. Compare aligned 24-byte rows within the same table. Offsets vary by region. The sorted script lookup establishes membership only.
- **Completion** reports direct presence in the 106 distinct story completion IDs of the PS5 999% v1.0.3 save. All 106 occur in the matrix. Multiple rows can share an ID. The 143 rows across 104 groups are not a mission count.

## Decisions for the next playthrough

Tourist Trap has day and night starts under 8b35b6cc. Only day is recorded in the reference save. Compare both from a shared pre-start checkpoint. Behind on Payments groups initial, late without police, late with police and janitor. Manager confronted appears in the paired table and replay index but is absent from that decoded group. Test before and after the confrontation separately.

Both Donnie outcome IDs and both Just a Scratch IDs coexist in the edited reference save. A replay entry cannot decide who is alive or what is currently unlocked. Keep active commands, finished nodes, mission results, safehouses and reward state separate. Before adding any chapter control, capture both branches from the same parent and compare later consequences. The three paint tests all start after drywall. Only Peach continues to the roof.

Use the existing editor write rules. These observations add no new write targets.
