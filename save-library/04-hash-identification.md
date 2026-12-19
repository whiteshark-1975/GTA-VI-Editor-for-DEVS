# 04 — Hash identification (“translation”)

Not language. **Which hex is which thing.**

## Three states

| State | Meaning | Example |
|-------|---------|---------|
| **Resolved** | hash → name (and usually internal string) | `0xdf411a45` → American Alligator |
| **Named pool, unknown member** | we know the *set* contains X, not which hash is X | Unique-85 contains ~5 **1010 murals** — which five? |
| **Unresolved** | hash in save / engine, no label at all | Discovery category `2cddda1c` size 287 |

## Pairing a known list to known names

When both lists exist and only the pairs are open: [34](34-hash-resolving-methods.md). Checkmark-only rows use the group then slot split. Rows that print a stat get a faked value, 40 or 50 a load; two printed stats are 40 + 40 in one load.

## How we resolve (same as 1010)

Methods that worked on Unique-85 / murals:

1. **Binary elimination** — forget half the pool, load game, see what disappeared → recurse (`notes/unidentified85-forget.md`)
2. **Pickup / before-after saves** — one action, diff the save
3. **Internal string / joaat** — if we crack `discoverable_name_*` or catalog name, hash is determined
4. **UI cross-check** — Collections / map pin / pause line vs flags in save
5. **editor / engine comments** — sometimes only partial (“playlist”, “scan family”)

When you help later: send either 
`hash → name` **or** 
`pool P contains thing T` / `after test, T is in half A not B`.

## Library files

| File | Role |
|------|------|
| `generated/ref-*.json` | Resolved lists (`hash`, `label`, `internal`, `grade`) |
| `generated/NEEDS-TRANSLATION.json` | Unresolved / weak labels (queue for you) |
| `notes/unidentified85-forget.md` | Worked example of pool ID |
| `notes/1010-murals-and-session.md` | Murals ≠ Unique-85 gallery |

## Animals note

The 255 Progress animals in `generated/ref-animals.json` match the editor and discovery writer by hash. Five additional named qualifiers are lookup-only in `nonMenu`. Check the page and internal name as two qualifiers share the Karkinos label.
