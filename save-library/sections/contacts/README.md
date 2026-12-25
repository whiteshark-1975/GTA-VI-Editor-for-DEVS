# Contacts and social events

## Recent chat and shared phone layout · 43 snapshots

The expanded phone-settings table covers 129 SIM rows in 43 byte-distinct files, including related checkpoints and modified saves. The earlier 25-file breakdown below remains historical. In 16 files both Jason and Lucia use mask 2573 (bits 0, 2, 3, 9 and 11). This is a layout preset, with no claim about the identity of individual apps.

SIM member 553929af stores a hex thread ID. Compare it to ScriptTextMessage d78473bf → 45a134ec → 9f05e695 → 9525e813 as a signed integer normalized to unsigned 32 bits. All 97 nonzero pointers resolved exactly once in the same file. The 32 zero pointers belonged to Nate. Only use threads observed for that owner and present once in the current array. Eight Jason and five Lucia targets were observed. Never add conversations or edit Nate through this selector.

The separate 2c453141 array stores message ID 9525e813 and status 943db143. Across 33,120 populated rows, 2,383 of 2,456 distinct IDs have English labels. The OpenSix tables match 2,095 of these, including 24 also indexed as scoped message names. A total of 220 IDs vary in status. Verify a single incoming message before opening, after opening and after a reply before naming any state.

## Active phone settings

Read ScriptCellphoneSim 96f1a1c3, member 45a134ec, array 30aa3b16 by SimId dba48883. Jason is 87435872, Lucia 1786051b and Nate 26a2b782. Keep Nate unchanged. The phone-settings table aggregates 75 SIM rows across 25 byte-distinct files including modified saves and related story checkpoints.

| Member | Jason | Lucia |
| --- | --- | --- |
| DynamicUnlockedApps 13964c2c | 0, 512, 3631, 7791, 8111 | 0, 3631, 7727, 7791 |
| RingtoneId dc742dba | 02 in 18, 10 in six, zero in one | 02 in 24, zero in one |
| ThemeId 056fb7e4 | 1 in 23, 25 in two | 1 in 23, 25 in two |

The two named active IDs are cellphone_ringtone_02 (1aac98d3) and cellphone_ringtone_10 (21752790). A zero ID has no established meaning. Preserve unknown values. In the 999% reference Jason owns ringtone item 02 while his active setting is 10. Lucia owns item 03 and uses 02. Avoid changing inventory when updating a SIM. Theme 25 and app mask 7791 appear outside the core 19 files. Their presence does not establish normal progression.

Between C01-011 and C01-012 (Lab Fees) Jason’s app mask changes from 0 to 512 and stays there through C01-014. To identify bit 9, compare the phone grid and app availability immediately before and after the triggering call and deposit separately. No app name is established. Bit 4 never appeared and only Jason had bits 7 and 8. Keep unobserved bits intact. Check a theme by switching it in Settings and saving without changing a case or wallpaper.

## Phone case inventory

The phone-items table separately covers nine owner and item combinations across 25 saves. All 209 rows are unequipped list 1 leaves, quantity one, under the specific owner's phone_mod_container (a211d786). Ringtone items use 02ce3956. Wallpaper and home backgrounds share 848f6ebb. Tints use d22a3d23. Tint 009 is present for both people. Lucia's home background occurs in nine files and the other eight entries in all 25. A missing item can be normal for that chapter.

The remaining eight ringtone items and three wallpapers only have a generic catalogue slot. Compare before and after purchasing one for each owner, then separately activate it. Do not copy the SIM ringtone ID into the inventory.

The expanded 25-file sample contains 55 rows. All 22 Lucia designs occur together in one file, including 21 additional designs absent from the initial 19. Jason has only his default in the sample. All rows use list 1 under phone_mod_container (a211d786), quantity one, flag false. This establishes the inventory layout only. The additional file may have been modified.

The phone-cases table links 44 items to slot 851847c4 using /0622eda3/c53812ff. All carry b5044a89. Tag 207ec4af and the female case names match Lucia’s default 075e9cd4. Tag ba83522e and the male names match Jason’s default 840502d0. Each set has one default, seven plain colours, five patterns, five branded designs and four camouflage designs. The numbers distinguish catalogue variants. Prices of 30 to 120 describe base offers only.

Across 19 distinct saves Jason’s default was present 19 times and Lucia’s four times. Each was an unequipped list 1 child of that character’s phone_mod_container with quantity one. Preserve the parent, tints, home backgrounds, ringtone and every existing case. No case ID occurred in the saved unlock lists on the early, Company Cars and reference saves. No evidence connects a new inventory row to the active design.

The 42 other designs use the same catalogue slot. The older engine lists Jason’s Patterned Phone Case 4 as edited. It is not a game-written example. Capture one purchase and then a separate change of active design on each phone. Compare inventory, phone settings and unlocks after each action and after reloading.

## Social feed read history

ScriptSocialMedia 557e6aef stores 2,176 slots under 480afae2. Each post has an ID (08a36043) and flags (56350faf). A registered ID alone does not establish delivery. Check Lucia’s delivery mask 2 before changing mask 1. For Jason use 131072 and 65536 respectively. A shared post occupies one slot. Combine changes before writing the integer, preserve all other bits and compare the entire table after export.

