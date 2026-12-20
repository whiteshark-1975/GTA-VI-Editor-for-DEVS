# 18 — Gangs, robberies, radio

## Gangs

[Open gangs](sections/gangs/records.md#gangs)

## Robberies

[Open robberies](sections/robberies/records.md#robberies)

## Gang stats

[Open gangs](sections/gangs/records.md#gang-stats)

## Gang operations

[Open gangs](sections/gangs/records.md#gang-operations)

## Radio

[Open radio](sections/radio/records.md#radio)

## Contacts · ten Progress cards

On SARC0001 the ten Progress contacts have 65 editable Stats fields (30 primary and 35 additional). Phone entries and delayed payments are separate. The photo cards show saved values beside the edits. Jump to contact opens a folded card. Kenton's shipwreck link goes directly to Kenton Treasures.

- Bret Vogel has four editable values. Target decks, species sold and animals sold use unsigned 32-bit counters. Hunting proceeds use signed 64-bit money. Most sold species is a saved identifier with a label when known.
- Brian Heder, Donnie Carter, Dunk Porter, Moses Watkins, Pete Wozniak, Randy Kozlov, Tyrone Russo and Yasmani Cabrera have seven records each. Each owner has numcompleted/fencemissions (int32), fenced/vehicle (u32), and lifetimemoneyearned for solddrugs, soldjewelry, soldcash, soldvehicles and soldfence (int64). Extra saved history can be zero. A recorded category alone does not establish that the contact accepts that item. Category proceeds and total proceeds are distinct stored values.
- Kenton Rees has two unsigned sale counts and three separate soldkentontreasures amounts for story000, charjason and charlucia. The seven shipwreck results determine the displayed wreck count.
- Randy's export list completion and Tyrone's Kitty Litter shutdown remain unverified. Their counts cannot prove those flags.

Bind to a unique owner, base, qualifier and storage type. Keep int64 amounts as decimal strings through the browser. The global Apply stages changes across cards without changing inventory.

## Partner totals and individual hideout maps

Each gang page shares a single With partner panel. The eight signed int32 Stats use owner withpartner, qualifier allgangs and the same eight bases as the gang totals. These are eight shared values across nine tabs. For example, the reference save has 50 successful partner hits and 61 overall. A partner edit changes just the selected record. Editing a specific gang still adjusts its linked totals. The partner successful hits stat also appears in Cheats, so duplicate writes must be resolved before Apply.

For a normal loot or Cleared edit, each expected slot requires a unique typed item and Taken pair. A verified zero key means an empty slot. Missing, duplicate or wrong-type fields cannot establish a pickup count. The review summary leaves ambiguous totals unknown.

Each site has a focused map using its own gang-operation pin. Where a photo is missing the MAP thumbnail uses the atlas tiles centered on the same coordinates. The map shows saved loot and allows the site to be added to a route. The Illegal Goods Store has a separate optional record. When present it has its own pin and loot panel and stays outside the 39 required sites.
