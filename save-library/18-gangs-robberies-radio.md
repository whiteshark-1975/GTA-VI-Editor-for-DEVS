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

## Robbery location flags and additional counters

Across eleven tabs, the ten location lists contain 171 rows including the fast-food story event. The category counters have their own denominators. Convenience Stores has 71 mapped names against 72 slots. Fast Food has 22 rows including the story event against 23 slots. Leave the unmatched identities open. There is no per-ATM list.

Use Hit, Fully hit, Register, Safe or Vault to filter saved flags. Count only verified location records in checked and unchecked totals. The No record filter includes absent flags and counters-only entries. A location marked Can add supports creation through its checkbox. Absent fast-food flags stay unavailable because synthetic records did not persist. Pending changes stay visible until Apply. Missing or ambiguous data in one section must not be used to infer values in the other.

The Total owner's unsigned fully-hit counter (0x85209c63) exists on 23 qualifiers. Ten are location category counters. The remaining 13 are the ATM counter, seven extra store categories (barber, bar, clothing, deli, electronics, gun and tattoo) and five combined categories (all robberies, bank jobs, payday loans, hold-ups and smash and grabs). Open Robbery details for ATMs or Other saved robbery categories on Convenience Stores. Use the group and qualifier to select the intended record. Changing a counter leaves individual location flags intact.

## Contact totals outside the ten cards

Three extra unsigned 32-bit controls bring the Contacts page to 68 editable fields. Vehicles fenced uses Total and Raul as independent owners. Raul is a saved owner, not an additional contact in Progress. The third value is the Total owner's fenced item count for qualifier 0x5aa3e93d. The imported label kentonchartercoins has no verified in-game item description. Do not equate it with Kenton treasure or shipwreck progress.

Search Raul to find the vehicle counters. Restore on a contact discards just that card's pending edits after confirmation. The other cards and shared totals retain their edits. See [field addresses](sections/contacts/contacts-fields.tsv).

## Gang totals and the Stilt House

Use the location shortcuts for saved loot counts and direct access to a hideout. The expandable All gangs section shows seven editable counters shared across the tabs. Edit the overall cleared count in Stats → Completion. A linked hideout edit and an explicit override of the same total cannot be applied together.

Kingfishers has three checklist locations. Stilt House is an extra STAT owner outside that checklist. It stores discovered and cleared flags, successful hits, key loot found and four item number / Taken pairs. A zero item number leaves Taken unavailable. Apply an item before marking it taken. To replace a taken item, clear Taken and apply first. Slot contents and in-game visibility still need confirmation. Compare can reopen the exact changed field. See [field addresses](sections/gangs/gangs-fields.tsv).

## Bank records and location selection

Independent Banks → Druthers State Bank, Fleeca Banks → VCIA and Lombanks → Ocean Beach South each have an extra STAT record with separate discovered and cleared flags, successful hits, key loot found and four item / Taken pairs. Both checked fixtures had zeroes in these records. The twelve Taken controls therefore appear as read-only in the sample inventory. Set and apply a nonzero item number to enable Taken. There is no verified mapping from these slots to particular loot. The records do not extend the location checklist or determine robbery ticks.

Select a flag and filter locations to check, uncheck or restore that column on visible rows with saved flags. The button count shows how many would change. Locations marked Can add remain individual edits. Confirm, review and use Apply changes. Category counters remain independent. [Robberies field addresses](sections/robberies/robberies-fields.tsv).
