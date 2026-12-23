# Fixed card pickups · Runs 1–25 and Genesis

**468/480 resolved under the project rule (97.50%). 12 unresolved.** Use the [480-edition audit](fixed-card-audit.tsv) before planning visits. Count each collectible ID once across both players. One fixed location suffices. Do not send players to alternate sites to complete an edition.

| Evidence | Editions |
|---|---:|
| Recorded pickup associations including Chastity and Gerry Northgate | 344 |
| Named world records verified against archived saves | 112 |
| Single scenario point with two sibling editions | 10 |
| Gold suppression test using a proxy | 1 |
| Quinton Bronze count-only suppression | 1 |

The binary score records identification. It does not claim that every location has passed a console suppression test. Only use observed, compatible records for writes. Keep the [pickup evidence table](../../generated/card-guid-pairings.tsv) separate from the identification score.

## Recheck of both save sources

All 25 numbered runs were checked against raw saves. The 361 archived report entries include revisions, repeated cards and non-pickups. Of those entries, 344 carry a world GUID. Each matched its recorded prop and coordinates. Run 05 branches from the same 75-card baseline as Run 04. The contributor's Runs 05, 11 and 23 end at 89, 103 and 116 cards. Run 24 includes a personal revisit of Run 23. Retry 25 starts at 28 cards, reaches 32 and then 33 with Mario. Baselines follow each player's history. Results share one pool. Never assign a GUID by pickup order.

The initial pass read 405 distinct saves. A supplemental pass read 271 additional distinct archived files, including ZIP members and autosaves. One supplemental file could be read for world and found state only. The comparison covers all reported outcomes, including the two early duplicate slots. Missing historical paths do not count as additional saves.

All 113 additional world rows were already in the Run 17 snapshot. Each matches a pre-test raw record, its linked prop, position, team, internal player name or reviewed abbreviation, edition and found state. Each corresponding atlas label is within 20 metres. The Green and Dusty Pink John Morgan pins are close together, so use the edition on the prop. Vicki has two world points and counts once. Of the 112 editions, 78 also have a matching held item in the supplemental and main archive comparison. These structural matches are not new isolated pickup observations.

## Genesis evidence

Chastity, 15:28. Comparing the downloaded SARC0001 and SARC0003 shows Jason gained Chastity alone. All 16 injected records persisted and 0x5b7788d36c067352 was added at (-1168.28, -702.91), near card-americas-next-top-hooker-011. The proxy 0x0ceba9020bcce902 did not suppress this pickup. No alternate test is required.

The [sixteen-candidate sheet](genesis-16.tsv) records the specific injected hypotheses. A negative candidate result does not override a match at a different fixed site. See [the trilogy comparison](genesis-trilogy.md) for the controls.

## MonaLi$a Gold island test

On 23 December 2026 the player observed MonaLi$a Gold absent with the full pool, absent with 70 additions ($6,000), absent with the single added record ($3,000), and visible again with the original 101 world records ($1,000). The single addition used GUID 0xd2c8e7da35c2b2cb with the Bronze prop, Bronze coordinates and a borrowed expiration record. This supports suppression at the island site with that test record. The game did not write a Gold ClearData row during three repeated pickups. Native Gold prop, position, expiration and the effect of the GUID alone remain unverified.

## What still needs work

The audit has 467 GUID associations. Of the 13 editions without an assigned GUID, Quinton Bronze has confirmed count-only suppression. The remaining 12 need visibility evidence. See [staged pickups](final-14.md). Container and ammo records remain separate.

The scenario export has 13 definitions without an exported point. Missing points do not prove the game has no pickup state. Do not assign missing GUIDs from sequence alone.

## Evidence for clearing a location

The user observed the gold Club Futbol Badge disappear after transferring the three linked Persistence arrays together between matched copies. Its world GUID is `0x6d4b40a7fdd6dfae` and collectible is `0x4850c2f2`. This is a separate observation from the four audited fixtures. Existing editor controls verify world records against the GUID, prop, location and valid indices. Existing tests cover missing and duplicate GUIDs and invalid indices, positions, props and expiration links. The editor has no verified writer that inserts one card's references into an arbitrary save.

## Matched captures and placement

A pickup can add a physical record even when the card is already held and marked found. In the Club Futbol Gold Badge test, Jason started with one copy. Picking it up naturally gave him a second copy. Replaying only the world change left him with one and preserved the collectible count. The resulting save matched the console-tested file byte for byte. The player confirmed the pickup disappeared. Map icon visibility and long-term respawn were not separately verified.

The measured Gold Badge insertion put the new GUID at index 185, its clear row at 158 and its expiration at 100. The previous 296 GUIDs resolved to identical data after 58 reference adjustments. All 81 unrelated sections stayed byte-identical. The expiration timestamp differed from the collectible time. Do not invent a timestamp or interpret zero duration as permanent.

[Thirteen additional offline replays](card-replay-cases.tsv) preserved 1,758 prior record instances across those comparisons. They required 885 reference changes in total. Each clear row was appended. The expiration position came from the matching capture. Gold Badge demonstrates that the GUID and expiration indices can differ. None of these observations establishes a placement rule for unrelated destinations.

The Dr. Placebo (Blue) comparison added a card but removed five other GUIDs. Treat this as a mixed capture. Repeating the pickup from an earlier save without other interactions may produce a cleaner comparison.

For a new test, save immediately before the pickup and again after it. For a container, try saving after opening it and before taking the card. Record whether the pickup prompt remains, whether the icon remains and whether either returns after reload and a time change. Keep collection ownership and world persistence observations separate.

## Transfer one card pickup from matching captures

Open the save from immediately before you picked up a card. In **Collections → Collectible Cards**, expand **Transfer a matched world pickup**. Select the decrypted save made just after the pickup. Check the card name and number of preserved records, then choose **Stage world pickup** and **Apply changes**. Undo restores the previous working copy.

This copies one measured world pickup and its captured expiration when present. Your inventory, card flags and game clock stay as they were. A second pickup, unrelated persistence changes or an unknown card link will stop the transfer. If the saves differ too much, make a closer before-and-after pair.

The preview requires one new paired GUID with a matching prop and position. It verifies existing links, rejects duplicate and invalid indices, and replays the observed insertions while retaining the original game clock. Only GameClockHour, GameClockMinute and GameClockSecond may differ outside the three arrays in Persistence. Other save sections come from the working copy. A new review replaces the previous plan. Reopen the preview after changing the working revision.

A matched transfer is a world-only operation. Owning a card does not provide insertion positions for an arbitrary save. There is no bulk suppression of map icons. Fourteen comparisons matched the offline reference outputs. The Gold Badge output matched a previously tested console save. Other locations still require in-game checks.
