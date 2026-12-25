# GTA VI Editor for DEVS · Preview 12 manual

[Start here](README.md) · [Download for Windows](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/releases) · [Field reference](FIELDS.md) · [Example save](https://github.com/whiteshark-1975/GTA-VI-999-Story-Save)

**Read a save** → [Workspace](#workspace) · [Tools and map](#tools-and-map) · [Stats](#stats) · [Character](#character)

**Build a loadout** → [Garage](#garage) · [Wardrobe](#wardrobe) · [Vehicles](#vehicles) · [Weapons](#weapons) · [Gun setup](#gun-setup) · [Equipment](#equipment)

**Track progress** → [Animals](#animals) · [Collections](#collections) · [Activities](#activities) · [Contacts](#contacts) · [Gangs](#gangs) · [Robberies](#robberies) · [Challenges](#challenges) · [Story recap](#story-recap) · [Cheats](#cheats)

## Workspace

The **999% Story Save v1.0.2** label appears only when the original file exactly matches the published release. The browser tab shows the version too. Edits to the working copy keep the source label. Opening an edited export as a new save gives it its own Source ID without the release label.

Check the filename and 12-character Source ID before editing. The ID comes from the original file and stays the same through Apply and Undo. File details shows the separate working revision. The header includes chapter and last mission when available. Use Find anything (Ctrl K) to jump across sections. On a phone, More tools opens the rest of the toolbar.

1. **Read my save** opens a decrypted story file in a separate workspace. Keep a backup of the complete console session. This editor handles the loose file. Console transfer is a separate step.
2. **Find anything** (Ctrl+K) searches across areas. **Filter** narrows the current list. Use the category tabs, pagination, **Table** or **Gallery** where offered. **Expand** hides navigation to give the record more room. Click an available photograph for the viewer, previous/next and original size.
3. **Actual in save** reports the applied state. An editable counter can disagree with individual records. A blank or unavailable value is different from zero. Read the checkbox label, especially on photos where discovery and ownership have separate controls.
4. Edits are staged. Open **Changes** to inspect pending values, return to a record, discard an edit or preview effects. Resolve invalid values and incompatible selections before applying. Review linked inventory items and optional rewards in the confirmation panel.
5. **Apply changes** writes the reviewed set to the working copy. **Undo**, **Redo** and **Revert all** handle applied work. Use **Download working save** to export. Reopen that file and compare the changed records before testing it on a spare slot.
6. **Open another save** starts a separate session. Export first. **Advanced / Raw** exposes the underlying sections and stored values for investigation. Keep large IDs exact. Raw fields may lack the context and linked updates of the dedicated controls.

## Tools and map

Expand Interior place references in the Atlas. Search 1,137 English-labelled sites, or include locations without an English name for all 1,653 sites. Select a result to focus the map and see nearby pins. An interior location may be above or below ground. It does not imply access or change progress.

Open World → Saved media. Filter by series to mark or clear matching finished flags. Reset playback clears elapsed and progress seconds while keeping the recorded duration. Choose the last series and episode independently. Display controls apply to existing records. In-game resume behaviour and screen locations remain unverified.

Open World → Tutorial prompts and filter by name, prompt or state. Bulk actions affect matching ordinary entries. Existing escalating prompts use their own observed levels and exhaustion states. Restoring a prompt does not replay a mission. In-game display timing remains unverified.

In **World**, search for a property or task. Adjust individual entries or use **Record matching missing** after filtering. Exhausted tracks used interactions, unlocked tracks availability and discovered tracks known tasks. Marking Paint wall as discovered leaves the paint colour unchanged. Garage purchase prompts leave parking access unchanged. The editor preserves unnamed entries.

In **World**, pick a hidden, unvisited region to leave for a final trip. Check how much fog will remain before applying. Some surrounding cells can stay covered too. To change only the visit flags, filter the region list and stage the matching visits separately. Revealed regions cannot be hidden again by this tool.

Open **Save health** to compare range access and awards, earned challenge rewards and found or sold cards. World pickups and pickup counts have separate results. Review a finding in its editor section before choosing changes.

Choose options in **999% Me** and select **Export preset**. Open a different save, choose **Import preset** and select the JSON file. Review eligible options, unavailable choices and linked rewards. **Use eligible choices** replaces the form selection. Check the recipient for shooting range awards. Preview changes, stage the preset and use Apply changes. Undo restores the previous working copy.

Open Save health and choose Fix available, Review only or Information. Expand the preview before staging an inventory repair for Jason or Lucia, or unlocking an earned Coal Roll or Red Headlights reward. Use Apply changes once. Review an unlinked garage vehicle by name and plate without changing its registration.

Add stops from multiple categories, choose a card site and use Nearest first to order stops by straight-line distance. The browser remembers the route for the original file on this local editor address. A different file with the same name gets a separate route. Check the storage notice before closing the page. Save full route exports a text checklist with a source ID, stop coordinates, progress and available directions. Clear route removes stops without changing your save.

| Tool | How to use it |
|---|---|
| Leonida map | Choose layers, filter by status, zoom, fit or reset. **Show on map** on a linked card or vehicle narrows the view to that item. Several pins can represent alternative locations. Check card location confidence and the pickup evidence. Vehicle spawns can depend on game conditions. |
| My route | Select a pin and **Add stop**, or add the filtered results. Mix categories, remove stops and use **Hide completed** to focus on open work. Lines connect numbered stops directly. There is no road navigation. Check unknown entries separately. |
| 999% Me | Select supported categories on your current save. Review proposed counts, skipped records, medals and reward choices. **Preview changes** before staging. Apply separately from manual edits. This uses your own progress, without importing the published story save. |
| Save health | Review checks and jump to affected areas. Inspect ownership issues and stage an inventory repair only when offered. Check the proposed items and the result after reopening. |
| World | Set time of day across linked clocks while preserving the date. Disagreeing clocks block that edit. Inspect named regions, revealed cells and visits. Apply individual visits separately from bulk discovery. |
| Time records | Inspect stored times and their units, review edits and export the time inventory as JSON. Preserve unknown units when comparing values. |
| Inventory | Filter and search saved entries by group. Use character-specific pages for operations such as fitting a gun part or wearing a garment. |
| Compare | Compare progress and record changes, filter matches and download the results. Review the before and after values before staging an available revert. |
| Backups | Compare a dated recovery copy or open it in a new session. Export the current work before opening another copy. |
| Changes | Inspect staged fields, applied changes, reward decisions and the export review. Use the record shortcuts to locate the source of a change. |

## Stats

Expand a robbery line under Completion to see the categories included in its total. Use category sum stages a correction when the saved counter differs. Location flags, checklist percentages and individual business records remain separate.

The visit planner groups 651 shop locations, including 35 with counters under Robberies. Fill missing visits to set zeroes to one while preserving return visits. A visit alone does not clear a robbery or mark a map discovery.

Cocaine flamingos and Unique playlists each have a separate saved percentage. Changing one percentage leaves the other and the world records alone. The checklist asks for 100 flamingos out of 125 world locations. Seven music locations belong to two sets.

In **Progression counters**, search by activity or reward. A shared counter appears once with each target listed. Choose an individual value or review the filtered targets before applying. Changing a counter alone does not grant a reward or replay an activity.

Find 31 newly named fields in Stats and Driving History. Review lethal and nonlethal gradings in Combat, water timers in Travel, and golf and pool records in All Stats. Restore a single edited value without clearing the rest of the draft.

Choose **Stats → All Stats → Edit deaths by cause**, or **Combat → Deaths**. Search for **Deaths by combat** to go straight to that row. Total deaths, causes and character values are independent. Changing a cause leaves every other count as saved. Mission deaths and suicides share their edits with All Stats.

 In **Travel**, a taxi ride and a taxi purchase have separate counters. In **Consumption history**, a character edit can update a matching total when both character values already add up to it. An explicit total takes precedence. [See the field guide](save-library/sections/stats/field-guide.md).

**All Stats** puts the shared value beside Lucia and Jason when present. Check the unit before entering amounts, durations or distances. **Completion** pairs checklist credit with record counts and linked counters. Expand an objective to find the remaining tasks. Editing a displayed percentage or team counter alone cannot create missing pickups.

- **Consumption** tracks calories, character and shared counts and the last recorded consumption value. **Shops & venues** separates visits from robberies.
- **Money history** covers earnings and proceeds. Use Character for cash on hand. A lifetime total does not describe the current balance.
- **Travel**, **Combat** and **Wanted history** separate totals and character records. For one vehicle or gun, use its own history instead of changing an overall total.

## Character

In the wallet, select **Create missing shared inventory balance** if the coin row is absent. DacityCoin is a shared inventory balance. Enter a positive quantity or use 200, 800 or 1,500 as a starting value. These are individual reward amounts. A missing row stays absent until you stage a change. The edit leaves both characters’ cash, stacked wallets, bank accounts and reward history unchanged. The in-game effect still needs verification.

In **Wallet**, choose a savings threshold to fill the existing savings field. You can still type any supported amount before applying. The interest bands describe catalogue conditions. They do not predict when the game will pay interest. Early saves without an editable savings account have no target control.

Under Profile & gear, choose a first vest and whether to wear it. Existing wardrobe and locker rows can be recoloured individually. Keep wardrobe colours distinct. If several torso rows exist, the generic Wear action cannot choose one safely. Check the linked outfits before applying.

In Wallet, expand stacked checking to inspect the saved rows. Changing a stacked balance requires a separate opt-in. The preview shows the target and any counters left unchanged. Rewriting can zero balances on existing rows and redistribute the target into $85,000 stacks. Check the ledger and keep your original. Console spending above the regular limit is unverified.

In **Training**, each character has separate Strength, Cardio and Focus points. Choose a level first, then adjust points if you want to override the reset that accompanies a level change. The target follows the selected level. At maximum level there is no further target. Session meters and lifetime counts remain separate. Strength points were zero in the game-written samples. Changing them is an advanced edit and body repair can clear them.

Choose individual attributes in Auto Set skills for Lucia, Jason or both. Review the projected changes before applying. Higher values and pending edits are preserved. The names are inferred, and raising a value may have unwanted effects.

In **Vitals**, check who is active before changing current health. A stored vest can hold 150 armour while the character wears something else. Edit either stored amount independently. Wearing the vest is a separate outfit change.

In **Skills**, choose **Auto Set skills**, select one or both characters and pick a target from 1 to 99. Review each increase before adding it to your changes. Higher scores and pending edits stay intact.

Select Lucia or Jason before changing personal values. Review the shared relationship score, **Max Love**, active health and combined armour separately. The current health reading can exceed the health bar capacity.

- Edit health, stamina, melee stamina and focus capacities independently. Attribute 24 has conflicting interpretations. Its effect needs testing.
- Strength, cardio, focus and weight have character-specific limits. Check linked body changes before using a maximum. Inspect **Repair body** when the saved values disagree.
- Look at the seven skill values, criminal profile and breaking points. Review vest state separately from stored armour and use the wallet control for cash on hand.

## Garage

In Garage choose a destination and search source configurations by model and preset. Of 3,514 structurally verified builds, 2,094 pass the ordinary garage picker checks. Comparison entries explain what is missing. Choosing a preset applies the source build, not later changes made to a donor car. Official standout discovery remains independent. Parts are scoped to model, base specification and slot. The combined catalogue contains 468 additional mods on 267 models, including 237 stitching colours. Source conditions and in-game appearance still require console testing.

Garage model comparison adds handling values for 281 of the 285 performance entries. Sort to compare stock parameters. Zero is recorded, a dash means no value was established. These are source parameters, not measurements of installed modifications. Two Comet S2 builds can be identified from their saved preset. Source builds are available separately. The saved race examples contain modifications beyond the default recipe.

In Garage → Vinyls & paint, look for a brand or styling reference on a supported installed part. A reference describes a decal rule and can depend on other parts. Use the existing matching slot to choose an alternative. Changing one part does not apply the whole style or change the paint palette.

In the Garage model selector, compare the current vehicle with a candidate, search or sort by a performance parameter and choose a supported model. The two OpenSix VehiclePerformanceData maps supply 285 records. Their raw parameters have no verified unit conversion. They do not predict custom tuning. Models without a picker entry remain comparison references.

Garage catalogue listings show base and conditional prices for eight matched properties. Filter to see totals for unowned matches. Five unpriced listings stay out of the arithmetic. The Chapter 3 bank add-on is referenced by the price rule. Actual eligibility needs an in-game check. No balance is deducted.

Check **Standout discovery** to compare linked vehicle records with the compendium. Filter the list, then mark one or all matching missing designs discovered. A linked vehicle can be away from its parking spot. This action leaves driving history, garage inventory, kits and world pickups unchanged.

Choose **Apartment parking** to add one saved parking space. It is separate from Bayside Apartment. The edit leaves property purchases and story access alone. The address and in-game access remain unverified.

In **Mod shop services**, use the Pay ’n’ Spray vehicle sales checkbox to edit the saved service flag. This leaves parked vehicles, registration, cash, award history and Help records intact. In-game availability may still depend on the vehicle and story.

Open **Property reward availability** to compare six garage rewards with saved ownership. Select an individual reward or filter the list before staging a group. Salton changes its property and container together. Tick **Include non-vanilla Salton in bulk** to include it in a group. Choose the big house stash separately. Its partial state occurs in real saves, including the reference save. These switches leave cars, parking ownership, chapter progress and house condition untouched.

Open **Mod shop tutorials**. Search by shop name and mark one or the matching set as seen. Clearing a seen record lets the game decide whether to offer the introduction again. Shop access and vehicle storage are independent.

Compare stock models when adding or replacing a vehicle. Use road or off-road ratings to narrow the list, then explicitly pick your model. Ratings are game points. Speed does not represent mph or km/h. Installed upgrades can change performance.

To unlock a subset, go to **Locked locations → Unlock all garages** and choose the option to pick locations. Search by garage name or area. Select matching locations, then narrow the search again to add more. Review the selected names before adding them to changes. Properties that need separate confirmation remain available individually.

**Ocean Beach garage** and **Big Pine** both have a non-vanilla **Unlock** switch. Turn it off before Apply to cancel. Ocean Beach requires individual confirmation because in-game access remains unverified.

Use **Add parking record** on a locked safehouse or special location and confirm before applying. These individual actions leave story access and building appearance unchanged. Ocean Beach may remain inaccessible in game.

Under **Locked locations → Unlock all garages**, choose standard garages, standard and non-vanilla together, or non-vanilla only. Big Pine and Salton can also be unlocked individually. Review the locations, choose **Add to changes**, then **Apply changes**. Parking counts describe saved spaces. Jason’s house shows the estate flag independently of ownership.

Select vehicles in **Garage** or narrow the list by owner. Open **Bulk maintenance** to repair, clean, refuel or remove supported trackers. Check the vehicles and skipped rows, then choose **Add to changes**. Under **Locked locations**, use **Unlock all garages** to review eligible locations. Both actions wait for **Apply changes**.

Compare the installed part with a candidate for the same model and slot. The picker covers 505 combinations across 169 models. Check fit in game. [See the controls](docs/tour.md#find-a-replacement-by-name).

**Find a car.** Open its property and space or check personal storage. Compare owner, active status, edition assignment, registration, tracker and condition. The garage list describes vehicles stored in this file. For compendium progress go to [Vehicles](#vehicles).

**Add, move or replace.** Choose **Add vehicle** and an eligible empty space. A property unlock changes its count. **Move or swap** into an occupied space exchanges the cars within that garage. Pick the destination on one car. **Replace vehicle** and **Remove vehicle** are unavailable for protected active and edition records. Check both spaces after export.

| Workshop area | Controls and limits |
|---|---|
| Identity | Review owner, shared assignment, plate positions and validation. **Remove tracker** appears for supported records. A record-number repair is offered only for eligible conflicts. |
| Condition | Inspect saved fuel, damage and dirt. Repair, clean and refuel where offered. Open Trunk to change cargo. |
| Trunk | Open **Garage → Edit → Trunk**. Choose a numbered space to jump to its contents. Adjust quantities from 1 to 99, fill an empty space with a stash bag or add an item that fits an existing bag. Empty the bag before removing it. A smaller capacity must still fit every occupied space. Apply trunk edits separately from other changes to the same vehicle. |
| Performance | Compare installed engine, transmission, induction and boost. Use offered upgrades for this model. |
| Paint and trim | Inspect paint layers, colour, specular values and finish. Check rims, tint, vinyl or livery and tire lettering where supported. A catalogue label alone cannot confirm compatibility. |
| Tires and protection | Read tire, tread, sidewall and grip. Experimental tire swaps require a matching build of the same model. Separate resistant glass, armour and run-flat parts differ from cosmetic window tint. A missing separate part does not establish factory protection. |
| Presets | **Rebuild as full preset** uses a compatible build. Check the Devil’s Rope protection option when available. Wyman restoration builds use their stored presets. A garage edit leaves restoration missions and discovery separate. |
| Developer inspection | Search components and groups. **Export vehicle JSON** captures applied values before pending edits. Internal identifiers belong in diagnostics. An installed part can be visible without a verified replacement. |

### Vehicle styles and developer tools

**Save style** exports the supported style choices. **Load style** accepts compatible options from the same model. Apply or discard conflicting edits on that car first. Review each change before staging. Registration, plate and cargo stay with the destination vehicle. Linked paint or shop records may change.

**Presets**, **Vinyls & paint**, **Windows & glass**, **Paint colors**, **Wheels & tyres**, **Performance**, **Body & trim** and **Garage & service** expose different aspects of the build. A vinyl selection changes the design independently of extra layers. The protection bundle changes glass, run-flat tires and body armour together. Check the selected build and individual settings first.

**Saved components** lists component groups, unresolved entries and locked slots. Direct choices can span multiple models. Apply them separately from workshop edits on that vehicle. **Developer fields** includes Record bytes, Ordered components, Vehicle inventory and Attached items. Preserve saved byte order. Item IDs use unsigned decimal and other editable integers use signed decimal. Structural links are locked. Use an expendable copy for experimental combinations.

## Wardrobe

Use Shop reference in Wardrobe to narrow the garment list, select individual items or grant the filtered group. The catalogue links 31 Lucia garments and 32 Jason garments to nine shop labels. Changing stores excludes previous selections from other stores. The reference does not guarantee current stock. Saved availability is separate from inventory.

In Wardrobe, filter by the game's primary shop colour. The catalogue has 5,252 usable chips and 384 transparent entries. Chips also appear on matching barber, manicure, tattoo, gun and phone case choices. A chip represents a colour, not the finished texture. Choose a clothing combination to stage its pieces on an eligible look. Unlisted layers and existing outfit names stay in place. The 25 groups include four variations of named packs. A group can be a partial outfit.

Open Wardrobe → Body and select the look you want to change. Recorded RPG shapes have nine Jason and eleven Lucia options. Seven additional Lucia adjustments use a layout observed in a modified save. They are unverified in-game. Changing one look leaves training stats and other looks untouched.

Use Estimate with GTA+ in the wardrobe bulk planner to compare your budget under a 10% reduction on eligible items. The estimate rounds each charge up to the nearest dollar. The planner uses catalogue prices by default and keeps full price for unmatched pieces. No subscription check or wallet edit is performed.

Look for six extra Lucia styles in the barber controls. They update both appearance and wardrobe records. Straight Lob & Wide Headband has a matching example in a modified save. The extra styles still need console checks.

Search **Catalogue combinations** by garment and choose one look or several. The selection counts each missing piece once per character. Two motocross looks keep their chest guards separate. If the character already owns every piece of a supported look, select a free saved outfit slot and choose **Load owned pieces into outfit draft**. Review the draft before applying. Acquiring clothes alone leaves your worn outfit untouched.

Choose Lucia or Jason and open **Shop availability**. Search by label or filter by category, ownership and availability. Choose one offer or unlock the filtered results. Use the normal wardrobe grant separately to put a piece in inventory. Shop edits preserve worn outfits, purchases and balances.

Under **Tattoos**, open **Tattoo shop reward sets**. Search by design or select a wearer to find sets that include them. Unlocking a set includes every wearer listed for that set. Review the individual offers before applying. This leaves worn designs, tattoo ownership, award history and activity progress alone.

Check Review changes before applying a large selection. Inventory space shows the cost for each character. Both characters’ vehicles use Lucia’s entries. If a selection exceeds the editor allowance, remove some pending additions and preview again. The allowance is an editing safeguard. It does not establish a console limit.

Use a budget to pick missing garments by base price. Review selected items, exclusions and the total before applying. Prices can vary in shops. The editor leaves cash and bank balances untouched. Clear the budget to include items without known prices.

In the nail salon, change a polish when its equipped row matches the saved appearances. Review the affected looks before applying. You can clear a linked manicure or keep the equipped choice when extra rows exist. A first salon purchase needs a matching saved look before it can be switched here.

Open Barber for a character to change hair and colour together. Lucia also has brow and lash choices. Jason has beard styles and beard colours. Check the source of each choice and review the preview before applying. Use the separate story colour controls when you want to keep different hairstyles across Lucia’s looks.

Choose a character and open Tattoos. Search by design and filter by finish or known body area. Preview additions and removals before applying. An alternate look may reference a tattoo that is absent from the base appearance and inventory. Test new combinations in a spare slot.

In Lucia’s story hair controls, select one saved look or all eligible looks and choose a shade. The colour-only edit preserves each hairstyle. Reuse an existing shade, choose story dark or try one of 37 matched presets. Apply style or repair edits separately.

In **Saved outfits**, choose a garment to inspect its available states. Catalogue choices belong to that exact item. Some depend on another piece, such as a hood or a shirt. Preview the outfit before applying and keep a copy for in-game checks.

Choose Lucia and open **Story hair**. Compare the styles and colours on her saved looks. Choose one of 35 story styles and either preserve each colour or apply Story dark. Check the preview before replacing multiple styles. Where detected, piercing and hairstyle state repair has its own control. This edit does not buy or unlock clothing.

Choose **Reward clothing sets** in the bulk picker and search by a garment name. Select Jason, Lucia or both. Review owned, missing and skipped pieces before staging the set and choosing **Apply changes**. This leaves your outfit and award history alone.

Choose **Award grants the item** to find garments listed as direct rewards. Pick **Owned with zero unlock state** to compare your inventory with the saved unlock records. A missing row differs from an existing zero. Neither proves that you lack the garment. Combine these filters with a category and search. In the bulk picker, **Select matching missing** adds the matching unowned pieces to your selection. Review the selection before **Apply changes**.

A named slot with no clothing pieces can still be occupied. Wardrobe checks untouched saved outfits for both characters before committing changes, including the hidden position. Restoring a whole appearance explicitly restores the chosen character’s look.

In Saved outfits, open the destination menu and choose Copy from another slot for the same character. Check the name and piece count before Apply changes. Discard copy cancels just that edit. On phones, outfit actions and worn layer choices now have their own rows.

Choose **Give clothing in bulk** for Lucia, Jason or both. Add missing clothing across the catalogue, use the current category and filter, or pick individual styles. Review skipped items and add the selection to your changes. Apply once.

Mission clothing and luxury watches have separate opt-ins because they can affect progress. Extra database items require an individual selection, one per batch. Changing ownership keeps current and saved outfits intact. More owned pieces can make additional styling options available.

Give or remove individual styles. Back to results returns to the list you were browsing. [See the controls](docs/tour.md#compare-styles-of-one-garment).

[Full outfit editor and body changer instructions](README.md#outfit-editor-and-body-changer) cover **Wearing now**, **Body**, **Saved outfits**, **Outfit library**, **XENO catalogue**, **NPC pieces** and individual ownership. Select the character first. Protect a favourite outfit by choosing another eligible destination. Face-only edits, whole looks and wardrobe ownership affect different records.

**Export pieces** saves a slot’s stored pieces as JSON. With pending edits, **Export saved pieces** still refers to the applied slot. **Import pieces** accepts a compatible file for the same character, up to 32 KiB and 128 pairs. Check the destination slot before applying. This file carries the outfit pieces only.

## Vehicles

Choose the standout count beside a base vehicle, or open **Standouts → Base model family**. Combine the family with a category and search. In **Bulk vehicle progress**, use the current filters to limit edits to those results. Changing a standout leaves the base vehicle and garage untouched.

If Sedans shows 29 but a verified entry is missing, choose Discover or Driven on that row to restore it. The preview identifies repairs that leave totals unchanged.

Open **Bulk vehicle progress** to discover vehicles or mark them driven. Choose the current category and filters, all six lists, or a hand-picked set. Review skipped entries and add your choices to the global **Apply changes** list. Marking an undiscovered vehicle driven records discovery too. A base discovery updates linked counters. Standout discovery adds only the compendium entry.

In **Standouts**, choose **Mark kits collected** to edit the separate kit flags. Use **Unlock vinyls** for compatible saved flags, then check the shop in game. To see the vehicles you actually own, open **Garage**.

**Cars** is divided into Coupes, Muscle, Off-road, Pickups, Sedans, Sports, Supercars, SUVs and Vans. **Bikes**, **Watercraft**, **Aircraft** and **Service** have their own lists. Use the photograph to check discovery and the separate **Driven** control to record use. Some existing discoveries are protected.

**Standouts** has its own category selector. Check discovery, driven status and **Kit collected** separately. The kit checkbox changes collection credit only. It leaves garage ownership, discovery, driving and totals alone. Extra kit groups outside the standout count have unverified names. For a physical vehicle, inspect [Garage](#garage).

**Vinyls** shows tracked unlock flags. Look in the workshop for a compatible vehicle’s installed livery. **Driving history** separates total travel from character, owned and stolen driving time and distance. Check raw last-driven dates and respray counters before changing them.

## Weapons

In Weapons, open the gun setup for a standard kit and look for Source parts configurations. Search the listed components and inspect what is fitted, available or missing before adding changes. The 209 configurations cover 41 weapon specifications with 5 to 14 listed parts apiece. Unlisted slots stay untouched. Character, ownership and available kit space determine which changes are available.

For a Klose K17, look for the MCD Deever Tech Suppressor in the standard kit shop. The VF-G1 can switch between compatible optics already held on its standard kit. The Aftermath Suppressor and AdB FRA Brighthour Tactical also require an existing compatible part.

In **Melee → Optional melee weapons**, choose an individual item or filter by golf clubs, knives or tools. Select Lucia, Jason or both for a missing-only grant. The tool preserves existing unowned rows and shows them separately because the ordinary grant cannot convert them. These additions leave discovery, awards and variants intact. Equip behavior still needs console verification.

Under **Guns**, open **Weapon shop availability**. Edit individual offers, the available records for one weapon or all shown offers. The H-AT, GLR40 and LMG 6 have separate base, kit and ammo flags. Baseball Bat and Aluminum Bat have base entries here. Missing rows are skipped, including machine gun ammunition on early saves. To give a weapon to a character, use the inventory controls separately.

Restore Jason’s missing gun shop coupons individually or together. Existing coupons stay in place. The modification coupon was observed in saves. The weapon coupon uses the matching catalogue template and needs an in-game check. This leaves the tutorial, purchases and award history untouched. The shop decides whether to apply a discount.

Choose a mission loadout to compare its equipment with the specified character’s inventory. Select missing base weapons individually or together. Mission ammunition and temporary effects describe the original scene. Applying the weapons leaves story progress, temporary effects and equipped hand unchanged.

Filter variants by store and compare prices. Check each character separately. For an owned kit with an independent award, you can record missing award history without buying another copy. Existing history is preserved, including repeated grants. Linked awards follow the ownership controls.

To update only variant collection, open **Variants → Bulk weapon progress → Mark kits collected**. Use current results, all variants or a hand-picked group. Select matching missing kits and check the preview before applying. This flag is shared. Giving a weapon, fitting a kit and discovering it remain separate actions.

Give the Arras Flasher or Machete to Jason, Lucia or both. In Bulk weapon progress, expand a skip reason to see the affected weapons and characters. Discovery stays separate. The Pipe Wrench and Candy Suxxx Bat use labelled illustrations alongside 209 verified images.

Choose **Bulk weapon progress**. Pick a character or both, then give base weapons, variants or both. Use the current filter, pick individual weapons or review all four lists. Expand the preview to see what the editor can add and what it skips. Use **Discover weapons** separately to update the compendium.

Open **Gun setup** to see each character’s fitted kit. Selecting a different kit updates its image and marks it pending. Your existing setups stay available. Use **Apply changes** once to save the staged edits.

| Page | What to inspect or change |
|---|---|
| Guns | Filter pistols, revolvers, SMGs, shotguns, automatic, tactical, sniper and small game rifles, heavy weapons, launchers or additional records. Check each character’s saved inventory before opening Gun setup. |
| Melee | Distinguish menu weapons from additional inventory records. Check held time, kills and available history. A discovery can remain after an item leaves inventory. |
| Explosives | Compare each character’s ownership and use statistics. A saved weapon entry alone gives no ammunition quantity or equipped status. |
| Variants | The photo tick adds a missing discovery. Character ticks give that character the variant and its base weapon. **Marked new** and **Kit collected** are independent. Check the range award separately. |

**Before removing a variant**, review the selected character. Unticking can remove copies, their customizations and a linked award. For a missing Nightmare KZ-59, first check the photo, then the intended owner and finally the inventory after Apply. A gold medal alone cannot establish that the weapon is held.

**Weapon history** expands the basic kills, held time, shots and hits with available combat counters, accuracy, headshots, incapacitations, deaths and raw distance readings. Compare fields with the same scope before changing totals.

## Gun setup

Use **Standard components** on a specific copy to restore its listed parts. Review which parts will change before staging. Optional parts outside the list stay fitted. The panel covers 46 models where the weapon, kit and engine agree.

Open **Shop builds** for the selected character and gun copy. Choose a build and review its matched, pending and unmatched parts. Stage the supported changes and check the preview before applying. A paired finish can cover multiple parts in one action. If any entries remain unmatched, the result is a partial build. The seven reward configurations are listed separately.

Choose a character and a specific copy of the Morgan, Duke 1922, K17 or Girardi ES9. Review the reward configurations for its standard kit. Each preview separates fitted parts, owned parts you can fit, additions and unmatched slots. Check the unmatched count before applying a partial setup. Parts outside the configuration stay in place. Switching to a variant or awarding a gun is a separate action.

Choose a common finish for compatible parts, then adjust the frame or attachments individually. [See the controls](docs/tour.md#match-a-finish-across-a-weapon).

1. In **Weapons → Guns**, expand **Gun setup** on a supported row. Match the owner and copy number. An unowned slot can contain retained data.
2. Select **Active kit**. Switching keeps each setup. A fixed variant uses its own parts. Choose the standard kit for editable attachments.
3. In **Weapon Shop**, inspect space for the whole kit and each slot. **Own only** keeps a spare. **Buy and fit** installs the selection. Shop edits leave cash unchanged. Some offers are add-only and some unfitted options are experimental.
4. Under **Fitted parts**, select an eligible magazine, muzzle, sight, optic, grip, stock or other saved choice. Only one part can be fitted per slot. **None fitted** retains the part. Unticking a removable optic deletes it from the kit. Most owned parts cannot be deleted here.
5. In **Appearance**, review finish, tint and wrap separately from purchases. A finish can change coating and colour together. Options depend on the exact weapon, kit and saved parts. Unsupported values remain visible for inspection.
6. Apply and reopen the same character, copy and kit. Confirm both the active kit and the fitted parts. Test equipping in game on a spare save.

### K17 MCD appearance example

| Zone | Examples from the supported catalogue |
|---|---|
| Primary frame | Military polymer dye, light or dark bronze metallic |
| Secondary parts and attachments | Polished gold, Glydon gloss, light bronze metallic |
| Minor parts and attachments | Nickel boron, matte Panther, polished gold |
| Internal mechanism | Stainless steel, matte Panther, polished gold |
| Polymer furniture | Coyote or Stealth polymer dye, dark bronze metallic |
| Wrap | Transparent Tropical topcoat |

The catalogue describes recognized recipes. The actual dropdown is filtered for the selected copy. The editor does not promise every in-game shop finish for every weapon.

## Animals

Record hunting sales by choosing an item and quantity. Review the proceeds before applying. Species history, Bret’s totals and first-sale counts update together. Your wallet, carried items and target decks stay unchanged.

Use **Variants to examine** to find alternate sightings with their own flags. Open **Study & variants** to change one recorded variant. Bulk examination includes saved variants and keeps the species count unchanged. Missing siblings are never created. Choose **Study details** or search by habitat or weapon to narrow the list. The value is a tier. A female turkey sighting alone does not establish a menu count because the in-game observations disagree.

In **Fishing → Fish caught by lure**, compare the six catch counters with the gear in each character’s inventory. Editing catches leaves inventory and species records unchanged.

Open **Animals → Animal history** to filter photography, hunting, fishing and extra records. Edit total photos, fish caught or unique species sold alongside their related counters. The same value shares a draft with its other editor views. Peaches and Cheddar Biscuit appear under **Named sightings** when the save records them.

Open **Animals → Bulk animal progress**. Choose **Discover as seen**, **Discover and examine**, or **Examine seen animals**. Target the current filters, all eight groups or a hand-picked list. Review skipped entries and add your choices to the global changes.

A photo badge shows the saved sighting. The checkbox previews your edit. For supported missing Photos and Attacks on player counters, zero leaves the file untouched. A positive entry creates the counter.

Select **Hunting**, **Fishing**, **Mammals**, **Cats & Dogs**, **Reptiles & Amphibians**, **Birds**, **Aquatic** or **Other**. Check seen status first and examine the separate study flag. Review available photos, encounters, attacks, kills, sales and hunting income or species-specific catch fields. An examined counter can disagree with individual flags. Use the species record to investigate. The Other group includes special entries such as Patriot Cat.

## Equipment

Open Optional pocket items and select Special jewelry or Catalogue documents. Choose an owner and review the filtered list before staging one of each. Keep the two Fuego necklaces separate. These 15 items use catalogue definitions. In-game use is unverified. They do not update world pickups or mission records.

Open **Safehouse stock** to adjust food, drinks and supplies. Filter by group or availability. **Fill missing observed stock** uses one or two units for the visible missing items with ordinary examples. Existing quantities stay intact. The 39 items seen only at 999 in one additional save require individual selection. The editor keeps pocket copies separate.

Open **Extra tools → Optional tools** for either character. Choose one item or **Add optional missing tools** for the seven extra tools. Each adds one unequipped copy if missing. The normal bulk action skips them. The Candy Cane Lure remains an individual choice. These items occur in additional saves that may have been modified. Their gameplay effects remain unverified.

Open **Extra tools and carried bags → Tools and shared access**. Choose Lucia, Jason or both. Select a Slim Jim, Snap Gun, Cut-Off Tool or Dye Pack Jammer, or choose **Select missing tools**. Leave **Include missing shared access** checked to include the saved access records. Clear it for inventory only. **Add selected tools** stages the selection for review. The jammer uses its existing shop offer. Individual access switches on the other three leave carried tools in place.

In **Extra tools**, use **Unlock shared access** to change the Key Cloner flag alone. **Give Lucia**, **Give Jason** and **Give both** stage shared access and only the missing tools for those characters. Use the individual tool controls for a physical copy alone. Turning access off leaves the tools in place. Review pending changes before applying.

Choose a character to add missing physical tools or fishing lures. New items are unequipped. A tool you already have stays as it is. Catch totals and discovery remain independent. The optional Candy Cane Lure follows the catalogue template and still needs in-game confirmation. Bulk actions leave it out.

Use the pocket controls for Gold Doubloon and Meteorite to set a positive quantity for Jason, Lucia or both. An empty pocket displays zero. Adding a first piece creates an inventory entry. The game’s maximum is unknown. A pocket edit leaves discovery, sale and award history unchanged. Use Collections for actual pickup locations.

In **Pocket supplies**, enter a quantity from 1 to the listed cap for Lucia or Jason. Zero means the item has no pocket row. **Refill pocket supplies** previews nine supplies for one or both characters and keeps existing higher amounts. Expand the experimental group to enter five additional types manually. Review the changes before applying. Pocket edits leave history and trunk items alone.

Check the extra tools for the Relay Box, Parachute Backpack and fishing lures. Follow the link to Fishing to edit saved catches by lure.

Physical possession is checked separately from acquisition. Extra tools and carried items are shown outside the 12 objectives. An empty holder does not count as a bag.

Bulk acquisition previews the total across all 12 flags, including pending edits. Select Match stored count to stage that number with the acquisition changes. Empty filters return to All after Apply. Each tool shows its own measure, such as crates opened or locks cut.

Choose **Bulk acquisition** for all 12 tools, your current filter or a selection. Compare saved progress with the pending total. Choose **Match stored count** separately if you want to align the counter. Apply once. Acquisition leaves inventory and usage untouched.

Compare Lucia and Jason’s physical inventory rows for eight tools. The other four have no verified inventory pairing. Edit Slim Jim uses and vehicles stolen independently. The three time fields preserve raw integers because their unit is unknown.

Inspect the **Acquired** flag for each tool, including binoculars, flashlight, duffel bag, headphones, pry bar, masks, metal detector, Slim Jim, snap gun, cut-off tool, key cloner and dye pack jammer. Changing this flag updates progress only. Check Inventory separately if a tool is absent in play.

## Collections

In Collections → Exploration → Luxury Watches, open Watch world records. The 13 sites come from 38 saved observations. Use a nearby landmark and coordinates to identify the site. Recording a site copies its observed expiration data. Clearing a site removes the associated record. Neither action changes inventory. Respawn timing and in-game effects remain unverified.

Under **Exploration → Collection rewards**, add a missing Wasteland Off-Road Voucher to Lucia independently of the document selection. This restores the physical item only. It leaves balances and award history unchanged. Shop redemption still needs in-game confirmation.

In **Exploration → Optional pocket collection**, filter 45 items by group and choose Lucia, Jason or both for missing items. Add one of each missing item or adjust individual quantities up to the displayed limit. Story items require individual selection. Adding a pocket copy leaves objectives, map pickups and reward history unchanged. The example may have been modified.

Restore **Rosebud’s Crystal** to Jason or **Motel Painkillers** to Lucia as individual pocket items. Check the owner and existing award history before applying. Adding an item leaves the related mission and its world pickup unchanged.

Open **Treasure site availability** under Kenton’s treasures. Change one location or all five shipwrecks and both dive sites. The metal detector range upgrade has its own checkbox. Your pickup records, charter progress and cash remain unchanged.

Restore the Wyman Tow Service Card in shared documents or the Old Dossier in Lucia’s pocket. You can add both missing items together. The editor keeps award history separate and leaves the towing service, vehicle restorations and story progress unchanged.

Review radio records independently of the music mix locations. The Vault has its own station unlock. The editor uses track flags already present in the save. Changing those flags leaves collectible progress alone.

Open **Collections → Kenton Treasures → N.S. del Ocio** to inspect four pickups, see their UTC times and preview a change to the doubloon total. Pick a recorded amount and use the global **Apply changes**. Zero clears that pickup and its time. New pickups use the save time. In Exploration the bulk dialog now starts on the action for the group you opened.

Choose a team or category and open its bulk review. Use the current filters, the whole group, the entire tab or hand-picked records. Cards can be marked found or given to Jason or Lucia. Existing holders, stacks and sold cards are preserved. Review any linked rewards on Apply.

Card history, inventory and world pickup evidence are separate. A missing pickup record does not prove a card is still on the map. Scan review skips unverified pairings and records without a usable save time.

### Cards

**One card** — Choose the edition under Collections → Collectible Cards. Mark **Found** or choose Jason or Lucia. Apply checks the pickup for that edition only. Clearing Found does not restore a world object. Use Undo to reverse the whole edit.

**Several or all** — Open **Bulk card progress**. Choose **Pick records** for a hand-picked list, **Current group and filters** for the visible selection or **Entire tab** for all 480. Select **Give unheld cards to Jason** or **Give unheld cards to Lucia** to grant inventory. Existing holders, stacks and sold history are preserved. **Mark cards found** only records progress and pickups.

**Repair an older save** — Choose **Record pickups for found cards**. This checks missing pickups without granting inventory or discovering new cards. Review changes and skips, select **Add to changes**, then use **Apply changes**. Review any linked rewards before confirming.

Of 480 editions, 467 use linked world records and 13 use pickup counts. A positive count is preserved. These are save records, not a guarantee of in-game disappearance. The [Hotfix booklet](https://borderlands.be/card-booklets/index.html?region=hotfix) lists 12 locations still awaiting console confirmation.

[Grant preview](docs/card-grant.png) · [Hand-picked editions](docs/card-selection.png) · [Repair preview](docs/card-repair.png)

Open a team and expand its cards. **Found** records discovery. **Inbox J** and **Inbox L** move the card into Jason’s or Lucia’s inventory. **Sold** retains discovery and removes the held card without paying cash. Clearing Found removes the card and its collection history. Check the character and set total after Apply.

World pickups have separate evidence. A card can be held while a location is still available. Open the map for a specific card, compare alternate sites and their confidence, and hide completed stops when making a route. Respawn behaviour is unresolved. The team counter alone cannot fill a collection. Finding all 24 Flamingos cards can offer the Bubblegum filter.

### Scans and exploration

- **WAiNK Locations** records scans with a UTC date and time. Check the site name and pairing status before changing a scan.
- **Ahol Street Art** and **1010 Murals** expose collection history. A candidate group can still lack an exact object pairing. Clearing a history record removes its timestamp. Inventory, map state and checklist totals have separate records.
- **Exploration** covers magazines, books and comics, book swaps, luxury watches, magazine styles, flamingos, Wyman’s cars, meditation and discoverable places. **Discover all** affects the selected place category. Activities at those locations have their own results.
- **Luxury watches** use save time for a pickup. Review linked clothing and rewards at 10 and 20 watches. Clearing the pickup leaves owned items intact. Destroying the 50th flamingo can offer the Inflatable Flamingo spawn cheat.
- **Kenton Treasures** groups finds by wreck or dive site. Compare each saved history entry with the set count. Check inferred locations against the game before relying on an exact pin.

## Activities

Use Top Fun to find differences between a route result and saved finish or par records. The catalogue pairs 14 named launch hubs with route letters A, B and C. All 43 saves had all or none of the milestones. An isolated flight is still needed to verify the individual pairings in game. Editing Stats preserves the milestone history.

Past attempts include DNF and Failed. These can coexist with gold. Matching milestones preserves the attempts.

Racing identifies 39 course qualifiers and separates three Gellhorn result pools. Two pool entries lack a verified Stats course. Shooting ranges compare all 42 tiers with their own saved milestones. Match adds missing milestones up to the saved medal for an existing, verified pool. Apply a changed medal first. Existing results, scores, attempts and unrelated courses are preserved. No new pool is created.

Open **Race access** under Racing or Race Challenges. The panels list six series and fourteen challenge or trial flags. Select any entry individually or stage the missing standard flags in that panel. The two bulk actions cover 14 flags in total. The six other entries may depend on story progress. Changing access leaves times, scores, medals and rewards untouched. Check the event in game after reloading.

In **Stunts → Stunt jumps**, unlock either Sanchez Berserker Rush livery or both. Completing the last of 130 jumps also offers the missing liveries in the preview. Choose which colours to include before applying. This changes availability only. It leaves cash, motorcycles and award history untouched.

In Shooting Ranges, add a missing Griffin or Rodgers Ranch waiver, or both missing documents at once. These actions leave your times, medals, scores and gym membership count alone. Reload in game to check the desk prompt.

Go to **Activities → Games** and choose a cabinet to jump straight to its controls. **Unlock all games** stages access to all four cabinets. With a search active, **Unlock visible games** targets the matching games. Existing access and pending changes are skipped. Apply once to write the changes. Scores, completion, play time and checklist credit stay independent.

Open Auto-set in Race Challenges, Shooting Ranges, Stunts or Top Fun Drones. Choose the current filters, the entire activity or individual results. Review proposed values and skips, then stage the changes. Better results and pending edits are preserved. Review rewards separately when applying.

Select one of 41 courses to see its five counters together. The venue has separate totals. [See the controls](docs/tour.md#edit-a-single-race).

### Sports

| Activity | Where to look |
|---|---|
| Mini golf | Select Frontier Adventure Golf or King Gator. Inspect the holes, completion, wins, losses, play time, par results and holes in one. Review nine-hole and eighteen-hole records individually. |
| Golf challenges | Select Dino, Leaf Links or Mount Hailes. Check each challenge and the full result. |
| Basketball | Work through individual hoops, area totals and shot history together. Found and Scored can differ. The progress reading follows Scored. |
| Pool | Select an opponent, check the overall results and inspect individual tables. Venue, opponent and table totals have different scopes. |
| Gyms and sports gear | Review memberships, individual exercise records and the available equipment history. |
| Fishing and hunting | Check species caught and target decks in the overview. Continue in Animals for species data and Contacts for Bret’s sales. |

### Racing

Choose Hit ’n’ Run VC, Animal Crackers, Gellhorn International Raceway, Boone Speedway, Ambrosia Raceway Park or Thrillbilly Mud Club. Check unique entries, unique wins, starts, wins, cash and losses. Individual races expose entered, completed, won, lost and prize values. A saved unique total can exceed the venue limit. Keep unassigned individual results separate. In the example save the menus cover 40 races while 41 individual rows have wins.

### Race challenges

Race Challenges now show the saved map result beside Progress. Editing a best score or time updates its existing map record. Use **Sync map to Progress** to repair an older mismatch without changing Progress or the medal. Select **Apply changes** to commit the staged repair. If no map record can be verified, only Progress is updated.

Open one of the 13 events. Choose its medal and enter the supported best time or score. Review **Coal Roll** for the six Mud Club events and **Red Headlights** for the remaining seven. Inspect the reward flag after Apply. For a compatible car, look under Front Tint → Red LEDs.

### Shooting ranges

1. Choose **Rodgers** or **Griffin** and select a course. Each has six courses. Rodgers includes Beginner, Intermediate, Advanced and Master. Griffin has three tiers.
2. Check course access separately from the medal. Open **Stats for** and select a difficulty. Inspect scores or times, completion and cancellation counts, shots, hits, accuracy, bullseyes and the Master trophy where present. Villa measures remaining time.
3. **Auto-set values** stages example results for the displayed courses. Filter first to constrain the selection. Inspect skipped tiers and adjust the staged values before applying. These are example results, not measured play.
4. Review the range counter and award for the intended character. An award record alone cannot equip a weapon. Gold contributes three medal credits, so 42 gold results can show 72 credits at Rodgers and 54 at Griffin.

### Games

Inspect Tenebrae Lux, Street Trash III Dezombifier, Time Jackers Rewind and Bang for Your Buck separately. Compare access, started, completion and play time with the game-specific script fields, levels and score history. Check the saved best-score indicators before editing a run. Their selection rule is unverified.

### Stunts

Choose **Stunt Jumps**, **Under the Bridge**, **Knife Flights** or **BASE Jumps**. Edit the reported flags and supported run details for that location. Discovery, jumping and beating the challenge are separate steps. Check attempts, flips, rolls, distance, speed, airtime and height where offered. Compare BASE best time with the displayed par. A raw run value has unverified units and does not change the BASE timer.

**Auto-set values** works one location at a time. Review pending edits outside the current filter and any offered reward before Apply.

### Top Fun Drones

For payment offers, open **Contacts → Bank payees and payment flags**. Each of the 14 locations has an offer and a paid flag. Use **Edit fee-paid flags in Top Fun Drones** to change the payment in Activities. Contacts shows the saved and pending payment state. You can include Top Fun as a payee once for all offers. The separate **Top Fun 001** entry has three choices because its two award rules each clear the opposite flag. Its location is unknown. The offer records have game definitions, but their effect has yet to be verified on console.

Choose a venue and route. Check attempts, best time and result. Beating par includes a finish. Venue discovery, fee paid, counters, overall results and map flags are separate. Changing the fee flag leaves the wallet unchanged.

## Contacts

In Contacts, open Saved messages. Search for text or choose Editable statuses. Only a unique saved ID with multiple recorded states gets a selector. The reference save has 204 such records out of 1,894. Technical codes are optional. The effect of each status on gameplay needs confirmation. No chat or message is added.

Open phone settings to choose a recent chat for Jason or Lucia. The list includes conversations found on that save and previously observed for that character. Switching the pointer leaves message history alone. Preview how many flags a layout will turn on or off before using it.

Restore missing phone items for the chosen character. Lucia’s home background can be absent early in the story. Restoring a ringtone or background does not select it or change the SIM.

Choose Jason or Lucia to change the active ringtone, theme or individual app flags. The flag numbers identify saved bits. Their app names are still unknown. Review the proposed changes before applying a preset. Changing a phone setting leaves owned items and Nate’s phone alone.

Open **Bank payees and payment flags** to add missing recipients or edit individual offers. **Enabled** and **Paid** are independent. Enabling an offer also selects its missing recipients unless you clear the linked-payees option. Review the selected names before applying. A payment flag changes neither your balance nor your bank ledger.

Use **Phone cases** to add missing designs to each character’s inventory. Prices are for reference and no money is spent. One file contains all 22 designs for Lucia. Only the default was observed for Jason. The other 21 Jason designs follow the catalogue. Adding one does not select it as the active design.

Search **Social feed** for caption text and change read history for Lucia or Jason. A shared post can stay unread on one phone. Check the filtered list before applying a group change. The editor keeps event clues separate and never creates posts or changes delivery.

The phone directory shows which phones receive a contact. Add missing contacts or restore removed assignments individually or together. Raina targets Nate only. Adding a name does not complete a mission or guarantee a call. Search published news by headline and change read flags for one or more articles. Future stories remain unpublished.

Randy Kozlov’s export list and Tyrone Russo’s Kitty Litter task now show saved progress alongside their independent counters. On Bret Vogel’s card, choose **View hunting totals** to edit Species sold in Animals. **View Bret Vogel** takes you back to the same draft.

Use Jump to contact to reach one of ten illustrated cards. Compare Bret’s personal and overall target-deck counts or check Raul’s separate sales history. Auto-set can raise supported counters to a minimum. Review skipped records, pending edits and totals before applying.

The ten progress contacts are Bret Vogel, Brian Heder, Donnie Carter, Dunk Porter, Kenton Rees, Moses Watkins, Pete Wozniak, Randy Kozlov, Tyrone Russo and Yasmani Cabrera. Select a contact to inspect the available activity counts, earnings and special results. Bret separates target decks, species, animals sold and cash. Brian separates jobs and drop-off cash. Phone records belong to a different system. Randy’s export completion and Tyrone’s shutdown remain unverified.

## Gangs

Choose **Gangs → Find loot** to search all nine groups and the bonus hideout by item, location or gang. Filter by kind or saved status. **Not taken** includes only recorded untaken items. Choose **All** for locations without records. Select an item to open its checkbox or the corresponding hideout. Pending edits are shown separately.

Jump to hideouts using a photo or map thumbnail. Edit hideouts in bulk lets you select the current filter, one gang, all gangs or individual locations. Setting a discovery flag changes Stats only. Taking identified loot updates linked tasks and counters. Clearing an eligible location also changes completion progress. Review the skips and any linked rewards before applying.

Choose **Kingfishers**, **Kolt & Associates**, **M7**, **La Polilla Negra**, **Final Chapter**, **San4San**, **PTT Youngin$**, **Guardia Brothers** or **Other criminals**. Review encounters, kills and goods stolen alongside the hideouts.

**Cleared** sets all listed loot for a hideout. Unchecking resets linked pickups. Use individual **Taken** controls for partial results. A safe can be open with its contents left inside. Two safes sharing one flag contribute one increment. Edits update matched tasks and counts. Check the linked reward review for weapons, watches and vehicles. A vehicle needs an empty indoor garage space. Collection history alone cannot prove current possession.

## Robberies

Choose a branch from the location picker on any of the eleven Robberies tabs. For twelve additional venues open **Convenience → Other saved robbery categories → Extra branches**. Search by name and edit the recorded visits or robberies. Compare opens the changed counter directly.

Choose a business category and open Edit robbery locations in bulk. Review one flag or set a minimum robbery or visit count. Use current filters, a category, all categories or hand-picked locations. Check the preview for missing records and pending edits. To create missing records, choose Check and enable Add verified missing location records. The preview labels each addition. Location flags and category counters are independent.

Pick Convenience Stores, Liquor Stores, Fast Food Joints, Jewelry Stores, Pawn Shops, ATMs, Payday Loans, Fleeca Banks, ShoreFront Banks, Lombanks or Independent Banks. ATMs expose counters for marked bills and total robberies. For other types, filter to the business. Inspect **Hit**, **Fully hit**, visit or robbery counts and each available register, safe or vault. A location can lack a full-hit flag. In detailed loot records, clear Taken and apply before changing a taken key. A key alone does not grant inventory.

## Challenges

Choose **Find an objective by name** or use a numbered shortcut in Challenges. Green segments show saved completions and teal segments show pending completions. A tracker edit alone leaves the objective incomplete. Read the separate saved Stats value below each supported tracker before editing.

Start with the numbered objectives. Choose Review completions to preview the current filters, a whole category, all eight categories or a selection. The preview shows which counters will increase, which trackers completion clears and which objectives are skipped. Apply changes offers eligible rewards. Use Counters & rewards to edit the saved counts separately.

Browse Combat, Criminal, Exploration, Fitness, Shopping, Sports, Survival and Vehicle. **Complete** updates supported progress and counters. Completed records have no supported reset. A standalone counter edit leaves the challenge history unchanged. Review linked rewards when offered. The example save has 80 completed challenges while the checklist requires 70.

## Story recap

Story Recap offers 1,489 world event unlocks observed across 43 snapshots. Filter by type, search and presence. Review the visible page before bulk changes. Entries without verified names use numbered labels. Membership can affect which events appear and does not complete a mission or reset an encounter timer.

Story Recap shows the source type for 113 of 115 grouped completion IDs and 130 of 143 branch members. Combine the record type and result filters. A group can contain several types. Unmapped records remain visible. Editing a result does not replay a mission or restore earlier world conditions.

In Story Recap open Active content flags to review or edit one tag at a time. The 437 named flags come from saved membership and verified name lookups. Of these, 21 also have direct TagId references in the typed game resources. A chapter or safehouse flag alone does not reconstruct the associated missions, move the player or restore dependent records.

Story Recap shows the 18 people identified in persistent death records. Search or filter, mark or clear matching records, then use Apply changes. The early test save had none and the 999% reference had 17. These records are independent of mission flags. Clearing an entry has no verified effect on character revival or quest availability.

Story Recap shows repair, flow and interaction evidence for six tasks. The house can be complete while the punching bag is unfinished. Advanced schedule edits replace an existing Jason and Lucia pair with a recorded pair from Chapter 2, 4 or 5. This changes their schedules only. Mission progress and safehouse access are separate. Check in-game behaviour on a spare copy. The early single-character layout stays intact.

Open **Chapter 1 · Jason’s house** to review six repair markers. If the save records a single colour, choose another, then use Apply changes. This leaves mission completion, access and housing unchanged. A missing or ambiguous choice stays visible without creating new progress.

Review Mo and Randy tiers and individual story unlocks separately. The observed values are 0 and 6. Changing one record leaves the other tiers, award history and mission results alone. Keep a backup before trying a different story state.

Review the story trigger beside each Help topic before changing its saved value. For example, Vehicle management shares a record with Mo tier 1, and the Key Cloner Help topic shares a record with Randy tier 3. Use Equipment to give someone a Key Cloner. A Help change can affect progression.

Expand **Heist preparation** while the bank board is active. After Hidden Charges, increase one or two recorded towers up to three. Add missing intel from Monty when The Missing Link is recorded and the board permits it. Preview either change or both before applying. This leaves mission completion and the airport board untouched. The eligible case was tested on a simulated active board and still needs in-game confirmation.

Review encounter cooldowns by family, variation and category. Reset only the timers you intend to change. Check permanent records and switch scenes separately. Engagement history and group cooldowns remain intact. Clearing a timer cannot guarantee another encounter or a second reward.

Expand the Help panel to compare 11 stored values covering 30 topic references. Pick rows before copying the early or 999% profile, or set one value from 0 to 255. Inspect the preview. These records may affect other gameplay and cannot restore a chapter by themselves.

Search for a detail from a mission, then expand the replay description to read it. Descriptions stay closed until you choose one. In **Compare story branches**, a description explains the possible event. Check the completion column for evidence from the current save.

Mission alternatives share a title. **From stats** shows missions inferred from a positive medal where a completion record is missing. **Likely complete** is an inference, especially on edited saves. Expand a title to see the individual results. Changing a medal does not trigger a mission or change your chapter.

Choose **Story Recap → Story state & events → Heist preparation** to see both heists, Hidden Charges tower progress and Monty’s intel. Use the chapter picker to jump to a title in the current filter. Compare opens the changed time, medal code or first changed challenge bit.

Open **Story Recap → Story state & events** to check the saved chapter tags, last title, story completion records and script activity. Expand an available event, read what it changes and stage it for Apply. The 1010 x Grotti Collab action marks Lucia’s existing post as read. It does not award the car or garage. No Paws Clause and Raul’s call are experimental and require explicit opt-in. Bad Driver shows status only.

Expand a title to inspect its saved results. Choose a chapter, use the current filters or pick individual results. Review proposed best times, medal codes or challenge bits before applying. These edits affect replay results. They do not rewind the story, select alternate choices or change a safehouse.

Select the Prologue, Chapters 1–5 or Unassigned. Expand a title to distinguish separate tasks and completion records. Inspect best time, medal code and challenge bits 7 through 0 where supported. Editing an existing result leaves story progression unchanged. A withdrawn or unoffered row is different from a failed mission.

## Cheats

Expand **Optional saved cheat flags** under Player to change Lowline, Mamba GT or either Ultra Force flag. The regular bulk action skips these four records. Their in-game effects and activation sequences remain unverified.

Open **Cheats → Player → Additional switches** for Super Jump. Review the listed requirement, saved tracker status, stored score and current drawbridge jumps. Expand the effect to copy the button sequence. This switch stays outside the 61 menu unlocks. Its in-game availability remains unverified.

Choose Unlock cheats in bulk to review the current filter, one category, all 61 menu entries or selected cheats. Already unlocked entries and pending edits are skipped. Tracker results, the shared access switch and additional switches remain separate. Use Show sequences to see the button combinations.

Choose Player, Combat, Spawn Vehicle, Environment or Screen Filter. Review each combination and effect before changing the saved unlock flag. A flag does not show whether a cheat was used. Story access can affect menu availability. Check the game’s warning before activating a cheat.

## Verify an edit

Keep an original and an export. Open the export as a fresh session. Compare the edited row, its owner and related records against the original. For a variant, verify discovery, possession and the active kit independently. For a garage move, check the source and destination. For a body change, check the active appearance and saved outfits. Report the editor version, area, expected result and observed result without publishing private identifiers.

## Card map modes

Choose Cards on the map. Collection shows which cards the save marks found. World pickups checks individual locations, including alternate sites. Filter by recorded pickups, sites with no matching record or sites without a known link. A missing record doesn’t guarantee the card is there.

A world stop in a downloaded checklist carries `[site]`. The location line describes the research run. The separate “World pickup in this save” line reports evidence from the open save. Two sites for the same card can have different results.

## Transfer one card pickup from matching captures

Open the save from immediately before you picked up a card. In **Collections → Collectible Cards**, expand **Transfer a matched world pickup**. Select the decrypted save made just after the pickup. Check the card name and number of preserved records, then choose **Stage world pickup** and **Apply changes**. Undo restores the previous working copy.

This copies one measured world pickup and its captured expiration when present. Your inventory, card flags and game clock stay as they were. A second pickup, unrelated persistence changes or an unknown card link will stop the transfer. If the saves differ too much, make a closer before-and-after pair.

## Garage service and rim settings

Open **Garage catalogue availability** to change a listing while keeping its parking spaces and cars as they are. Search by location or filter by ownership. **List matching** and **Clear matching listings** skip Ocean Beach and Big Pine unless you include non-vanilla garages. Apply ownership changes for the same property separately. Story restrictions may still affect the real estate site.

Change vehicle registration and standard tracker removal availability from Garage. Registration includes its fee entry. You can also record the associated awards for both characters. These choices leave existing cars, their trackers, account balances and the advanced tracker mission untouched.

Open a vehicle in **Garage → Garage & service**. Fuel and dirt appear above the vehicle details. Enter a percentage from 0 to 100 with up to two decimals, or choose Refuel or Clean. Use one method per reading. An absent reading stays absent. Setting the repair price to zero leaves actual damage unchanged.

**Wheels & tyres** distinguishes a saved stock rim setting from an empty component slot. A different scale replaces the setting for that axle. The tracker label explains when impound status or mismatched records prevent removal. Safehouse parking removal is experimental.

## Vehicle discovery

Discover Airport Bus, Bus, Dashound, Rental Bus, Seacab and Stanley Furrow individually or in bulk. Open a skip reason to see exactly which vehicles it covers. Driven has its own action. Neither action puts a vehicle in your garage.

## Progression review

In Progression review, open the advanced saved unlock list. For 2,045 exact catalogue identities, observed values and counts show how that item appeared across 43 snapshots, including modified saves. A click fills the input. You can still type a different byte. Missing entries are excluded. Observed values do not guarantee an effect.

Open **Advanced reward flags** for the Morgan standard kit, advanced tracker removal fee, ’55 Stanier availability and Daisy Stanier visibility. The Kenton charter shares a saved value with Treasure hunting Help and requires separate selection. Avoid staging both edits together. None of these controls adds a car, fits a weapon part, pays out cash or completes a mission.

Under **Progression review → Linked shop offers**, choose a group to review the individual items it affects. You can select one wearer’s hunting outfit and its five garments, day-one appearance offers, the signature haircut, the Dye Pack Jammer, the Bathrobe, Lucia’s chapter 3 wardrobe entry or the Venturas BLVD Pro Racer livery and Elegy visibility. The Elegy change only reveals its preset. It leaves garage ownership and vehicle discovery untouched.

Choose **Shop unlocks** for cosmetics, grooming and vehicle modifications. Search for a name and select individual rows or **Unlock visible**. Clear the filters first to include every supported row. Check the selection across tabs, choose **Add to changes**, then **Apply changes**. The editor sets the saved availability flags. It leaves inventory, fitted parts, award history and story progress alone. A location can still have its own access requirements.

Open **Challenges → Profile & action awards**, **Cheats → Review cheat requirements**, **Collections → Explore collection groups** or **Story Recap → Compare story branches**. These shortcuts open the same review on the relevant tab. Filters change the visible list. Selections stay across tabs until you clear them or close the review. Expand **Review selection across tabs** to remove individual picks. **Add to changes** stages the selection. Use the main **Apply changes** button and review the export.

### Awards and cheats

- **Profile awards** shows 54 local records grouped by their internal achievement categories. Select an incomplete entry or select all visible entries. The editor cannot award PSN trophies.
- **Action awards** shows 16 records. When an incomplete record contains one recognised score, type a new value. The editor preserves the completion flag and linked rewards. A dash means the save has no supported score there.
- **Cheats** separates the target, tracker score, gameplay counter and menu flag. Check any of the 62 switches to unlock it or uncheck it to lock it. **Unlock visible** and **Lock visible** affect the current filter. **Clear selection** discards your choices before staging. The Saved menu column shows the original state. Select Super Jump here or use Player → Additional switches. Both edit the same saved flag without changing the drawbridge jump count. Use the status filter to find completed trackers with locked flags.
- **Auto-set counters** offers a suggested value that preserves higher progress. Change it before staging. For a shared 25 and 50 target, 25 qualifies for the first flag and 50 qualifies for both. Select **Include linked menu unlocks** to preview eligible flags. Stored tracker scores remain separate. Time counters use milliseconds.

### Collections and unlocks

**Collections** compares found records with the catalogue across 56 categories. Missing matches can indicate that the game stores progress elsewhere. Choose **Review records** to see individual entries. Pick one discovery or use **Select missing** to fill gaps. Already found, sold and returned entries keep their history. Choose **Add to changes**, then use the global **Apply changes** button. Select **Review team** to repair pickups, mark found or give missing cards to either character. Review skips for existing stacks and sold cards. Under **Collections → Exploration**, the four additional groups expose 43 discoveries individually or in bulk. Clearing a discovery also clears its recorded time.

**Unlocks** groups 28,028 definitions by family. Choose **Inspect** to see unique matching records in this save. **Advanced states** edits a complete byte from 0 to 255. Individual bits differ by family. Use a known state for the same item and apply the edits separately. Presence, price linkage and ownership are distinct.

### Story

**Story** shows 143 relationships across 104 groups. Search by mission name or compare related entries directly from an expanded mission. A record can be story, optional or both. Statistics and paired tables can connect two events without establishing a choice. This view does not change the chapter or trigger missions.
