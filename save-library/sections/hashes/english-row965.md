# English text resource, row 965

## Cross-version check · 24 December 2026

The Xbox 1.0.2.1 pass decoded 2,347 English resources with 579,495 records and 579,458 distinct label hashes. All 37 conflicting hashes keep their source context. For 0691181643bace08, the older table contains 36,928 records and the newer one 36,888. There are 36,874 identical pairs, 13 changed texts, 41 older-only hashes and one newer-only hash. Use the source version when selecting a label. The full English corpus stays local.

The source file is `0x0691181643bace08-row-965.raw.bin` (3,866,640 bytes, SHA-256 `b8a1dc812e6067e6296fe2cb14aeee07505f17b08e497ce616412e387a49fc9e`). The reference hashmap lists the resource as a candidate named `global`. The identification as table 0898 remains unverified.

Run the [offline decoder](../../tools/decode_english_row965.py) with Python 3.10+ and explicit paths. Use a new output file.

```sh
python save-library/tools/decode_english_row965.py input.raw.bin labels.json
```

## What the IDs mean

The resource maps 36,928 unsigned 32-bit IDs to 36,917 nonempty UTF-8 strings and 11 empty entries. There are 30,574 distinct nonempty values. Preserve leading zeros, duplicate text, formatting tokens and empty values. Symbolic names and categories come from an external hashmap. Searching by English alone is ambiguous.

Against the reference hashmap (SHA-256 `f407c8a75b5b790f86ecd169edeabf2b6b9a7e423be859db1fb6ad4125553249`), 36,914 values match exactly. Two receipts use escaped tabs and one entry uses an escaped backslash. All nonempty strings agree after those conversions. The 11 additional IDs have empty text. None of the 107 IDs then listed in NEEDS-TRANSLATION.json intersect the resource. Before importing f407c8a75b5b, the library shared 4,301 IDs with this resource. The local merged table includes all 36,917 nonempty labels in DisplayName. A numeric overlap alone does not establish a save-field pairing.

| Text ID | Use |
|---|---|
| `ff495c1f` | Deaths by Combat menu label. Find the writable statistic separately. |
| `356f3f43` | Alexander Avain name. This alone cannot distinguish card colours or world pickups. |
| `dd720568` | The text says Custom Motorcycle. The vehicle-only test identified Devil's Rope Gauntlet at Hog Stars Garage. Preserve the observed pairing. |
| `60fa78cc`, `ffb00040` | Imperial and metric Super Jump hints. Both describe 50 drawbridge jumps. Count one challenge. |

The hashmap supplies 61 named cheat groups with title, locked hint and activation text. A text search also finds four additional unlock prompts including the two above. Text alone cannot prove that a reward flag was written.

## Binary structure

The `0DRP` signature is at 0x20. Virtual offsets use base 0x50000000 and a 16-byte prefix. The 4,096 buckets at 0x70 have stride 0x110, a 16-byte control area and sixteen 16-byte entries each. The low seven bits identify occupied lanes and 0x80 marks padding. Read the full ID from the first little-endian word. The zero-based ordinal is `(word3 << 8) | (word2 >> 24)` with words numbered from zero.

Index entries start at 0x310070 with stride 16. The last eight bytes pack a page number in the low 20 bits and a byte offset above it. Page bases for 4, 5 and 6 are 0x110070, 0x210070 and 0x3a0470. Read to the next NUL. The decoder checks pointer ranges, ordinals, unique IDs, string boundaries and padding. Other resource layouts require independent verification.
