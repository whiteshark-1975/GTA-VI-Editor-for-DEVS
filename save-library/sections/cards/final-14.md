# Final 14 · staged pickups

## World pickup rule · 2026-12-23

Prefer the matched GUID and its linked ClearData record. Keep all 467 existing associations. Only consider `foundCounts` as a fallback for the remaining 13 editions when no pickup GUID is produced. Track visibility per location separately from GUID matches. Quinton Allen Bronze at the camper is the one confirmed fallback. The other 12 are unverified.

In the Genesis 480 test the player still saw MonaLi$a Gold with all 480 counts set to 1 and no added ClearData. The [Gold isolation test](genesis-trilogy.md) suppressed that same pickup with its linked world record and zero counts. A positive count alone cannot establish that a world pickup is gone.

## 01 · Quinton Allen (Bronze)

Session 20261223-160739. Compared all 82 sections. The two early slots match the Genesis and 16-record test copies. The three observations below are separate saves.

| Player time | File | Result |
|---|---|---|
| 16:05 | SARC0002 | Arrived. No cards and no ClearData records. |
| 16:06 | SARC0003 | Lockbox open, card still present. No cards or ClearData records. |
| 16:07 | SARC0004 | Jason holds one Bronze. First pickup recorded at 16:07:10 local. No ClearData records. |

Opening interval: ScriptContentPersistent / GlobalPersistentBoolData gained 0xb0ed4955 and 0xc1a6eac8, both true. Other loot and activity also changed. Neither ID appeared in the Run 05 endpoint in the same section. Do not assign either ID to this lockbox.

Pickup interval: the two flags stayed unchanged. ContentTags gained 0x10192056 (ambientfirstcollectiblecardfound). Persistence changed only the game clock in both intervals. No independent world GUID was observed. Do not repeat this pickup. A second card on the same playthrough can separate first-card effects from recurring behavior.

Cross-check with Run 05. Both pickup intervals added Inventory_2 item 0xc4f5a57b (collectible_card_panic_allen_bronze) and award 0x1f2c42e1 (award_collectible_card_panic_allen_bronze). Collectible 0x2a7ad729 moved from untouched to state 5, count 1 in the isolated test. The shared challenge refers to numcollected / collectiblecards / story000. The new objective 0xcaa30a1e is trysellcollectiblecard (Pawn a Collectible Card). Neither is a site identifier. Fixed location and pickup confirmed. No standalone suppression record identified. Check visibility after reloading the pickup save before drawing conclusions about respawn.

Archive cross-check · 676 distinct save snapshots. No linked ClearData row used Bronze prop 0x0b0c3515f77dde66. Within 50 m of the camper atlas pin (-2195.4, 7967), the only linked GUIDs were 0x4b6a9e76affcafec and 0x0edfa8f4224dfa58. Both use weapon resource w_pi_duke_01. In 63 snapshots Bronze state was 5 with neither weapon record. Do not treat either as the card GUID. The three scenario definitions at ordinals 117–119 lack exported points. No edition-specific world ID follows from those ordinals alone. Test the 16:07 reload before further edits.

## Pickup trace comparison across the final 14

The archive scan decoded 802 unique snapshots including backups and edited tests. One more memory.dat failed inventory parsing. Snapshot counts include related saves and cannot establish causation. See the [edition summary](pickup-scope.tsv) and [paired run evidence](pickup-runs.tsv). Each before and after tuple lists epoch seconds, state flags, found count and inventory quantity, in that order.

Across 26 recorded comparisons, 12 unresolved editions had 13 first-pickup transitions because Leroy Rook Silver occurred in two branches. All 13 changed from zero to flags 5, count 1, quantity 1 and a timestamp. The same flags and count appeared in 345 first-pickup transitions for matched editions. None of the 13 added any of the eight unassigned catalogue GUIDs. Gerry Northgate and Laki Maivia Bronze were already held with flags 5 and count 1 before their listed runs. Their original pickup was not isolated by those pairs.

For every edition at least one save holds the item with flags 5 without any of the eight records. This does not establish visibility in the world. The Quinton Bronze control, eight-record test and collectible-state test remain separate. No GUID assignments changed.

### Quinton Allen Bronze · arrival-based visibility tests

