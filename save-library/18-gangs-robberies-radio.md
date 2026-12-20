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
