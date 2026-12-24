# Radio and news

## Radio flags

The 24 station names in radiostationmetadata match the saved hash convention. Read the 24-byte records starting at offset 64, block 12abb913. The 999% reference lists 128 saved track flags across 31 station IDs. Sixteen occur in the metadata list. Media Player and 14 hidden station names join separately by script hash. The station table in the dataset lists all 39 identifiers. A station can exist without a track row.

The saved radio section 1ed95b5e stores the independent Vault Radio station ID 914c61b6 in the station list. The station ID occurs at byte 472 in station metadata. Its presence does not establish a location pickup.

## Music mix locations

The older five-poster hypothesis cannot account for all saved locations. The collectibles_story000 definition contains seven consecutive records at 144-byte intervals. Each ID matches its full lowercase name and occurs exactly once in the unique collectible table of all three comparison saves.

| Name prefix | Suffixes | Keys in order | Payload offsets |
|---|---|---|---|
| musicmixlocationhaitian | 001 through 004 | 6b0a8203, 7d35264c, 6b7782d1, e04d6c7b | 8344, 8488, 8632, 8776 |
| musicmixlocationthevaultradio | 001 through 003 | 03b2ce68, 0e91e426, 9d1f8143 | 8920, 9064, 9208 |

All seven flags are 0 on the early and modded Chapter 4 saves, and 5 on the reference. Seven location records do not establish seven required pickups. To isolate the unlock threshold, save immediately before and after each location in one group. Compare the independent station row, mix locations and playlist objective after each pickup, then reload to test persistence.
