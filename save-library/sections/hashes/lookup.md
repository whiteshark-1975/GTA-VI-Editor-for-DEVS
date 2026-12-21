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
