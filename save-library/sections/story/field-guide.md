# Story Recap results

Use the [field table](story-recap-fields.tsv) for the routes in the shared sample. Look up a result in Stats (`0635cbd9`) by task owner, base and qualifier zero. Use the actual storage type and re-resolve the address on each load. Several owners can share a displayed mission title. Record numbers distinguish rows on the current page and are not persistent identifiers.

| Base | Storage | Interpretation |
|---|---|---|
| `bestcompletiontime` | int64 | Milliseconds. Distinguish a stored zero from an absent time. |
| `highestmedal` | u8 | Stored code. Neither the grade names nor the maximum earned grade are established. |
| `challengecompletedbits` | u8 | Eight flags in one byte. A toggle changes one mask and preserves the other seven bits. The objective text and flag order are unknown. |

## What the saves show

The shared sample, an early story save and a Chapter 4 checkpoint each have 143 owners with all three results. Only 100, 2 and 65 owners respectively also occur in the task completion records. The shared sample has 129 medal codes of 1 and 14 of 0. All challenge bytes in the three samples are zero. Neither a result row nor a nonzero medal code proves completion. Read the completion record independently.

The task title dictionary covers 134 of the 143 owners. Keep the nine unnamed results separate. In particular, do not infer a title by matching a zero time or another shared value. A controlled replay with a known objective and a changed grade is needed to interpret the flags and medal scale.

See [local record definitions](../../../app/category_views.py) for the owner checks and [editor validation](../../../app/editor.py) for stale-value handling. Never add a missing result solely because another owner with the same title has one.