Exclude dedicated event announcements, mural clues, closing posts and other event evidence. The 999% reference contains 2,061 registered IDs, 231 delivered posts and 225 eligible posts. Six delivered posts are reserved. Chapter 1 starts with 14 eligible posts and has 16 after the rent checkpoints. In-game verification needs one delivered post opened on one phone and a comparison with the other character’s phone.

For 1,954 entries the script name reproduces the post ID and adding _caption reproduces a unique English caption ID. See post-captions in the dataset. This supplies 60 additional captions on top of 1,998 existing labels. The three remaining IDs lack confirmed captions and were never delivered in the 17 inspected saves.

## Phone directory and published news

The ten progress contacts track activities. The phone list uses section `96f1a1c3`, contact rows `3c6eac0e` and target SIMs `6c35465f`. An empty target list and an absent contact require different actions. Restore only where the recipient list is known. Add a missing contact with its observed SIMs and keep names, saved order and existing marks intact. Adding someone does not advance their missions or guarantee they will answer.

In the early comparison save 18 entries have phones and 44 have known add recipes. The reference save has 118 entries, 112 with phones, and five supported restorations. The sixth unplaced record hashes exactly to `sticky_bomb_detonation` (`d7bc1572`). It does not appear in the 14 Chapter 1 checkpoints. Leave this special entry alone. Raina targets Nate only. In Chapter 1, Yolanda appears on Lucia's phone in the first home repair comparison. Joey was already present before the recorded mod shop visit.

News uses section `94038a79`, list `fd98f03c` and flag `6fe7bcc4`. Resolve the article's label with its identifier extended by `_header`. Each of 294 reference IDs resolved to one distinct English string per ID, including all 21 early entries. There are 43 additions and four complete versions of shortened titles compared with the engine label dictionary. Change only the selected published rows. Preserve the separate featured record and never generate future articles. To check console display, open one unread article in game, save and compare the flag and featured record.

[All topics](../README.md) · [AI file list](index.json)

Progress contacts and phone contacts have different scopes.

## Guides and data

- [26-social-missed-events.md](../../26-social-missed-events.md)
- [contacts-fields.tsv](../../sections/contacts/contacts-fields.tsv)

## Catalogs

- [encounters-catalog.json](../../generated/encounters-catalog.json)
- [phonecontacts-catalog.json](../../generated/phonecontacts-catalog.json)
- [socialposts-catalog.json](../../generated/socialposts-catalog.json)
- [socialposts-engine.json](../../generated/socialposts-engine.json)

## Reference logic

- [progress-contacts.py.txt](../../sections/contacts/progress-contacts.py.txt)
- [phonecontacts.py](../../engine/phonecontacts.py)
- [socialposts.py](../../engine/socialposts.py)
- [encounters.py](../../engine/encounters.py)

## Constants

- [encounters__FAMILIES.json](../../generated/named/full/encounters__FAMILIES.json)
- [phonecontacts__CONTACTS.json](../../generated/named/full/phonecontacts__CONTACTS.json)
- [phonecontacts__PHONE.json](../../generated/named/full/phonecontacts__PHONE.json)
- [phonecontacts__SIMS.json](../../generated/named/full/phonecontacts__SIMS.json)
- [socialposts__CHAPTER_DONE_TAGS.json](../../generated/named/full/socialposts__CHAPTER_DONE_TAGS.json)
- [socialposts__CHAPTER_TAGS.json](../../generated/named/full/socialposts__CHAPTER_TAGS.json)
- [socialposts__EVENTS.json](../../generated/named/full/socialposts__EVENTS.json)
- [socialposts__MODES.json](../../generated/named/full/socialposts__MODES.json)
- [socialposts__NP_BOOLS.json](../../generated/named/full/socialposts__NP_BOOLS.json)
- [socialposts__NP_EMPTY.json](../../generated/named/full/socialposts__NP_EMPTY.json)
- [socialposts__NP_FLOW_DONE.json](../../generated/named/full/socialposts__NP_FLOW_DONE.json)

## Edit contact progress and fencing history

Use Jump to contact to reach one of ten illustrated cards. Compare Bret’s personal and overall target-deck counts or check Raul’s separate sales history. Auto-set can raise supported counters to a minimum. Review skipped records, pending edits and totals before applying.

The verified v1.0.2 copy exposes 70 values on ten progress cards and nine additional sales fields. The three original shared fields are total vehicles fenced, Raul’s vehicles and an unidentified item count. Raul’s six further rows cover fence missions and five proceeds counters. Stored history does not prove which items a buyer accepts. Bret’s two deck counters are distinct. Auto-set targets at least 15 for each and updates linked checklist credit without inventing individual missions.

## Check contact tasks and open shared hunting totals

Randy Kozlov’s export list and Tyrone Russo’s Kitty Litter task now show saved progress alongside their independent counters. On Bret Vogel’s card, choose **View hunting totals** to edit Species sold in Animals. **View Bret Vogel** takes you back to the same draft.

The task indicators are read-only. Export list (showroomexportlist, fc713ce7) and Kitty Litter (destroysyntheticslabs, 0ad0eaab) require a unique ambient state 3 and completion type 2 for Complete. State 2 with no completion shows In progress. Missing or conflicting evidence stays Unverified. These parent tasks cannot be inferred from vehicle sales or individual labs. Browser checks covered both tasks and ten decoded portraits on three saves, plus exact shared-field focus and draft restore on two saves.
