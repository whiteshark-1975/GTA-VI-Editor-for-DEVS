# Preview 10.1 field reference

[Editor manual](GUIDE.md) · [Reader and downloads](README.md)

[Stats](#stats) · [Character](#character) · [Garage](#garage) · [Wardrobe](#wardrobe) · [Vehicles](#vehicles) · [Weapons](#weapons) · [Animals](#animals) · [Equipment](#equipment) · [Collections](#collections) · [Activities](#activities) · [Contacts](#contacts) · [Gangs](#gangs) · [Robberies](#robberies) · [Challenges](#challenges) · [Story recap](#story-recap) · [Cheats](#cheats)

These are the field labels returned for the [999% release](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save) by section. A label can describe a read-only observation, a counter or a control. Availability varies by record. Open a linked example to see actual values and check the manual for editing rules. Specialized controls such as the garage workshop, outfit builder and gun setup appear separately from the table columns.

Open **Combat** to inspect deaths by cause alongside the overall count. In **Travel**, a taxi ride and a taxi purchase have separate counters. In **Consumption history**, a character edit can update a matching total when both character values already add up to it. An explicit total takes precedence. [See the field guide](save-library/sections/stats/field-guide.md).

## Save health

A race reward suggestion requires all 13 known result rows, the group’s full gold count (6 for Coal Roll or 7 for Red Headlights), one reward section and a locked state of 13. Apply rechecks the reward against both original and staged results. An inventory repair targets one character and compares the proposed structural changes again before applying. An unlinked garage record is a review finding. Missing weapon ownership, ammunition and sold cards alone do not prove damage.

## Stats

**Favorites** — Choose a recorded favorite to update its ID and label together. Edit times and kills separately. Setting a favorite does not grant ownership.

Find 31 newly named fields in Stats and Driving History. Review lethal and nonlethal gradings in Combat, water timers in Travel, and golf and pool records in All Stats. Restore a single edited value without clearing the rest of the draft. [Field notes](save-library/sections/stats/README.md)

[Deaths by cause](docs/death-history.png) combines 14 rows and 36 editable values. The same saved counters appear in several views.

### All Stats · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/stats-01.md)

**Record fields** — Total, Lucia, Jason

### Completion · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/stats-02.md)

**Record fields** — Percentage, Actual in save, Linked counter, Counter, Cards, Found, Sold, Lucia, Jason

### Consumption · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/stats-03.md)

**Record fields** — Calories, Lucia, Jason, Shared, Last consumed · raw

### Shops & venues · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/stats-04.md)

**Record fields** — Visits, Robberies

### Money history · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/stats-05.md)

**Record fields** — Total, Jason, Lucia, Proceeds

### Travel · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/stats-06.md)

**Record fields** — Total, Jason, Lucia

### Combat · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/stats-07.md)

**Record fields** — Total, Jason, Lucia

### Wanted history · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/stats-08.md)

**Record fields** — Total, Jason, Lucia

## Character

Choose individual attributes in Auto Set skills for Lucia, Jason or both. Review the projected changes before applying. Higher values and pending edits are preserved. The names are inferred, and raising a value may have unwanted effects. [Field notes](save-library/sections/characters/README.md)

### Character · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/character-01.md)

**Readings and actions** — Love, Health, Armour, Health capacity, Stamina capacity, Melee stamina capacity, Focus capacity, Attribute 24 (effect unconfirmed), Strength, Cardio, Focus, Weight, Repair body, Criminal profile, Breaking points, Skill 1, Skill 2, Skill 3, Skill 4, Skill 5, Skill 6, Skill 7, Vest, individual stored armour (0–150), Cash on hand

## Garage

**Trunk** · Capacity, occupied spaces, saved slot and nested item quantities, empty space selection, compatible contents and leaf removal. [View the workshop](docs/trunk.png)

### Garage · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/garage.md)

**Controls offered across the fleet** — Unlock, Unlock and add, Glass, run-flat tires and body armor, Clean, Refuel, Paint finish, Splitter, Skirt splitter, Diffuser, Hood, Roof rack, Roof lights, Towing, Rims, Wheel size, Vinyl / livery, Plate design, Plate frame, Front bumper finish, Rear bumper finish, Hood finish, Mirror finish, Trim finish, Roof finish, Spoiler finish, Exhaust tip finish, Interior stitching, Brake calipers, Headlight tint, Tail light tint, Exhaust flames, Engine, Transmission, Boost, Hood catches, Roll cage, Tire lettering, Front lights, Installed window tint, Installed tyre preset, Resistant glass, Run-flat tyres, Body armour, Front bumper, Rear bumper, Spoiler, Exhaust, Canards, Roof scoop, Steering wheel, Owner, Paint 1 color, Paint 2 color, Paint 3 color, Plate, Install turbo, Install transmission, Install nitrous, Intakes, Aerial, Induction, Shifter, Replace vehicle, Remove vehicle, Tire set · same-model builds (experimental), Rebuild as full preset, Roof accessories, Truck bed, Truck bed liner, Remove tracker, Police specification (experimental), Bull bar, Add body armor and run-flat tires to Devil’s Rope, Aerial mount, Roof, Side skirts, Skid plate, Snorkel, Side steps, Roof spoiler, Grille, Move or swap, Assign unique record number, Mirrors, Plate position, Seats, Windshield, Front mudguard, Rear mudguard, Handguards, Forks, Tank cap, Sprocket, Repair, Handlebars

**Direct and developer fields** — component slots, record bytes, ordered components, vehicle inventory columns and attached items. Repeated positions are grouped here. Check the actual record for offsets and allowed values.

**Direct and developer fields** — component slots, record bytes, ordered components, vehicle inventory columns and attached items. Repeated positions are grouped here. Check the actual record for offsets and allowed values.

## Wardrobe

In Saved outfits, open the destination menu and choose Copy from another slot for the same character. Check the name and piece count before Apply changes. Discard copy cancels just that edit. On phones, outfit actions and worn layer choices now have their own rows. [Field notes](save-library/sections/clothing/README.md)

[Clothing ownership](save-library/sections/clothing/README.md) includes 2,489 Lucia and 2,339 Jason entries. Review individual styles or bulk additions separately from equipped pieces.

### Lucia wardrobe · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/wardrobe.md)

**Views** — Wearing now, Body, Saved outfits, Outfit library, XENO catalogue, NPC pieces, All.

**Clothing categories** — Hats, Masks & wraps, Tops, Bottoms, Shoes, Jewellery, Watches, Underwear, Helmets, Eyewear, Headphones, Piercings, Gloves, Socks

### Jason wardrobe · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/wardrobe.md)

**Views** — Wearing now, Body, Saved outfits, Outfit library, XENO catalogue, NPC pieces, All.

**Clothing categories** — Hats, Masks & wraps, Tops, Bottoms, Shoes, Watches, Jewellery, Underwear, Helmets, Eyewear, Headphones, Piercings, Other, Gloves, Socks

## Vehicles

If Sedans shows 29 but a verified entry is missing, choose Discover or Driven on that row to restore it. The preview identifies repairs that leave totals unchanged. [Field notes](save-library/sections/vehicles/README.md)

[Bulk progress preview](docs/vehicle-progress.png) · Discovery, Driven, kit collection and vinyl unlocks each have a separate action. [Coverage and counter rules](save-library/sections/vehicles/README.md)

### Cars · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/vehicles-01.md)

**Record fields** — Discovered, Driven

**Classes** — Coupes, Muscle, Off-road, Pickups, Sedans, Sports, Supercars, SUVs, Vans

### Bikes · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/vehicles-02.md)

**Record fields** — Discovered, Driven

### Watercraft · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/vehicles-03.md)

**Record fields** — Discovered, Driven

### Aircraft · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/vehicles-04.md)

**Record fields** — Discovered, Driven

### Service · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/vehicles-05.md)

**Record fields** — Discovered, Driven

**Classes** — Trucks, Utility, Emergency, Military, Industrial, Transport

### Standouts · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/vehicles-06.md)

**Record fields** — Discovered, Driven, Kit collected

**Classes** — Ultra Luxe, Street Racer, Stock Car, Race Bikes, Demolition Derby, Mudder, Donks, Lowriders, Hot Rods, Ripped & Shredded, Retro, All Terrain, Driveshaft Famous, Chopper, Topper, Blinged Up, Girlypop, Patriot, Swamp Style, Leonida Man, Fine Art, Law & Order, Clout Chaser, Pedal Power, Throwback

### Vinyls · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/vehicles-07.md)

**Record fields** — Actual in save, Unlock flag

### Driving history · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/vehicles-08.md)

**Record fields** — Jason · Driving time, Lucia · Driving time, Travel time, Owned · Driving time, Stolen · Driving time, Last driven · raw date, Distance, Owned distance, Stolen distance, Fastest speed, Owned now, Acquired counter, Owned · Purchased, Owned · Stolen, Times purchased, Times stolen, Times sold, Vehicle spending, Modification spending, Modifications, Owned vehicles destroyed, Stolen vehicles destroyed, Ambient vehicles destroyed, Kills, Drive-by kills, Kits collected

## Weapons

Give the Arras Flasher or Machete to Jason, Lucia or both. In Bulk weapon progress, expand a skip reason to see the affected weapons and characters. Discovery stays separate. The Pipe Wrench and Candy Suxxx Bat use labelled illustrations alongside 209 verified images. [Field notes](save-library/sections/guns/README.md)

[Character grants](docs/weapon-grants.png) · [Fitted kit preview](docs/weapon-kits.png) · [Inventory and discovery rules](save-library/sections/guns/README.md)

### Guns · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/weapons-01.md)

**Record fields** — Actual in save, Lucia, Jason, Kills, Held time, Shots, Hits

**Classes** — Pistols, Revolvers, SMGs, Shotguns, Automatic rifles, Tactical rifles, Sniper rifles, Small game rifles, Heavy, Launchers, Additional records

**Additional history** — Combat shots, Accuracy, Headshots, Incapacitations, Deaths, Farthest kill · raw, Dealt, Received, Owned now flag, Purchased count, Pickups, Loadout time, Weapon spending, Mod spending, Modifications, Kits collected, Lucia kills, Lucia held time, Jason kills, Jason held time

**Fittings** — Pistol grip, Slide, Sight, Trigger, Barrel, Magazine, Muzzle, Frame, Optic, Accessory, Frame · Burst, Underbarrel · Burst, Frame · Default, Accessory · Default, Magwell, Magazine · Auto, Switch · Auto, Magazine · Default, Handle, Underbarrel, Bolt, Stock, Handguard, Handguard · Default, Stock · Default, Barrel · Default, Underbarrel · Default, Stock · Short, Handguard · Short, Barrel · Short, Underbarrel · Short, Follower, Forend, Saddle, Dust cover, Magazine · Short, Sight · Default, Muzzle · Default, Muzzle · Short, Sight · Short, Receiver, Decoration, Magazine assist, Frame · Advanced, Handguard · Advanced, Trigger · Advanced, Trigger · Default, Magazine · Advanced, Heat shield, Lid

**Appearance** — Secondary synthetic finish, Secondary metal finish, Tertiary metal finish, Secondary synthetic tint, Primary metal, Wood, Secondary metal tint, Tertiary metal tint, Inner metal finish, Internal metal, Secondary metal, Tertiary metal, Primary synthetic, Secondary synthetic, Wrap, Primary metal finish, Custom decoration, Primary metal tint, Primary frame, Secondary parts and attachments, Minor parts and attachments, Internal mechanism, Polymer furniture, Primary synthetic finish, Primary synthetic tint, Pattern layout, Inner metal tint

**Weapon Shop slots** — Barrel, Frame, Magazine, Muzzle, Pistol grip, Sight, Slide, Trigger, Optic, Magwell, Frame · Burst, Frame · Default, Accessory · Default, Accessory, Magazine · Default, Bolt, Stock, Underbarrel, Stock · Default, Barrel · Default, Handguard · Default, Barrel · Short, Handguard · Short, Stock · Short, Handguard, Follower, Forend, Magazine · Short, Sight · Default, Muzzle · Default, Muzzle · Short, Sight · Short, Dust cover, Receiver, Heat shield, Lid

### Melee · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/weapons-02.md)

**Record fields** — Actual in save, Lucia, Jason, Kills, Held time, Shots, Hits

**Additional history** — Combat shots, Accuracy, Headshots, Incapacitations, Deaths, Farthest kill · raw, Dealt, Received, Owned now flag, Purchased count, Pickups, Repeat pickups, Loadout time, Weapon spending, Mod spending, Modifications, Kits collected, Lucia kills, Lucia held time, Jason kills, Jason held time

### Explosives · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/weapons-03.md)

**Record fields** — Actual in save, Lucia, Jason, Kills, Held time, Shots, Hits

**Additional history** — Combat shots, Accuracy, Headshots, Incapacitations, Deaths, Farthest kill · raw, Dealt, Received, Owned now flag, Purchased count, Pickups, Repeat pickups, Loadout time, Weapon spending, Mod spending, Modifications, Lucia kills, Lucia held time, Jason kills, Jason held time

### Variants · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/weapons-04.md)

**Record fields** — Actual in save, Lucia, Jason, Marked new, Kit collected

**Classes** — Pistols, Revolvers, SMGs, Shotguns, Automatic rifles, Tactical rifles, Sniper rifles, Heavy, Melee

## Animals

Edit photo, catch and species sales totals from Animals and review named sightings separately. [Field notes](save-library/sections/animals/README.md)

Review all 255 entries, a filter or a selection. Saved photo badges distinguish seen and unseen animals. [Field notes](save-library/sections/animals/README.md)

### Hunting · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/animals-01.md)

**Record fields** — Actual in save, Examined, Sold, Kills, Hunting cash collected, Photos, Attacks on player

### Fishing · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/animals-02.md)

**Record fields** — Actual in save, Examined, Caught, Largest catch, Lost, Sold, Hunting cash collected, Kills, Photos, Attacks on player

### Mammals · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/animals-03.md)

**Record fields** — Actual in save, Examined, Photos, Attacks on player, Sold, Hunting cash collected, Kills, Petted, Praised, Fed, Scolded

### Cats & Dogs · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/animals-04.md)

**Record fields** — Actual in save, Examined, Petted, Praised, Fed, Scolded, Sold, Hunting cash collected, Kills, Photos, Attacks on player

### Reptiles & Amphibians · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/animals-05.md)

**Record fields** — Actual in save, Examined, Photos, Attacks on player, Sold, Hunting cash collected, Kills

### Birds · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/animals-06.md)

**Record fields** — Actual in save, Examined, Photos, Attacks on player, Sold, Hunting cash collected, Kills

### Aquatic · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/animals-07.md)

**Record fields** — Actual in save, Examined, Photos, Attacks on player, Sold, Hunting cash collected, Kills

### Other · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/animals-08.md)

**Record fields** — Actual in save, Examined, Photos, Attacks on player, Sold, Hunting cash collected, Kills

## Equipment

Bulk acquisition previews the total across all 12 flags, including pending edits. Select Match stored count to stage that number with the acquisition changes. Empty filters return to All after Apply. Each tool shows its own measure, such as crates opened or locks cut. [Field notes](save-library/sections/inventory/README.md)

### Equipment · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/equipment-01.md)

**Record fields** — Actual in save, Acquired, saved inventory by character, use counts, raw times, Slim Jim thefts, Metal Detector compendium evidence and the stored acquisition count. [Details](save-library/sections/inventory/README.md)

## Collections

**Messages in Bottles** — Review the found flags and tally, change individual entries and check locations.

Review four Ocio pickups individually and open Exploration bulk actions on the selected task. [Field notes](save-library/sections/collectibles/README.md)

Give unheld cards to a character or mark records found without clearing world pickups. [Field notes](save-library/sections/collectibles/README.md)

### Collectible Cards · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/collections-01.md)

**Record fields** — Cards, Found, Sold, Lucia, Jason

### WAiNK Locations · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/collections-02.md)

**Overview** — Actual in save, Named

**Record fields** — Scanned · date and time (UTC)

### Ahol Street Art · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/collections-03.md)

**Record fields** — Actual in save, Record status

### 1010 Murals · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/collections-04.md)

**Record fields** — Actual in save, Record status

### Exploration · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/collections-05.md)

**Overview** — Actual in save, Total

**Record fields** — Actual in save, Entries, Collected, Discovered, Driven, Kit collected, Completed, Discover all

### Kenton Treasures · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/collections-06.md)

**Overview** — Actual in save, Sold

**Record fields** — Actual in save, Record status

## Activities

Unlock cabinet access together and find 44 newly identified arcade fields. [Field notes](save-library/sections/activities/README.md)

Preview editable scores and times for four activities and track range reward thresholds. [Field notes](save-library/sections/activities/README.md)

### Sports · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/activities-01.md)

**Overview** — Actual in save, Total

**Mini golf** — Actual in save, Completed, Play time, Wins, Losses, Within par, Holes in one, 9 holes · Rounds, 9 holes · Best score, 9 holes · With partner, 18 holes · Rounds, 18 holes · Best score, 18 holes · With partner

**Golf challenges** — Actual in save, Completed, Full challenge, Best score, Holes in one, Longest drive

**Basketball** — Actual in save, Found, Scored

**Hoop totals** — Actual in save, Found counter, Scored counter

**Shots** — Shots, Jump shots, Layups, Best streak

**Pool** — Actual in save, Opponent flag, Wins

**Pool totals** — Started, Won, Lost, Opponents defeated

**Pool tables** — Actual in save, Completed

**Gyms** — Actual in save, Used

**Sports gear** — Pickups, Repeat pickups, Loadout time, Held time

### Racing · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/activities-02.md)

**Overview** — Unique races entered, Unique races won, Total races entered, Races won, Cash won, Races lost

**Record fields** — Entered, Completed, Won, Lost, Cash won

### Race Challenges · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/activities-03.md)

**Overview** — Gold medals, Actual in save, Reward

**Record fields** — Actual in save, Medal, Best time, Best score. Compare the saved Map result with Progress. Use **Sync map to Progress** to align them, then review and apply the change.

### Shooting Ranges · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/activities-04.md)

**Overview** — Time at range, Shots fired, Ranges unlocked, Range counter, Medals, Difficulty 1, Difficulty 2, Difficulty 3

**Record fields** — Actual in save, Best score, Recent score, Times completed, Times cancelled, Shots, Hits, Accuracy, Bullseyes, Master trophy, Best time, Recent time

### Games · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/activities-05.md)

**Tenebrae Lux** — Actual in save, Started, Completed, Play time, End seen, No puzzle failures, Fourth wall broken, Door to Beyond entered, Distance on foot · raw, Page #, Shadow creature #, Bunker puzzle, Arches puzzle, Void puzzle, Beach sliding puzzle #, Unidentified puzzle #, Unidentified credit #, Unlocked (the # symbol groups repeated numbered fields)

**Street Trash III Dezombifier (survivor)** — Actual in save, Started, Completed, Play time, Kills, Deaths, Extractions, Highest level, Core cards, Obsidian cards, Kill streak, Successful extraction, No redraws, Trusting the Process, Mode #, Kill streak #, Mode # · Trusting the Process, RPG · Kills, RPG · Held duration, Combat MG · Kills, Combat MG · Held duration, Hunting rifle · Kills, Hunting rifle · Held duration, Assault rifle · Kills, Assault rifle · Held duration, Double shotgun · Kills, Double shotgun · Held duration, Auto shotgun · Kills, Auto shotgun · Held duration, Polymer pistol · Kills, Polymer pistol · Held duration, Micro SMG · Kills, Micro SMG · Held duration, Heavy revolver · Kills, Heavy revolver · Held duration, Favourite weapon kills, Favourite held duration · raw, Weapon ID, Weapon label ID, Card label ID, Best score flag, Current run, Card bitset · raw, Card slot # · Level, Unlocked (the # symbol groups repeated numbered fields)

**Time Jackers Rewind** — Actual in save, Started, Completed, Play time, Kills, Chronos collected, Under 20 minutes, Pistol only in the past, Data vault and back to slums, One life without optional TUC, Time in slow motion · raw, Enemy kills, .50 pistol · Kills, .50 pistol · Held duration, Assault shotgun · Kills, Assault shotgun · Held duration, Special rifle · Kills, Special rifle · Held duration, Favourite weapon kills, Favourite held duration · raw, Weapon ID, Weapon label ID, Unidentified zone 01, Unidentified zone 02, Unidentified zone 03, Unidentified zone 04, Unidentified zone 05, Unidentified zone 06, Unidentified zone 07, Unlocked

**Bang for Your Buck** — Actual in save, Started, Completed, Play time, Stages completed, Crates found, Top-scoring cabinets, Shots, Hits, Headshots, Average accuracy, Total earnings, Stage cleared after killing all does, Highest grade total, Stage 1 · Completed, Stage 1 · Highest grade, Stage 1 · 100% accuracy, Stage 1 · Grade B with rifle only, Stage 2 · Completed, Stage 2 · Highest grade, Stage 2 · 100% accuracy, Stage 2 · Grade B with rifle only, Stage 3 · Completed, Stage 3 · Highest grade, Stage 3 · 100% accuracy, Stage 3 · Grade B with rifle only, Rifle · Kills, Shotgun · Kills, Minigun · Kills, Buck · Kills, Doe · Kills, Trophy · Kills, Critter · Kills, Crate · Kills, Biggest chain, Unlocked

### Stunts · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/activities-06.md)

**Overview** — Actual in save, Total

**Record fields** — Discovered, Jumped, Jumped with challenge, Times completed, Most flips, Most rolls, Farthest distance, Fastest speed, Maximum airtime, Most height gained, Max height above ground, Run value, Flight completed, Landed, Landed under par, Par time beaten, Pin par time, Best time

### Top Fun Drones · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/activities-07.md)

**Overview** — Actual in save, Par beaten, Found, Counter, Fee paid, Venue best

**Record fields** — Actual in save, Route result, Attempts, Best time

## Contacts

See Randy and Tyrone’s task states and carry one draft between Bret and Animals. [Field notes](save-library/sections/contacts/README.md)

Compare both of Bret’s deck counters and edit six additional fields for Raul. [Field notes](save-library/sections/contacts/README.md)

### Contacts · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/contacts-01.md)

**Bret Vogel** — Target decks completed, Overall target decks completed, Species sold, Animals sold, Most sold species (read-only), Cash earned

**Brian Heder** — Jobs completed, Cash from drop-offs, Vehicle count (stored), Narcotics proceeds, Jewelry proceeds, Marked bill proceeds, Vehicle proceeds

**Donnie Carter** — Lost drug signals tracked, Cash from drop-offs, Vehicle count (stored), Narcotics proceeds, Jewelry proceeds, Marked bill proceeds, Vehicle proceeds

**Dunk Porter** — Tips completed, Narcotics fenced, Jewelry fenced, Marked bills fenced, Cash earned, Vehicle count (stored), Vehicle proceeds

**Kenton Rees** — Shipwrecks cleared (read-only), Meteorites sold, Doubloons sold, Cash earned, Jason · Treasure proceeds, Lucia · Treasure proceeds

**Moses Watkins** — Vehicles fenced, Cash earned, Fence missions completed, Narcotics proceeds, Jewelry proceeds, Marked bill proceeds, Vehicle proceeds

**Pete Wozniak** — Drug drops completed, Vehicle count (stored), Narcotics proceeds, Jewelry proceeds, Marked bill proceeds, Vehicle proceeds, Total fencing proceeds

**Randy Kozlov** — Export list completed (read-only), Vehicles fenced, Cash earned, Fence missions completed, Narcotics proceeds, Jewelry proceeds, Marked bill proceeds, Vehicle proceeds

**Tyrone Russo** — Kitty Litter operation shut down (read-only), Narcotics fenced, Jewelry fenced, Marked bills fenced, Cash earned, Fence missions completed, Vehicle count (stored), Vehicle proceeds

**Yasmani Cabrera** — Robbery tips completed, Narcotics fenced, Jewelry fenced, Marked bills fenced, Cash earned, Vehicle count (stored), Vehicle proceeds

**Vehicles fenced** — Total, Raul

**Unidentified fenced items** — Total

**Raul · Fencing history** — Fence missions completed, Narcotics proceeds, Jewelry proceeds, Marked bill proceeds, Vehicle proceeds, Total fencing proceeds

## Gangs

Search recorded loot across gangs and distinguish saved status, pending edits and historical recovery. [Field notes](save-library/sections/gangs/README.md)

Select hideouts and review discovery, loot and clearance separately. [Field notes](save-library/sections/gangs/README.md)

### Kingfishers · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/gangs-01.md)

**Overview** — Operation goods stolen, Encounters, Members killed

**Record fields** — Actual in save, Hits, Key loot found, Discovered (saved flag)

**Hideouts** — Fishing Shacks, Sunrise RV Park, Manatee Motel

### Kolt & Associates · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/gangs-02.md)

**Overview** — Operation goods stolen, Encounters, Members killed

**Record fields** — Actual in save, Hits, Key loot found, Discovered (saved flag)

**Hideouts** — Kingpin Bowling, June Warehouse, La Cascara Motel, Brooks Boatworks, Stash House

### M7 · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/gangs-03.md)

**Overview** — Operation goods stolen, Encounters, Members killed

**Record fields** — Actual in save, Hits, Key loot found, Discovered (saved flag)

**Hideouts** — M7 Compound, Weed Grow

### La Polilla Negra · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/gangs-04.md)

**Overview** — Operation goods stolen, Encounters, Members killed

**Record fields** — Actual in save, Hits, Key loot found, Discovered (saved flag)

**Hideouts** — Palmer Fishing Warehouse, Watson Bay Safehouse

### Final Chapter · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/gangs-05.md)

**Overview** — Operation goods stolen, Encounters, Members killed

**Record fields** — Actual in save, Hits, Key loot found, Discovered (saved flag)

**Hideouts** — Farm Fix Meth Lab, Biker Hideout, Hog Stars Garage, Irons Building Supply

### San4San · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/gangs-06.md)

**Overview** — Operation goods stolen, Encounters, Members killed

**Record fields** — Actual in save, Hits, Key loot found, Discovered (saved flag)

**Hideouts** — Sound4Sound Studio, La Perle Trap House, Illegal Sneaker Trade, JanJak's Garage, Parlor Apartments

### PTT Youngin$ · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/gangs-07.md)

**Overview** — Operation goods stolen, Encounters, Members killed

**Record fields** — Actual in save, Hits, Key loot found, Discovered (saved flag)

**Hideouts** — Southside Trap House, Kamar Devon Community Center

### Guardia Brothers · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/gangs-08.md)

**Overview** — Operation goods stolen, Encounters, Members killed

**Record fields** — Actual in save, Hits, Key loot found, Discovered (saved flag)

**Hideouts** — Saber Shipping Yard, Casa Guardia, Saber Shipping Facility

### Other criminals · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/gangs-09.md)

**Overview** — Operation goods stolen, Encounters, Members killed

**Record fields** — Actual in save, Hits, Key loot found, Discovered (saved flag)

**Hideouts** — Exotic Animals Front, Mill Station Radar Base, Industrial Weed Grow, Slator Towing Inc, Leonida Carrier Warehouse, Cigar Import Front, Chatfield Storage & Logistics, Ocean Beach Lab, Vespucci Mansion, Gas Station Meth Front, Walker Farm, Backroom Weed Front, Carter Mining Boathouse

## Robberies

Jump to any mapped branch and inspect twelve extra venues with separate visit and robbery counts. [Field notes](save-library/sections/robberies/README.md)

Review multiple location flags or set minimum robbery and visit counts. [Field notes](save-library/sections/robberies/README.md)

### Convenience Stores · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-01.md)

**Overview** — Cash stolen, Locations fully hit / 72, Total robberies

**Record fields** — Hit, Fully hit, Register, Safe, Robberies

### Liquor Stores · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-02.md)

**Overview** — Cash stolen, Locations fully hit / 14, Total robberies

**Record fields** — Hit, Fully hit, Register, Safe, Robberies

### Fast Food Joints · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-03.md)

**Overview** — Cash stolen, Locations fully hit / 23, Total robberies

**Record fields** — Hit, Fully hit, Register, Safe, Robberies, Visits

### Jewelry Stores · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-04.md)

**Overview** — Jewelry stolen, Locations fully hit / 20, Total robberies

**Record fields** — Hit, Fully hit, Register, Safe, Robberies

### Pawn Shops · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-05.md)

**Overview** — Jewelry stolen, Locations fully hit / 15, Total robberies

**Record fields** — Hit, Fully hit, Register, Safe, Robberies, Visits

### ATMs · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-06.md)

**Overview** — Marked bills stolen, Total robberies

### Payday Loans · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-07.md)

**Overview** — Marked bills stolen, Locations fully hit / 7, Total robberies

**Record fields** — Hit, Fully hit, Register, Safe, Robberies

### Fleeca Banks · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-08.md)

**Overview** — Vaults hit (raw), Cash drawers / 8, Safes / 8, Marked bills stolen, Locations fully hit / 8, Total robberies

**Record fields** — Hit, Fully hit, Register, Safe, Vault, Robberies

### ShoreFront Banks · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-09.md)

**Overview** — Vaults hit (raw), Cash drawers / 6, Safes / 6, Marked bills stolen, Locations fully hit / 6, Total robberies

**Record fields** — Hit, Fully hit, Register, Safe, Vault, Robberies

### Lombanks · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-10.md)

**Overview** — Vaults hit (raw), Cash drawers / 6, Safes / 6, Marked bills stolen, Locations fully hit / 6, Total robberies

**Record fields** — Hit, Fully hit, Register, Safe, Vault, Robberies

### Independent Banks · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/robberies-11.md)

**Overview** — Cash drawers / 2, Safes / 2, Marked bills stolen, Locations fully hit / 2, Total robberies

**Record fields** — Hit, Fully hit, Register, Safe, Vault, Robberies

## Challenges

Four new tracker controls show the saved Stats value alongside challenge progress. [Field notes](save-library/sections/challenges/README.md)

Review challenge completions and linked counters across eight categories. [Field notes](save-library/sections/challenges/README.md)

### Combat · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/challenges-01.md)

**Overview** — Actual in save, Counter

**Record fields** — Actual in save

### Criminal · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/challenges-02.md)

**Overview** — Actual in save, Counter

**Record fields** — Actual in save

### Exploration · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/challenges-03.md)

**Overview** — Actual in save, Counter

**Record fields** — Actual in save

### Fitness · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/challenges-04.md)

**Overview** — Actual in save, Counter

**Record fields** — Actual in save

### Shopping · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/challenges-05.md)

**Overview** — Actual in save, Counter

**Record fields** — Actual in save

### Sports · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/challenges-06.md)

**Overview** — Actual in save, Counter

**Basketball Rookie** — Actual in save

**Sports challenge 2** — Actual in save

**Sports challenge 3** — Actual in save

**Sports challenge 4** — Actual in save

**Sports challenge 5** — Actual in save

**Sports challenge 6** — Actual in save

**Sports challenge 7** — Actual in save

**Sports challenge 8** — Actual in save

**Sports challenge 9** — Actual in save

**Sports challenge 10** — Actual in save

### Survival · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/challenges-07.md)

**Overview** — Actual in save, Counter

**Record fields** — Actual in save

### Vehicle · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/challenges-08.md)

**Overview** — Actual in save, Counter

**Record fields** — Actual in save

## Story recap

Locate replay results by chapter even without a completion record. Compare opens individual changes. [Field notes](save-library/sections/story/README.md)

A chapter tag, highest completed chapter tag and recorded mission result are distinct. Commands can represent conditions or timers. Their count cannot establish which mission will start next. No general chapter rewind is established. Use the [capture guide](save-library/sections/story/capture-guide.md) and [15-row worksheet](save-library/sections/story/mission-captures.tsv) to isolate transitions.

Review replay results by chapter and return to the correct tab for staged changes. [Field notes](save-library/sections/story/README.md)

### Prologue · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/story-recap-01.md)

**Record fields** — Actual in save, Completion records, Best time 2, Medal code, Challenge bits

### Chapter 1 · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/story-recap-02.md)

**Record fields** — Actual in save, Completion records, Best time, Medal code, Challenge bits

### Chapter 2 · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/story-recap-03.md)

**Record fields** — Actual in save, Completion records, Best time, Medal code, Challenge bits

### Chapter 3 · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/story-recap-04.md)

**Record fields** — Actual in save, Completion records, Best time, Medal code, Challenge bits, Best time 1, Best time 3

### Chapter 4 · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/story-recap-05.md)

**Record fields** — Actual in save, Completion records, Best time, Medal code, Challenge bits

### Chapter 5 · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/story-recap-06.md)

**Record fields** — Actual in save, Completion records, Best time, Medal code, Challenge bits

### Unassigned · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/story-recap-07.md)

**Record fields** — Actual in save, Best time, Medal code, Challenge bits

## Cheats

Inspect Super Jump and distinguish stored progress from current stats on four cheats. [Field notes](save-library/sections/challenges/README.md)

Choose menu cheats across categories and compare unlocks with saved trackers. [Field notes](save-library/sections/challenges/README.md)

### Player · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/cheats-01.md)

**Record fields** — Actual in save, Tracker complete, Unlocked

### Combat · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/cheats-02.md)

**Record fields** — Actual in save, Tracker complete, Unlocked

### Spawn Vehicle · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/cheats-03.md)

**Record fields** — Actual in save, Tracker complete, Unlocked

### Environment · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/cheats-04.md)

**Record fields** — Actual in save, Tracker complete, Unlocked

### Screen Filter · [save example](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save/blob/main/progress/cheats-05.md)

**Record fields** — Actual in save, Tracker complete, Unlocked

## Card pickup evidence

[Run 22 coverage and controlled pickup tests](save-library/sections/cards/world-pickups.md). Collection edits leave the physical world records unchanged.

World pickup results show the collection flag next to each exact site. See [the matched replay evidence](save-library/sections/cards/world-pickups.md#matched-captures-and-placement) for the limits of this comparison.

## Transfer one card pickup from matching captures

The preview requires one new paired GUID with a matching prop and position. It verifies existing links, rejects duplicate and invalid indices, and replays the observed insertions while retaining the original game clock. Only GameClockHour, GameClockMinute and GameClockSecond may differ outside the three arrays in Persistence. Other save sections come from the working copy. A new review replaces the previous plan. Reopen the preview after changing the working revision.

A matched transfer is a world-only operation. Owning a card does not provide insertion positions for an arbitrary save. There is no bulk suppression of map icons. Fourteen comparisons matched the offline reference outputs. The Gold Badge output matched a previously tested console save. Other locations still require in-game checks.

## Garage condition and stock rims

[Storage details and six-save coverage](save-library/sections/garage/README.md#edit-fuel-and-dirt-recognize-stock-rims-and-explain-trackers).

## Transport and Industrial

[Discovery evidence and remaining Off-road test](save-library/sections/vehicles/README.md#vehicle-discovery-evidence).
