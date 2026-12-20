# Vehicle kit collection and driving history

## Kit collected

The [vehicle field list](vehicles-fields.tsv) records 303 Boolean `kitcollected` entries for the Total owner. Resolve each qualifier against its exact internal name. The 254 matching [Standout presets](../../generated/standout-pairings.tsv) have a checkbox on their own row. The remaining 27 of 281 Standouts have no matching flag in this sample. An absent flag is not an unchecked box.

The Standouts selector also offers **Other saved kits**. Its 28 additional presets and 21 modifications stay outside the Progress count. [Local descriptions](../../../app/vehicle_kit_records.py) come from verified internal names. They do not establish the in-game titles. In particular, the fishing Squalo preset is different from the Typhoon Squalo preset. Two CMM modifications have no confirmed model label.

In the reviewed late-game SARC0001, 190 vehicle preset flags and 19 modification flags were set while the vehicle `kitscollected` counter read 255. Read discovery, Driven, garage ownership, fitted modifications and the aggregate counters independently. The [weapon variant flags](../guns/ownership.md) share the same stat base but have their own qualifiers.

## Driving history

[Driving fields](driving-fields.tsv) lists 8,351 saved stats. Sixteen entries describe driving stunts across vehicles. Of these, 8,093 cover 322 vehicle specifications. Another 237 are u32 respray counts (`paynsprayed`). Filter Group by Resprays to look up the owner and model on those rows. They use model qualifiers distinct from the specification records and do not set paint colours. Use the [stat lookup guide](../stats/field-guide.md) to resolve one row. Filter Record by model and variant, then match the full Qualifier32. Standard and police versions can share a model name.

Each specification has 25 recurring fields. Another 43 rows record kitscollected where present. The editor checks a known _spec qualifier against its hash and requires an owneddriveduration row. Preserve absent optional fields.

| Group | Stored information |
|---|---|
| Driving | Jason and Lucia driving durations, total travel, owned and stolen durations in milliseconds, raw last-driven date |
| Performance | Distance, owned and stolen distances, fastest speed |
| Acquisition | Owned now, acquisition counter, purchased and stolen ownership stats, purchase, theft and sale counts |
| Spending and mods | Vehicle spending, modification spending, modification count and optional kit count |
| Damage and combat | Owned, stolen and ambient destruction counts, kills and drive-by kills |

Jason uses owner `0x25350e5c` and Lucia uses `0xb3634b85` for driveduration. The remaining fields use story000. The acquired counter label describes the editor's interpretation of `0x2395b4b5`. Its original name remains unconfirmed. Keep ownedpurchased as u8 and ownedstolen as u32. Only ownednow is a boolean in this group.

These are specification statistics. To establish a parked car, inspect the garage and vehicle instance. Changing history cannot establish a garage slot, discovery or installed parts.
