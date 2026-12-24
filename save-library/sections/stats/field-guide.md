# Finding a saved field

## Progression counters

The 42 simple catalogue conditions with an explicit stat reference share 32 gameplay counters. The separate drawbridge requirement adds one more. The editor groups the 43 requirements by base, qualifier and scope. Check the stored integer type and reject repeated identities. Keep 64-bit values as decimal strings.

Each row represents one saved counter. Ten counters each serve two requirements. For example, evading three-star wanted levels has targets of 25 and 50. Show both goals but offer the higher value only once. Keep higher saved values. A saved counter can differ from a challenge tracker and from its reward flag. Use the existing specialised edit paths for range medals, challenge totals and partner records so a second page cannot bypass their consistency checks.

## All Stats

Choose **Edit in place** for direct controls or **Compact view** for readable durations and totals. Select a summary card to jump to its exact value. Use the group shortcuts to jump within the page. A dash means the save has no corresponding value for that owner. Shared values are under All. Apply changes commits the draft to the working copy.

The sample has 159 rows with 302 controls in the main table. Separate panels add two display dimensions, five named records and six unresolved values. The 68 additional rows expose 91 saved values across eleven groups. Availability depends on the loaded save.

| Group | Records | Examples |
| --- | ---: | --- |
| Session | 8 | Times cheated, manual saves, autosaves, reloads, camera times and recorded in-game seconds |
| Recovery | 4 | Stash bag cash and items recovered, lost or impounded |
| Other activity | 10 | Partner time, temperament events, landings, near misses and special ability use |
| Pickups | 7 | Pickup counters by type, including armour and health |
| Looting | 7 | People, objects, cash, wallets, trunks and undetected looting |
| Partner activity | 3 | Free-roam time, total time and meditations with your partner |
| Mission history | 4 | Tasks by character, deaths during missions, secrets and puzzles |
| Property and clothing | 2 | Properties owned and outfits stolen |
| Heat and recognition | 6 | Heat cleared and recognition lost by cause |
| Combat history | 9 | CCTV cameras, broken windows, dismemberments, throws, misses and suicides |
| Stunt history | 8 | Parachute deployments by colour, drawbridge jumps, spins and flips |

**Pending in this view** lists drafts for the visible owners and filter. Select a name to open the corresponding field or Restore to discard only that draft. Apply changes still includes pending edits outside this view.

The partner rows use the Total column for shared display. Their saved owners remain `withpartnerfreeroam` and `withpartner`. Properties owned is a history counter. Use Garage for individual vehicles and storage.

The new controls edit historical counters. Changing Manual saves leaves the actual save slots alone. Editing a pickup count leaves the player's inventory alone. Millisecond fields use HH:MM:SS.mmm. The seconds counter stores whole seconds separately. Money uses whole dollars. Preserve 64-bit integers as decimal strings. The writer checks the base, qualifier, owner, storage type and previous value. It skips duplicate identities and refuses stale edits.

See [All Stats fields](all-stats-fields.tsv) for records primarily indexed here. Fields shared with specialized views can also appear under their primary topic. The sample and editor round trips provide structural evidence. In-game consequences remain unverified.

## Travel

`timesentered` counts starts of an activity or entries into a vehicle category. These are nonnegative signed 32-bit counts, independent of metres or time.

[Travel fields](travel-fields.tsv) groups movement, transport and activities by owner. `dist`, `distdriving` and `distpass` store metres as floats. `time` stores integer milliseconds. Driver and passenger distances have separate records. The Total for `dist / travelled` includes vehicles while Jason and Lucia use on-foot distance. Do not calculate Total by adding their values. Per-model records stay in Vehicles → Driving history. Unidentified distance qualifiers `669041fe` and `dde6d19d` still need evidence for their scope.

## Combat

[Combat fields](combat-fields.tsv) covers overall results, targets, methods, weapon classes, ammunition and deaths. The owner and qualifier distinguish an overall figure from the same metric for a character, target or ammunition type. These records overlap in meaning and cannot be summed as a partition. Use unsigned 32-bit storage for the overall and body-part Hits controls and check the listed storage for each other counter. A rubber ammunition shot count does not set the equipped ammunition. Gang operation `successfulhits` belongs with hideouts or robberies. Individual weapon and species records remain in their own sections.

## Wanted history

The combined `diedorbustedwantedlevel` count (0xecd8759c) appears for Total, Jason and Lucia at Any level and each of six star levels. These 21 nonnegative signed 32-bit fields do not distinguish deaths from arrests. They do not determine the current star level.

[Wanted fields](wanted-fields.tsv) covers the any-level qualifier and levels 1 through 6. The any-level reached and evaded counters represent stars gained and stars lost. The level-one reached counter records times wanted. `timeinwantedlevel` and `longesttimeinwantedlevel` are separate integer millisecond fields. Never derive one from the other. Editing these records does not set the active wanted level.

## Inventory

Start with [the field index](field-index.tsv). Each path is relative to the library root. Filter a topic table by Record and Field. Every stats row in the distributed SARC0001 has one entry across the tables. The index covers the Stats section only. Inventory documents, unlock lists, script state and other sections have their own structures.

## Addressing a stat

