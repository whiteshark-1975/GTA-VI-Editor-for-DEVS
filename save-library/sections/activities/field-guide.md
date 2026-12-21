# Games, sports and drones

Use the [stat lookup guide](../stats/field-guide.md) for storage, units and evidence. Counts below describe the shared sample. Start with the file for the activity.

## Local write rules

These are source observations for the [modified engine](../../03-engine-modules.md). Check the selected operation before predicting linked changes.

| Operation | Local behavior |
|---|---|
| Editor game_stat and driving_stat | Re-resolve the control against the current save. Compare base, qualifier, owner, storage type and old value. The individual handler replaces the selected scalar and rebuilds and parses the save. Other pending controls can be applied in the same batch. |
| Editor arcade_access and drone_fee | Find one matching path in the expected section, require the previous boolean, update the unlock entry and reread it. Neither operation plays a game or flies a route. |
| Engine activities2.apply, level counter | For video games, Pool, mini golf and drones, add the nonnegative shortfall to the selected line counter and compute its percentage. This path can leave individual results incomplete. |
| Engine activities2.apply, level full | Run the selected line writer described below. Relevant unlock keys are also requested. Check the resulting list because a missing unlock layout can leave the line changed without its unlock. |

The shared activities2 finish path refreshes overall progress when invoked and handles eligible tracker changes. Explicit child stats or extras expand the write set. Keep their options in any reproduction notes. A reward becoming available in game needs separate evidence.

The two typed stat handlers accept actual booleans for flags and nonnegative whole numbers for integer fields, with storage bounds. Floats allow up to six decimal places. Percent accuracy accepts 0 through 100. Driving, challenge golf and grouped cabinet float fields require a nonnegative value within the single-precision range. These are editor input checks. Other game records can contain sentinel values.

## Arcade games

[Arcade fields](arcade-fields.tsv) lists 186 cabinet stats and five shared stats. Filter by Owner32 to isolate one game. All four have separate started and completed flags and int64 play time in milliseconds.

| Cabinet | Owner | Fields | What to look for |
|---|---|---:|---|
| Tenebrae Lux | 0x8186e29e | 84 | Exploration, 11 notebook pages, 20 shadow sightings, puzzle flags and credits |
| Street Trash III Dezombifier | 0xc8a2cac4 | 40 | Extractions, challenges, kills, weapon durations, card counts and favourite IDs |
| Time Jackers Rewind | 0x7143df04 | 28 | Slow motion, one-life run, weapons and seven zone flags |
| Bang for Your Buck | 0x898af4d3 | 34 | Three stages, accuracy, rifle and grade flags, kills and chains |
| All cabinets | 0xe92206e3 | 5 | Any started, any completed, two counters and total time |

The Games Played line counts starts (`0x40af8eca`). Finishes use `0x57e18f3a`. Both are u8 with zero qualifier. The sum of the four individual times provides a cross-check for the stored total. A mismatch alone cannot identify which record is wrong.

Street Trash's zero-qualifier bestscore is a boolean with unresolved meaning. Never substitute a numeric high score. Treat weapon and card label IDs as identifiers. The seven zone and 33 credit qualifiers have verified names. Four previously unnamed puzzle flags now have exact matches. Two remain unresolved. Credit numbers do not establish game order. Keep raw held durations and slow-motion times in stored units.

The full videogames writer sets missing started flags and sets Any started when adding starts. It increments the started counter by the number newly started. It leaves individual completed flags, the finish counter, scores, times and ScriptArcadeGames alone unless separate operations target them.

### Cabinet state and access

[Access flags](access-flags.tsv) gives each cabinet and drone fee key with its exact section. The named controls accept observed integer states 0 and 2. Check the section and reject unfamiliar states. An unlocked cabinet can still have no recorded play.

[Arcade script fields](arcade-script.tsv) starts under `$0x24d043f2/$0x8f773abc/$0x45a134ec` (ScriptSaveBlock, ScriptArcadeGames, ScriptState). An asterisk means one array element. Sizes reflect the sample. Preserve array wrappers and content tags. Catalog names include candidate names. Unnamed keys stay in hex.

