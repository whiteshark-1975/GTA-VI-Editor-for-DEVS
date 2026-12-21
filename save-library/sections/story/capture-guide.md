# First story capture batch

[Open the 15-row worksheet](mission-captures.tsv) in a spreadsheet. Keep the filled copy alongside your private saves. Use a separate playthrough and keep every original until its comparison is archived.

The first titles in the editor’s Chapter 1 reference are **Gone Fishing**, **Gear Up** and **Lab Fees**. Use the actual mission shown in-game. The reference order alone cannot establish prerequisites. Two entries even share the title **Just a Scratch**.

1. Begin at the first point where the game permits a manual save. Write the actual slot and timestamp for each capture. The first column is a sequence number, independent of the slot.
2. Keep the idle pair so background changes can be recognized. Mark each row **Saved**, **Blocked** or **Skipped**. A blocked interval can contain more than one stage. Record the last visible objective and the next available save.
3. For each saved row, point its parent to the last actual capture on that branch. If no pre-choice save exists, leave the alternative branch untested. Never overwrite the shared starting point.
4. If there is no choice, skip rows 06, 07 and 10–12. Set 08’s parent to the last successful capture. Use spare slots for a later mission only after writing its actions and parents into the sheet.
5. For a chapter transition, compare both sides for the default residence, parking, active character, spawn, calls and accessible missions. Check again after reload.

## Reading the results

Compare each child against its actual parent. Separate mission completion, replay results, active and finished script steps, world changes and rewards. Keep a distinct record of idle changes. A change seen on both branches may be shared progression. A difference seen only once needs a repeat or an independent matching pair before treating it as a decision flag.

Record a reload and the next playable objective before calling a transition successful. A changed title, counter or recap result cannot demonstrate that the mission chain advanced.

## Comparing captures

From the editor repository run `python app/story_capture.py --compare BEFORE AFTER` with two decrypted JSAV paths in play order. In the development workspace use `python demo/story_capture.py --compare BEFORE AFTER`. The output is JSON. It contains original digests, changed section IDs, added and removed story completions, changes to command values and IDs, finished nodes and content tags. Protect the output as personal playthrough information.

## Observations across three saves

| Saved title | Current tag | Highest completion tag | Distinct story IDs | Active commands | Finished nodes |
|---|---:|---:|---:|---:|---:|
| Gone Fishing | 1 | None | 3 | 327 | 9 |
| Company Cars | 4 | 3 | 71 | 947 | 1,735 |
| The End of the Road | 5 | 4 | 106 | 534 | 2,873 |

These are separate snapshots. No causality can be inferred from their differences. Company Cars offered only 1010. Its test re-offer changed only ScriptSocialMedia and reopened successfully. A genuine missed No Paws save and a stalled Raul call still need positive console tests. For Raul capture the Chapter 4 state after Heavy Lifting and before Making Gainz, then verify the call and follow-up marker after reloading as Lucia. For No Paws capture the original missed encounter, the post-edit reload, encounter activation and completion separately.

For a Chapter 3 transition, capture the final savable point of Chapter 2, an idle repeat, the first available Chapter 3 save and a reload before progressing. Record each visible objective, safehouse access, spawn and next mission. Preserve a matching pair for every alternate decision.