1. Read section `0x0635cbd9` under CodeSaveBlock `0x7a47cb05`. Use the three 32-bit identifiers as text. The labels are lookup aids. The owner displayed as Total is story000 (`0x5b5eeffe`). A zero qualifier is a real key.
2. Resolve the base, qualifier and owner indexes through their respective tables in this save. Check the entire tuple across storage groups. Reject absent, duplicated or differently typed records. A row number from another save is unsafe.
3. Check Storage and the current value again before applying an edit on a copy. Preserve integer precision, especially for int64. Display unit describes the control. For example, run_seconds displays milliseconds as seconds and run_mph displays metres per second as mph. Blank units carry no conversion claim.
4. Use the domain operation where one exists. Rebuild and reparse, check intended linked counters and compare unrelated fields. A named stat alone cannot establish inventory ownership, reward eligibility or a tested unlock.

For example, to read the shared count of games started after checking uniqueness, use the bundled engine with the library as the working directory.

```python
import sys
from pathlib import Path
sys.path.insert(0, "engine")
import featurelib as fl
save = fl.Save(Path("sample-save/SARC0001").read_bytes())
stats = fl.Stats(save.text(fl.STATS))
key = (0x40af8eca, 0, 0xe92206e3)
matches = [(g, i) for g in stats.groups.values() for i in range(len(g["value"]))
           if tuple(stats.tables[k][g[k][i]] for k in ("base", "qual", "owner")) == key]
if len(matches) != 1 or matches[0][0]["type"] != "u8":
    raise ValueError("Check the cabinet counter layout")
print(stats.row(*key)["value"])
```

## Shops and venues

[Shop fields](shops-venues-fields.tsv) use the location qualifier with owner `story000` and an unsigned 32-bit counter. The sample contains 353 locations with both Visits and Robberies, 263 with Visits alone and 18 with Robberies alone. A missing counter has no editable slot. It does not imply zero.

Use the qualifier to distinguish branches sharing a name. The editor groups them by the prefix in [shop categories](shop_categories.json). The library build checks each prefix against an incoming location name that reproduces the complete qualifier hash. Branch numbers distinguish records and do not establish street addresses. Rusty Willis Jr. Hunting Supplies uses the label in the engine's meanings table.

Branches with existing Robberies controls stay on their original pages. See [robbery fields](../robberies/robberies-fields.tsv) for their 35 Visits and related counters. A visit alone provides no evidence of a robbery, map discovery or money spent.

## Reading evidence

Control means the editor returned an addressable field on a named page. This is a structural match. It does not certify browser visibility, a successful write or in-game behavior. Read only identifies display fields. [Unmatched rows](unmatched-fields.tsv) have no direct named match in the scan. A compound operation or the general stats view may still handle them.

Multiple routes or labels separated by a vertical bar share the same underlying row. Five activity counters also appear in completion. A stunt result can drive two checkboxes. Keep those links intact. A blank catalog label leaves the ID available for investigation. Labels such as Unidentified are stable references only.

The project build runs `tools/editor_fields.py` against a temporary copy of the approved share sample, then checks both files against the original digest. It scans named pages, their menus and totals. The field dictionaries omit player values, local paths and transient row offsets. Other saves can have different sets of fields.

## Lifetime crimes

Stats → Wanted history → Lifetime crimes uses `crimecountlifetime` (`0x87217f52`). The approved sample has 51 qualifiers with three owners each, giving 153 controls. The [field inventory](wanted-fields.tsv) includes each owner's hash, qualifier, label and storage type. See [the editor reader](../../../app/wanted_history.py) for the accepted identities.

Each owner has a separate nonnegative signed 32-bit count. Select the owner explicitly. Total is stored independently and the `totalreported` qualifier is a distinct record. Neither can be reconstructed by summing the visible counts. For example, Lucia’s ATM robbery count has the `atmrobbery` qualifier and Lucia owner. A one-field edit leaves Jason and Total unchanged. The reader omits ambiguous and invalid records. These values describe history and do not set active stars or trigger a robbery.

## Studied counters

Use the qualifier with the Total owner and the `studied` base. A blank qualifier label in the field table can still have an internal name in the hash lookup ([part 1](../../generated/hashes-and-pairings-1.tsv) and [part 2](../../generated/hashes-and-pairings-2.tsv)). These counters describe groups. They are unsuitable for identifying individual animals.

- `0x4fa68fa3` covers the animal pages excluding Other. The normal discovery operation checks both counts against actual entries and updates the applicable totals together.
- `vehicles` and `weapons` are broad totals. Keep them separate from base vehicles and standard weapons. Vehicle page counters with names starting in `progressmenuvehicle` must be checked by qualifier. Page sums disagree with observed totals on some saves.
- `0x8b30431d` tracked Transport in earlier comparisons. The same series also matched a Standout counter. Keep its exact label open until independent evidence separates them. `0x0c2adc23` has no verified category. See the observations in [vehicles_compendium.py](../../engine/vehicles_compendium.py).

## Reading owner totals in Preview 10

For Consumption history, resolve the base, qualifier, owner and data type together. Item uses, buffs and overpowers can link a character edit to the total only when the three rows are unique, have owners 0, 2 and 1 in total, Jason and Lucia order, belong to the same group and already add up. An explicit total takes precedence. Health-state time uses exact signed 64-bit storage with an unknown unit. Keep it as a decimal string in the browser.

In Combat, preserve the distinction between deaths overall and deaths by cause. Do not divide a cause between characters based on the overall ratio. In Travel, taxi purchases and passenger uses are independent. The released 999% v1.0.2 sample has 0 purchases and 184 passenger uses. These are separate from totals in other samples.