The player reported a locked box with the card present after opening at $4K (A), $5K (B) and $6K (A+B). At $3K the box was locked but the card was absent after opening. This variant set only collectible index 329 to flags 5, count 1 and timestamp 1798038430, plus the cash marker. No inventory card or ClearData record was added. The $1K arrival control reload is unreported.
At $13K the box was locked and the card was present after opening. Flags 5 alone with count and timestamp at zero did not hide the card.
At $14K the card was absent with flags 0, count 1 and timestamp 1798038430. Lock state was not reported. Follow-up arrival copies isolate count alone ($16K) and timestamp alone ($17K), both with zero flags and no card in inventory or ClearData.
At $16K the player reported Quinton Allen Bronze absent. Setting foundCounts[329] to 1 alone was sufficient in this arrival test, with stateFlags and timestampsSec both zero, no inventory card and no added ClearData. Lock state was unreported. At $17K the player reported the card present with timestamp 1798038430 alone, count 0 and flags 0. The timestamp alone did not suppress this pickup. This resolves suppression for Quinton Allen Bronze at the camper without identifying a world GUID. The other 12 editions remain untested for count-only suppression.


### Final 13 · stop 1 · Quinton Allen Silver

Session 20261223-193015, SARC0001. Jason held Bronze from 16:07:10 and acquired Silver at 19:29:49 local (flags 5, found count 1, turned in 0). The sole linked record 0xb0d2bcd0bbf403f4 at (-2807.823242, 4507.311523, 23.696697) uses 0x5b0a420bc93c830c, prop_am_rob_safe_reinforced_small_01a. Run 8 also gained this exact safe record. No independent card GUID observed. Keep the safe separate. Silver count-only suppression remains untested. Use this two-card save as the next comparison baseline if continuing.

### Final 13 · stop 2 · Lexi Campbell Gold

Session 20261223-194621, SARC0002. Relative to the clean SARC0000 in this session, only Lexi Campbell Gold changed among 480 editions. Jason acquired one copy at 19:45:30 local. Flags 0 to 5, found count 0 to 1, turned in 0. GuidData, ClearData and ExpirationData all empty. No standalone or container GUID. Count-only visibility untested. This is a separate pickup from the two-card SARC0001 branch.

### Final 13 · stop 3 · Quinton Allen Gold

Player label 20:05. Session 20261223-200249, SARC0003. Against SARC0000 only Quinton Allen Gold changed among 480 editions. Jason acquired one copy at 20:02:21 local. Flags 5, found count 1, turned in 0. The only linked record 0xd9e31ee83776825b at (-4084.390381, 2038.574219, 11.137758) uses 0x422ac5ed6cced611, prop_am_rob_safe_small_keypad_01a. Run 10 gained the identical keypad safe record. No separate card GUID observed. Count-only visibility remains untested.

### Final 13 · stop 4 · Leroy Rook Gold

Player label 20:16. Session 20261223-201710, SARC0004. Compared with clean SARC0000, only Leroy Rook Gold changed among 480 editions. Jason acquired one copy at 20:15:01 local. Flags 5, found count 1, turned in 0. GuidData, ClearData and ExpirationData all empty. No card or container GUID. Count-only suppression remains untested.

### Final 13 · historical evidence for stops 5–13

All nine had found count 1 and one inventory copy at their original run endpoint. Stops 5–11 gained both in their respective runs. Gerry Northgate and Laki Maivia Bronze already had count 1 and one copy in the Run 1 baseline, with the same timestamps as their later run endpoints.

A 40 m horizontal search around the booklet pins found new reinforced safe records for Vanessa and Dominic, keypad safe records for Maleek and Leroy Bronze, a rifle record for Anthony, and unrelated loot and another card near Robbie. No matching standalone card record was identified. A nearby object is not proof of card suppression. For stops 5–11 the remaining question is visibility after a count-only edit. For Gerry and Laki a clean first pickup is still valuable.

### Genesis session 20261223-210435 · sequential pickups

Each step added one Jason inventory copy, flags 5 and found count 1. Compared adjacent saves, starting with SARC0000.

| Slot | Pickup | New linked records |
|---|---|---|
| SARC0001 | 20:52:48 Robbie Stine Gold | None |
| SARC0002 | 20:59:12 Gerry Northgate Standard | 0x0f5f24903fb2347d, Northgate card prop 0xd24966aed5aae71a, ordinal 222 confirmed |
| SARC0003 | 21:03:57 Laki Maivia Bronze | Keypad safe 0x1a2cb16a931cd129 and sporting ammo box 0x6fbdd3bc88d35629 only |

Robbie and Laki need visibility testing for count-only suppression. No repeat ordinary pickups needed.
