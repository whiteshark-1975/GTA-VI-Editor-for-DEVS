# Astra XO implementation notes for Jazz

[Raw Markdown for Claude](https://raw.githubusercontent.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/main/docs/ASTRA-XO.md) · [Astra contributor rules](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/AGENTS.md) · [Whiteshark guide](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/GUIDE.md)

**Jazz, choose a number.** Ask Claude for one change at a time. Skip anything your current branch already covers.

| Pick | Player request | First deliverable |
|---|---|---|
| 1 | Why is my race score different on the map? | Show both results |
| 2 | Change only my hard result | One course with three difficulty rows |
| 3 | Suggest results I can adjust | Preview filtered courses |
| 4 | Did I collect this card here? | Compare inventory with location evidence |
| 5–6 | Find an item or plan a trip | Single-item map, then a checklist |
| 7 | Which animals have I only seen? | Filter and selectively examine |
| 8–9 | Who owns this gun and which copy am I changing? | Compare owners, then fitted parts |
| 10 | Reuse a car style | Check compatibility |
| 11 | Drop one pending edit | Review and remove a single change |

## Before writing code

Start with **one race result**. A player changed the Waning Sands score to 3,935 in Progress and still saw 900 on the map. This was reported against Whiteshark. It makes a useful test case for Astra, not a confirmed Astra bug.

These are independent changes you can pick from. The examples come from [Whiteshark Preview 10.1](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/tree/a0059def62d2c941cd647e9569325ca9f9d591e6) and [Astra at 509dd8d](https://github.com/jazzbuzz/astraxo-gta6-save-editor/tree/509dd8d5adbb772e339477182f23266306c4da57). Check your current branch before changing anything. Keep Astra’s existing design, translations, backups and Prepare workflow. No Whiteshark installation or service is needed.

**Keep engine/sgx unchanged.** [Astra’s rules](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/AGENTS.md#L34) make every sgx link below a reading reference. Implement changes in Astra-owned modules. Keep backups and read-back verification, label new save writes Trial and supply all ten languages using [Completion translations](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/ui/completion-127.locales.js). Preserve credit notices and check license compatibility before copying code or data.

**Local reference for Claude.** Run from a parent directory for a fresh review. If Astra is already open, keep your current checkout and clone only the reference next to it.

```powershell
git clone https://github.com/jazzbuzz/astraxo-gta6-save-editor.git astra
git clone --filter=blob:none --no-checkout https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS.git whiteshark-ref
git -C whiteshark-ref sparse-checkout init --cone
git -C whiteshark-ref sparse-checkout set app save-library/generated docs
git -C whiteshark-ref checkout --detach a0059def62d2c941cd647e9569325ca9f9d591e6
git -C astra rev-parse HEAD
```

Keep a copy of this guide from the raw link above. The pinned source predates the guide. For each GitHub source link, the path after the commit is the relative path in that checkout. If Claude has no web access, give it this Markdown file and the two local directories.

## 1. Edit one race result and see what the map will show

**Why first?** Astra already has a bulk gold operation. The missing piece in its challenge reader is the individual time or score. A player should be able to fix one result without touching the other twelve.

**Where to start in Astra**

- [Challenge reader](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/sgx/activities2.py#L741) returns the identity, label and medal. [Existing map logic](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/sgx/activities2.py#L567) documents why the medal and result are distinct. Keep medal repair working.
- [Completion page](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/ui/completion.js#L50) sends the entire challenge line for bulk completion. Give individual edits a separate selection so they cannot trigger a full gold write.
- Follow the [accepted input fields](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/completion.py#L83) through validation, the shared preparation path and [preview and apply](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/completion.py#L508). Check that a map-only repair survives even when the checklist percentage stays the same.

**Trace both Astra paths.** Follow [the local Completion API](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/app.py#L4583), [readers](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/completion.py#L113), [validation](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/completion.py#L194), [shared execution](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/completion.py#L312) and [verification](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/completion.py#L485). Preview and apply must agree. Check [Exploration](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/contrib/explore_unlock.py#L190) too. Its [fill-times helper](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/contrib/activities_complete.py#L92) fills existing zero times. Do not trigger it to edit one score. Test that explicit nonzero times survive when both actions are selected.

**Worked example.** [Astra lists Waning Sands as 0x5d16f293](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/sgx/activities2.py#L561). [Whiteshark maps waningsandsmx to 0x0cd2f333](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/race_results.py#L33). These are different identifiers. Keep the original result, expected map result and requested value distinct. See [the difference indicator](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L10172) and [expectedMapBest in the outgoing change](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L10359). Adapt those fields to Astra’s own input format.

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

[See the existing screen](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/docs/activity-auto.png) · [Read the selection and suggestion logic](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L9219) · [Preview controls](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L9328)

Start with ranges after option 2. Compare [the per-course examples](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L9174) against Astra’s course identifiers. Offer one result, filtered courses or the whole activity. Display old value, suggested value and reason for each skip. Let players adjust the suggestion before Prepare. Preserve better results and pending manual edits.

One important detail in [the range comparison](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L9252) is that more time remaining can be better. A single “lower is better” rule breaks that course. Use recorded examples only where supported. Describe them as suggestions, never as guaranteed medal thresholds.

**Done when** a filtered run leaves hidden courses alone, a better score survives, the remaining-time case works, and a second identical operation proposes no further changes. Extend to race challenges, stunts and drones separately.

## 4. Explain missing cards without changing a save

Start with [Astra’s card and pocket handling](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/completion.py#L41). Add a read-only detail view first. Show found, held by Jason or Lucia, sold, and whether the save contains evidence for the specific location. A player can hold a card while its map pickup remains available.

Use [inventory](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/card_inventory.py), [physical pickup comparison](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/card_world.py#L19) and the [pairing table](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/save-library/generated/card-guid-pairings.tsv). Keep 64-bit IDs as hexadecimal text. The linked table is a versioned snapshot. An unknown match means unknown. Never infer a pickup from route order or a nearby safe.

**Done when** sold cards, duplicate copies, held cards without location evidence and unrelated safe records produce distinct results. Opening the detail view must change zero save bytes.

## More options to pick individually

### 5. Show one item on the map

Start with [the selected card](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L5131), [map behavior](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/GUIDE.md#tools-and-map) and [site selection](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/studio.js#L3801). Filter by card or vehicle identity. Keep alternative locations visible. Test that a different edition or nearby vehicle is excluded. Confirm rights to map and picture assets separately.

### 6. Turn selected locations into a checklist

Build on option 5. See [route state and storage](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/studio.js#L3569) and [route action](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/studio.js#L4156). Keep the list per save. Nearest first uses straight-line distance. Test two files with the same name and different content. Clearing a route must leave the save untouched.

### 7. Find animals seen but never examined

[Astra’s flag notes](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/sgx/compendium.py#L24) already describe the distinction. Compare [discovery](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/animal_discovery.py), [supported missing counters](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/animal_stat_creation.py#L94) and [bulk selection](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L7882). Filter to seen-only animals. Examining one again must not add another discovery. Display zero for supported absent counters without creating them until edited.

### 8. Compare weapon ownership

Start with [Astra’s weapon module](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/neon_weapons.py) and compare [Whiteshark’s screen](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/docs/weapon-grants.png), [discovery](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/weapon_discovery.py), [base weapon grants](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/base_weapon_grants.py) and [bulk planning](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L7693). Test a range award with no owned gun. Grant one character the missing variant and check that the other inventory stays intact.

### 9. Identify the exact gun being customized

Astra already handles kits, finishes and ammunition. Review [its weapon tests](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/test_neon_weapons.py) first. Compare [setup selection](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/gun_setups.py), [finish choices](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/gun_finish_catalog.py) and [user flow](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/GUIDE.md#gun-setup). Show owner and copy number before editing. Change one of two copies and verify the other keeps its fitted parts.

### 10. Reuse a car style safely

Astra already has [saved car looks](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/test_car_looks.py#L47). Compare [the same-model and option checks](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/studio.js#L1477) with [Whiteshark’s garage workflow](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/GUIDE.md#garage). Only take missing safeguards. An incompatible import should stage nothing. Check destination plate, registration and cargo after a compatible change.

### 11. Remove just one pending change

Compare [Astra’s pending selections](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/ui/completion.js#L84) with [the Whiteshark change list](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/app/static/app.js#L10342) and [review workflow](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/blob/a0059def62d2c941cd647e9569325ca9f9d591e6/GUIDE.md#workspace). Stage two independent edits, remove one and regenerate preview. The remaining edit and its linked effects must survive. Undoing a draft should never trigger upload.

## How to test in Astra

Follow [Astra setup](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/AGENTS.md#L14) from its repository root. For a fresh Windows environment with Python 3.13 and Node available, use PowerShell.

```powershell
py -3.13 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements-dev.txt
.venv/Scripts/python.exe tools/run_checks.py
```

- Write an offline test following [the project format](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/test_whats_new.py). Use synthetic records. For option 1, a proposed new file is engine/test_trial_results.py. Once it exists, run `.venv/Scripts/python.exe tools/run_checks.py --only test_trial_results`. Register it in [CI_TESTS](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/tools/run_checks.py#L29) once it passes without private data. Existing [Completion tests](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/engine/test_completion.py#L32) may depend on local saves. A skip does not demonstrate a pass.
- Update [mock data](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/ui/mock.js) and [the page self-test](https://github.com/jazzbuzz/astraxo-gta6-save-editor/blob/509dd8d5adbb772e339477182f23266306c4da57/ui/selftest.cjs) for new controls. Verify empty, existing and conflicting cases. Run the full command above after focused checks.
- For writes, export a copy, reopen it and compare target values and unrelated records. Report source checks, save round-trips and console observations separately. These notes are a source review. No Astra change or console test is claimed here.

## Copy this into Claude

> Read https://raw.githubusercontent.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/main/docs/ASTRA-XO.md and the current Astra AGENTS.md. Work on option 1 unless Jazz picks another number. Compare the current implementation with the linked examples first. If it already works, show evidence and stop. Otherwise implement only the smallest missing piece in Astra-owned code. For option 1, start with the read-only comparison and tests for unique, absent and duplicate map matches. Leave engine/sgx untouched. Keep bulk operations working. Add translations and offline tests, run tools/run_checks.py and report files changed, actual results and anything still unverified. Keep explicit writes in a separate follow-up after the reader is verified. Do not publish or upload saves.
