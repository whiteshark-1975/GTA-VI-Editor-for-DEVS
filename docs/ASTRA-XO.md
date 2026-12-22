# Astra XO implementation notes for Jazz

Start with **one race result**. A player changed the Waning Sands score to 3,935 in Progress and still saw 900 on the map. This was reported against Whiteshark. It makes a useful test case for Astra, not a confirmed Astra bug.

These are independent changes you can pick from. The examples come from [Whiteshark Preview 10.1](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/tree/a0059def62d2c941cd647e9569325ca9f9d591e6) and [Astra at 509dd8d](https://github.com/jazzbuzz/astraxo-gta6-save-editor/tree/509dd8d5adbb772e339477182f23266306c4da57). Check your current branch before changing anything. Keep Astra’s existing design, translations, backups and Prepare workflow. No Whiteshark installation or service is needed.

## 1. Edit one race result and see what the map will show

**Why first?** Astra already has a bulk gold operation. The missing piece in its challenge reader is the individual time or score. A player should be able to fix one result without touching the other twelve.

**Where to start in Astra**

- [Challenge reader](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/sgx/activities2.py#L741) returns the identity, label and medal. [Existing map logic](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/sgx/activities2.py#L567) documents why the medal and result are distinct. Keep medal repair working.
- [Completion page](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/ui/completion.js#L50) sends the entire challenge line for bulk completion. Give individual edits a separate selection so they cannot trigger a full gold write.
- Follow the [accepted input fields](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/completion.py#L83) through validation, the shared preparation path and [preview and apply](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/completion.py#L508). Check that a map-only repair survives even when the checklist percentage stays the same.

**What to take from Whiteshark**

1. Read the [verified challenge keys](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/race_results.py#L23), [unique map record lookup](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/race_results.py#L122) and [Progress result selection](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/category_views.py#L305). Join by challenge identity. Many unrelated scores can equal 900.
2. First display event, medal, Progress result and map result side by side. Keep times in integer milliseconds. An absent or ambiguous match should display “Map result unavailable”. Never fill in a missing result with zero on open.
3. For an explicit edit, [check the previous values and stage the matching map write](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/editor.py#L2513). If either expected value changed, ask the player to reload. Skip map writes when there is no unique target. Never create a map entry from a guessed position.
4. Offer “Use Progress value on map” when a unique existing map value differs. [Compare the saved results after applying](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/studio.py#L1460). Do not automatically reconcile differences on load.

**Done when** these cases pass after export and reopen on a copy.

| Fixture | Action | Expected |
|---|---|---|
| Waning Sands, qualifier 0x5d16f293 | Edit 900 to 3935 | Progress and matching map result both read 3935. Medal unchanged. |
| Timed trial 0xf1ce4060 | Edit 40000 to 38001 ms | Both values read 38001 without rounding. |
| Dirt Track 0x9caae678 | Open with 62643 in Progress and 150000 on map | No edit. Both original values survive. |
| Progress 3935, map 900 | Choose map repair only | Only the matched map result changes. A second repair does nothing. |
| Missing or duplicate map match | Edit Progress | Preview explains the limitation. No unrelated map row changes. |

These are save-level checks. Verify the two in-game screens separately before claiming console parity.

## 2. Let players tune one shooting range difficulty

**Player choice** — “Keep my easy and medium results. Let me change hard.”

Start with [Astra’s existing course reader](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/sgx/activities2.py#L783) and [course selections](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/ui/completion.js#L626). Keep the existing medal options. Group the three tiers under each course and show supported score or time fields alongside the medal. Preserve Astra's existing handling of experimental choices.

Use [the tier layout](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L9480), [result staging and counter identities](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/range_counters.py#L11), [course access](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/range_access.py) and [award logic](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/range_awards.py) as separate references. Explain linked changes in the preview. A medal alone does not establish that a character owns the reward weapon.

**Done when** a single tier change survives reload, the other tiers retain their values, and the preview shows any linked count or reward changes. Include an untouched course and a fully played course. Do not reuse race map keys for shooting ranges.

## 3. Add editable suggestions for players who want to skip the grind

[See the existing screen](../docs/activity-auto.png) · [Read the selection and suggestion logic](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L9219) · [Preview controls](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L9328)

Start with ranges after option 2. Offer one result, filtered courses or the whole activity. Display old value, suggested value and reason for each skip. Let players adjust the suggestion before Prepare. Preserve better results and pending manual edits.

One important detail in [the range comparison](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L9252) is that more time remaining can be better. A single “lower is better” rule breaks that course. Use recorded examples only where supported. Describe them as suggestions, never as guaranteed medal thresholds.

**Done when** a filtered run leaves hidden courses alone, a better score survives, the remaining-time case works, and a second identical operation proposes no further changes. Extend to race challenges, stunts and drones separately.

## 4. Explain missing cards without changing a save

Start with [Astra’s card and pocket handling](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/completion.py#L41). Add a read-only detail view first. Show found, held by Jason or Lucia, sold, and whether the save contains evidence for the specific location. A player can hold a card while its map pickup remains available.

Use [inventory](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/card_inventory.py), [physical pickup comparison](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/card_world.py#L19) and the [pairing table](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/save-library/generated/card-guid-pairings.tsv). Keep 64-bit IDs as hexadecimal text. The linked table is a versioned snapshot. An unknown match means unknown. Never infer a pickup from route order or a nearby safe.

**Done when** sold cards, duplicate copies, held cards without location evidence and unrelated safe records produce distinct results. Opening the detail view must change zero save bytes.

## Suggested first prompt for Claude

> Work in the Astra XO checkout. Read its AGENTS.md and the linked source for option 1. Trace one race challenge from the reader through Completion, preview, apply and reload. Check whether current code already covers any part. Implement only a read-only comparison of Progress and map results first, with tests for unique, missing and duplicate matches. Preserve the existing bulk gold flow. Report changed files and test results. Then add explicit single-result editing in a separate commit using the table above. Run the project checks in tools/run_checks.py. Do not use a personal save as a committed fixture.

For other ideas, see the [editor guide](../GUIDE.md). When adapting source, retain applicable license and attribution notices.
