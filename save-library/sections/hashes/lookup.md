# Single-file lookup

Hash lookup ([part 1](../../generated/hashes-and-pairings-1.tsv) and [part 2](../../generated/hashes-and-pairings-2.tsv)). The public tables retain IDs and symbolic names. Full game text stays local. Use the [English decoder](english-row965.md) with your own resource for display strings. Read with a UTF-8 TSV parser, preserving ID as text. Match the complete ID and namespace. Decimal indexes are separate from Hash32 and Hash64.

| Status | Meaning |
|---|---|
| Documented | A topic table supplies a name. Read Evidence for the strength of the link. |
| Scoped | Use Details JSON and match the owner or hideout. Pairing is deliberately blank. |
| Open | A tracked question remains. See Review reference and Review notes. |
| Candidate / Source candidate | A proposed event link or source classification. Verify independently. |
| Candidate with naming conflict | Incoming name and Lists preserve the original import. Review notes give the alternate name, type and source. |
| Imported | Upstream name only. |
| Catalog only | Local aliases without an imported name or detailed pairing. |
| Unknown | No name in these sources. |

Incoming name, Catalog names and Unverified suggestions preserve separate source columns. Review notes retain alternate source names, types and source tags. At `0x3f1ad693`, both `kellyartpuzzle` and `murderislandtranq` reproduce the ID. Check the event context before choosing a name. Details JSON contains individual evidence records for multiple contexts, model versus discovery IDs, alternate weapon parents, race rewards and marker references. ParMs and MaxBestMs use milliseconds. The Open filter covers the active pairing queue.

## 23 December 2026 import

Skiller’s 23 December hashmap adds 1,331 IDs and covers 29 previously local-only IDs. The shared lookup now contains 609,157 IDs, including 548 recorded alternate names. The full library also gained 285 display names on previously imported entries. No editor writes changed. In Lists, a source written as `@digest` expands to `Hashmap.txt@digest`. The two parts preserve the symbolic columns. The standalone library keeps the display text.

## 23 December 2026 · second import

Skiller’s second 23 December snapshot (673cae63fb06) brings the lookup to 613,769 IDs. Its 610,613 entries add 4,612 new IDs, cover 20 formerly local-only IDs and fill 853 display names. All 548 alternate names are preserved. In Lists, a source written as `@digest` expands to `Hashmap.txt@digest`. The two parts preserve the symbolic columns. The standalone library keeps the display text.

## 23 December 2026 · third import

Skiller’s third 23 December snapshot (0b4304954f34) contains 618,841 IDs. It adds 8,228 IDs, bringing the shared lookup to 621,997. All 548 alternate names are preserved. In Lists, a source written as `@digest` expands to `Hashmap.txt@digest`. The two parts preserve the symbolic columns. The standalone library keeps the display text.

## 24 December 2026 import

Skiller's 24 December hashmap contains 619,014 IDs. It adds 168 new IDs, covers five existing wardrobe IDs and adds 49 task display names. Ten additional local catalogue references bring the combined lookup to 622,175 IDs. All 548 alternate names are preserved. In Lists, a source written as `@digest` expands to `Hashmap.txt@digest`. The two parts preserve the symbolic columns. The standalone library keeps the display text.
