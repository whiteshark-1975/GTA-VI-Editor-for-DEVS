# Card locations through Run 22

A card can be held, marked found and still have no matching world pickup record. A sold card can still be marked found. Use the record at the exact site to investigate map persistence. An absent record cannot prove a pickup remains available.

The current world table, atlas and archived evidence through Run 22 agree. The table contains 436 distinct GUIDs for 435 distinct props. There are 312 distinct GUID-to-card associations, 124 observed GUIDs without a card association and 168 catalog cards without a measured GUID. Fifteen associations rely on route order. Of 489 atlas card pins, 177 lack a measured association. All eight Book 26 alternate sites still need independent evidence. The research retest table has 162 candidate rows, including 39 based on sibling editions or shared scenario types and ten marked unresolved. Candidate rows represent research leads.

## Cleanup routes

The local booklet generator loaded with the Run 22 results includes all 16 unresolved stops. Book 25's static file alone omits five. The results feed adds them to [Earlier save 01](https://borderlands.be/card-booklets/run-25.html?batch=earlier-1), bringing that group to 11. [Pickup retry 01](https://borderlands.be/card-booklets/run-25.html?batch=pickup-1) has five. The two groups are recalculated as results arrive. Book 26 tests eight alternate sites separately.

For the following five earlier-save cases, capture before and after each interaction where possible. If two actions cannot be separated, record that limitation.

| Card | Capture |
|---|---|
| Quinton Allen (Silver) | Room 115 event. Save before opening the safe, after opening, and after taking the card when saving is allowed. Confirm the card prop separately from the safe GUID. |
| Quinton Allen (Gold) | Start from an earlier save. Record exact container, stage and availability, then capture one card pickup without adjacent interactions. |
| Gerry Northgate (Standard) | Return on a save where Gerry is uncollected. Lance was a separate observed prop and collectible. |
| Anthony Herndon (Gold) | Start before opening the chest. Capture the card without taking the rifle. Validate chest, card and weapon evidence independently. |
| Leroy Rook (Bronze) | Capture keypad safe and card steps separately. Check whether the candidate props appear after opening or only after pickup. |

## Evidence for clearing a location

The user observed the gold Club Futbol Badge disappear after transferring the three linked Persistence arrays together between matched copies. Its world GUID is `0x6d4b40a7fdd6dfae` and collectible is `0x4850c2f2`. This is a separate observation from the four audited fixtures. Existing editor controls verify world records against the GUID, prop, location and valid indices. Existing tests cover missing and duplicate GUIDs and invalid indices, positions, props and expiration links. The editor has no verified writer that inserts one card's references into an arbitrary save.

## Matched captures and placement

A pickup can add a physical record even when the card is already held and marked found. In the Club Futbol Gold Badge test, Jason started with one copy. Picking it up naturally gave him a second copy. Replaying only the world change left him with one and preserved the collectible count. The resulting save matched the console-tested file byte for byte. The player confirmed the pickup disappeared. Map icon visibility and long-term respawn were not separately verified.

The measured Gold Badge insertion put the new GUID at index 185, its clear row at 158 and its expiration at 100. The previous 296 GUIDs resolved to identical data after 58 reference adjustments. All 81 unrelated sections stayed byte-identical. The expiration timestamp differed from the collectible time. Do not invent a timestamp or interpret zero duration as permanent.

[Thirteen additional offline replays](card-replay-cases.tsv) preserved 1,758 prior record instances across those comparisons. They required 885 reference changes in total. Each clear row was appended. The expiration position came from the matching capture. Gold Badge demonstrates that the GUID and expiration indices can differ. None of these observations establishes a placement rule for unrelated destinations.

The Dr. Placebo (Blue) comparison added a card but removed five other GUIDs. Treat this as a mixed capture. Repeating the pickup from an earlier save without other interactions may produce a cleaner comparison.

For a new test, save immediately before the pickup and again after it. For a container, try saving after opening it and before taking the card. Record whether the pickup prompt remains, whether the icon remains and whether either returns after reload and a time change. Keep collection ownership and world persistence observations separate.
