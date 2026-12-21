# Story, missions and heists

[All topics](../README.md) · [AI file list](index.json)

Check prerequisites before writing progression or rewards.

[Mission and stage playbook](../../06-completion-dead-angles.md#mission-playbook-for-batches-of-up-to-15-manual-saves) · Plan a separate playthrough and verify chapter transitions.

## Guides and data

- [mission_totals.py](../../../app/mission_totals.py)
- [field-guide.md](../../sections/story/field-guide.md)
- [06-completion-dead-angles.md](../../06-completion-dead-angles.md)
- [story-recap-fields.tsv](../../sections/story/story-recap-fields.tsv)

## Catalogs

- [story-order.json](../../sections/story/story-order.json)
- [heistprep-catalog.json](../../generated/heistprep-catalog.json)
- [sidemissions-catalog.json](../../generated/sidemissions-catalog.json)
- [storyblock-catalog.json](../../generated/storyblock-catalog.json)
- [storyfixes-catalog.json](../../generated/storyfixes-catalog.json)
- [storyhair-catalog.json](../../generated/storyhair-catalog.json)
- [tasks-catalog.json](../../generated/tasks-catalog.json)

## Reference logic

- [heistprep.py](../../engine/heistprep.py)
- [sidemissions.py](../../engine/sidemissions.py)
- [sidemissionsdata.py](../../engine/sidemissionsdata.py)
- [storyblock.py](../../engine/storyblock.py)
- [storyfixes.py](../../engine/storyfixes.py)
- [storyhair.py](../../engine/storyhair.py)
- [tasks.py](../../engine/tasks.py)

## Constants

- [heistprep__CHARGES.json](../../generated/named/full/heistprep__CHARGES.json)
- [heistprep__TOWERS.json](../../generated/named/full/heistprep__TOWERS.json)
- [sidemissions__OFFERED_STATES.json](../../generated/named/full/sidemissions__OFFERED_STATES.json)
- [sidemissions__OPTIONAL_TYPES.json](../../generated/named/full/sidemissions__OPTIONAL_TYPES.json)
- [sidemissionsdata__REFUSED.json](../../generated/named/full/sidemissionsdata__REFUSED.json)
- [sidemissionsdata__TASKS.json](../../generated/named/full/sidemissionsdata__TASKS.json)
- [storyblock__CHARACTERS.json](../../generated/named/full/storyblock__CHARACTERS.json)
- [storyblock__GEARUP_GUNS.json](../../generated/named/full/storyblock__GEARUP_GUNS.json)
- [storyhair__BEARDS.json](../../generated/named/full/storyhair__BEARDS.json)
- [storyhair__BROWS.json](../../generated/named/full/storyhair__BROWS.json)
- [storyhair__COLOURS.json](../../generated/named/full/storyhair__COLOURS.json)
- [storyhair__JASON_STYLES.json](../../generated/named/full/storyhair__JASON_STYLES.json)
- [storyhair__LASHES.json](../../generated/named/full/storyhair__LASHES.json)
- [storyhair__NPC_STYLES.json](../../generated/named/full/storyhair__NPC_STYLES.json)
- [storyhair__REASONS.json](../../generated/named/full/storyhair__REASONS.json)
- [storyhair__STYLES.json](../../generated/named/full/storyhair__STYLES.json)
- [storyhair__WHO.json](../../generated/named/full/storyhair__WHO.json)
- [tasks__COUNTER.json](../../generated/named/full/tasks__COUNTER.json)
- [tasks__KNOWN_OPTIONAL.json](../../generated/named/full/tasks__KNOWN_OPTIONAL.json)
- [tasks__PCT.json](../../generated/named/full/tasks__PCT.json)
- [tasks__SEEN_IN.json](../../generated/named/full/tasks__SEEN_IN.json)
- [tasks__SIDE_MISSIONS.json](../../generated/named/full/tasks__SIDE_MISSIONS.json)
- [tasks__STORY_TITLES.json](../../generated/named/full/tasks__STORY_TITLES.json)
- [tasks__TYPES.json](../../generated/named/full/tasks__TYPES.json)

## Additional references

- [mission-layout-leads.tsv](mission-layout-leads.tsv)

## Review saved replay results by chapter

Expand a title to inspect its saved results. Choose a chapter, use the current filters or pick individual results. Review proposed best times, medal codes or challenge bits before applying. These edits affect replay results. They do not rewind the story, select alternate choices or change a safehouse.

Three fixtures each exposed 143 result records and 429 individual editable values. The released v1.0.2 save lists 442 mission and task rows across seven tabs. The 143 replay results contain 129 positive times and 14 zero times. Medal codes are numeric. Grades and the gameplay meaning of individual bits need controlled before and after comparisons.

## Inspect story state and re-offer eligible events

Open **Story Recap → Story state & events** to check the saved chapter tags, last title, story completion records and script activity. Expand an available event, read what it changes and stage it for Apply. The 1010 x Grotti Collab action marks Lucia’s existing post as read. It does not award the car or garage. No Paws Clause and Raul’s call are experimental and require explicit opt-in. Bad Driver shows status only.

A chapter tag, highest completed chapter tag and recorded mission result are distinct. Commands can represent conditions or timers. Their count cannot establish which mission will start next. No general chapter rewind is established. Use the [capture guide](capture-guide.md) and [15-row worksheet](mission-captures.tsv) to isolate transitions.

## Follow heist progress and compare mission results

Choose **Story Recap → Story state & events → Heist preparation** to see both heists, Hidden Charges tower progress and Monty’s intel. Use the chapter picker to jump to a title in the current filter. Compare opens the changed time, medal code or first changed challenge bit.

A replay time, medal code and challenge mask can exist without a completion entry. Slam Dunk in the Moses baseline and Lawyer Up in Company Cars now appear in their verified chapters 2 and 4. Unknown chapters stay Unassigned. Three fixtures exposed all 429 controls exactly once. Heist evidence comes from one ScriptHeist section. Recorded requirements do not prove that a particular mission can launch. No change to heist flags or story progression is made by viewing this panel.
