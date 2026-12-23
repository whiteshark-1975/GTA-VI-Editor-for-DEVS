# Card locations through Run 25

A card can be held, marked found and still have no matching world pickup record. A sold card can still be marked found. Use the record at the exact site to investigate map persistence. An absent record cannot prove a pickup remains available.

The current world table, atlas and archived evidence through Run 25 agree. The table contains 466 distinct GUIDs for 465 distinct props. There are 342 distinct GUID-to-card associations, 124 observed GUIDs without a card association and 138 catalog cards without a measured GUID. Fifteen Run 4 rows carry the historical batch_route_order label. All 15 have matching named props and editions 1.8–10.9 m from the associated pins. Do not use order to assign identities or request retests. These remain batch observations, not isolated pickups. Of 489 atlas card pins, 147 lack a measured association. All eight Book 26 alternate sites still need independent evidence. The research retest table has 162 candidate rows, including 39 based on sibling editions or shared scenario types and ten marked unresolved. Candidate rows represent research leads.

## Cleanup routes

The live cleanup guides regroup by straight-line proximity and include a free-text observation per pin in Copy summary. Keep each contributor’s baseline separate. At the Jacob Schneeman alternate pin, the Run 22 Moses save already records Georgia (Purple) about 7 m away. Do not assign that GUID to Jacob.

The Run 25 revisit leaves [15 earlier-save checks](https://borderlands.be/card-booklets/run-25.html?batch=earlier-1). Vanessa Gold, Laki Maivia Bronze and Gerry Northgate are already held in the post-retry save. Mario Rugama Deep Red was confirmed on a separate visit. Captain Krueks is resolved. Book 26 checks eight alternate sites separately.

For the following six earlier-save cases, capture before and after each interaction where possible. If two actions cannot be separated, record that limitation.

| Card | Capture |
|---|---|
| Quinton Allen (Silver) | Room 115 event. Save before opening the safe, after opening, and after taking the card when saving is allowed. Confirm the card prop separately from the safe GUID. |
| Quinton Allen (Gold) | Start from an earlier save. Record exact container, stage and availability, then capture one card pickup without adjacent interactions. |
| Gerry Northgate (Standard) | Return on a save where Gerry is uncollected. Lance was a separate observed prop and collectible. |
| Anthony Herndon (Gold) | Start before opening the chest. Capture the card without taking the rifle. Validate chest, card and weapon evidence independently. |
| Leroy Rook (Silver) | Revisit Apollo Aggregates before collection. Separate safe and card interactions. |
| Leroy Rook (Bronze) | Capture keypad safe and card steps separately. Check whether the candidate props appear after opening or only after pickup. |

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
