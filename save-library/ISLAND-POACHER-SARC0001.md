# Island Poacher FF-50 investigation, 2026-12-17

Session 20261216-223501, SARC0001, source SHA-256
`2FD917AFB9E3DF4BBE5FB72CE4187FC10A7D3CD0ED10AF7D237AF7D480E82EB2`.

The player reported that Jason could not equip Island Poacher. Both inventories
contain FF-50 f6f083a9 and the active default kit 8b6e8985. Only Lucia has
811509a3 in slot 3339b2cd, inactive. Both inventories pass invrepair checks.
Check the variant under each character separately when reporting ownership.

On a copy, guns.apply with {"variants":{"jason":["f6f083a9"]}} adds one
inactive 811509a3 row to Jason's existing FF-50. Repeating adds nothing.
This tests the missing-entry case only. In-game equip after repair is pending.
Absence alone does not establish that the player earned the variant.

## Session comparison and hotfix 1.1

55 decrypted session files yielded 48 distinct saves by SHA-256. Island Poacher
was held by Lucia alone in 26, both characters in 3 and neither in 19. These
are snapshots of play, not independent players. All 26 had shared unlock state
15. The standalone EXE matched the engine inventory-only extension byte for
byte on copies of all 26. The optional repair requires the shared unlock,
Lucia's variant and Jason's owned FF-50 with its active default kit. It leaves
the current selection and all other unlock states alone.

Compared 130 catalog variants across 51 base entries where both characters
owned the base. The only other difference in the original 223501 save was
Pocketblast DSG (21c5830f, base 3b209582), Lucia only, shared state 15.
Check Jason's in-game availability separately. This Griffin store reward may
have been purchased for one character. Nightmare KZ-59 (619a96e0) also
appeared on Lucia alone in 13 historical saves, but not as a discrepancy
in 223501. Neither was changed by version 1.1.

## Combined hotfix 1.2

The same EXE now offers optional Jason inventory repairs for Island Poacher,
Pocketblast DSG and Nightmare KZ-59. Each requires a shared unlock with the
low four bits set, Lucia's matching entry and Jason's owned base with the
variant absent. It keeps the currently active kit. A legitimate difference
in purchases can look identical. Select only symptoms confirmed in-game.

On the 26 copies above, 12 qualified for all three entries, 13 for Island
Poacher and Pocketblast, and one for Island Poacher alone. All combined
outputs matched engine RowBatch and rebuild byte for byte. The root
SARC0001 already had Nightmare and the Island repair. Its separate test
copy adds only Pocketblast. In-game verification is pending.