The script holds puzzle position, heading, bitsets and randomisation, twin-stick player and weapon state, leaderboards, survivor cards and run state, plus hunter unlocks and scores for three levels. Resolve CabinetId within each list. The same array index across two lists has no proven meaning. No link from individual puzzle flags to script bits is assumed. These paths document the observed structure without claiming an editor write handler.

## Sports

[Sports fields](sports-fields.tsv) contains 857 stats. Filter by Group or Record.

| Activity | Fields | Breakdown |
|---|---:|---|
| Basketball | 216 | 100 hoops with Found and Scored, two counters for each of five counties and the global total, four shot records |
| Pool | 35 | Seven opponent flags and seven win counts, 17 table flags, four overall counters |
| Mini golf | 97 | Two courses with 48 fields each and one shared course counter |
| Golf challenges | 177 | Three courses with five course fields and 18 sets of three hole fields each |
| Gyms | 154 | 1 stored membership count, 9 visit flags, 57 personal bests, 18 equipment counts, 57 exercise times, 6 overall times and 6 workout counters |
| Sports gear | 168 | 24 performance stats for each of seven equipment types |

Basketball uses boolean per-hoop flags and u32 area counters under the same base names. Use the qualifier and type together. Count the flags for a comparison only when every required flag is available. The Pool opponent, win count and physical table are separate records. Table `0xc99909b7` still lacks a verified venue.

Mini golf stores completion, play time, wins, losses, rounds within par and holes in one. Each 9-hole and 18-hole format has rounds, best score and games with a partner. Each hole has best score and holes in one. The challenge courses add a raw best time per hole. Display hole 1 corresponds to locationshole0. The final hole uses locationshole17. The shared course counter is golfcoursescompleted under story000.

Gym visits are separate from membership documents. Muscle Sands is free. Check membership inventory and its counter before granting a document. Preserve tentative location matches.

Each of the 19 exercise qualifiers has separate Total, Jason and Lucia bests and durations. One qualifier (`08c198c4`) is unidentified. Punching bag has no equipment-use counter in this sample. Keep missing rows absent. Best and equipment values use u32. The `totaltime` rows store int64 milliseconds. Preserve the difference between `atgym` and `exercising`. Neither is derived from the exercise durations. The cached favourite remains separate.

The sample has `numworkouts` for Jason and Lucia, `numworkoutscompleted` for both characters and Total, and `uniqueworkouts` for Total only. The first two use u32 and the unique count uses u8. Changing a duration leaves personal bests, visits, memberships and training levels untouched.

### Linked sports writes

- **Pool.** The full writer adds one win per newly defeated opponent and marks existing table rows complete. Aggregate wins, starts and the opponent counter increase by the newly defeated count. Previously defeated opponents add no wins.
- **Mini golf.** Each newly completed mini course gains an 18-hole completion. The same delta increases global 18-hole starts, completions and the course counter. The full writer also marks existing challenge coursecompleted flags. It leaves per-hole scores and fullchallengecompleted outside that operation.
- **Basketball.** The editor warns about Scored with Found off. The two stored flags can differ. The separate [hoops engine](../../engine/hoops.py) updates county and global counters by newly marked hoops. It can write a newly scored hoop's empty collectible entry and adjust shot stats according to the shots option. The checklist reaches its target at 90 scored across 100 locations.

## Top Fun Drones

[Drone fields](drones-fields.tsv) lists 170 stats. Each of 14 venue owners has Found, a route counter and a venue best. Its three route qualifiers each have a result, attempts and a best time in milliseconds. Result 0 means no finish, 1 means flown and 3 means par beaten. Treat other codes as unknown. Compare results 1 and 3 with the saved route count. The two global counters track venues found and routes completed. The 14 payment entries are in the access table. The Moreau payment token belongs to moreausawmill.

The full drone writer marks venues found, combines each state with the completion mask 3, raises attempts to at least one, raises venue counts from the route records and recounts the global line. A route at 1 can therefore change to 3 without adding a newly flown route. It does not derive a best time from the flag.
