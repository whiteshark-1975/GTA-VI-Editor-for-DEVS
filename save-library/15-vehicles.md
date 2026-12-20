# 15 — Vehicles (base + standouts)

## Garage search and repair cost

Garage & service searches the current vehicle's named and developer controls. Results link to the original input and show the applied value. Tyres and tires, livery and vinyl, window and glass are search aliases. The location, stored vehicle, garage preset and compendium discovery are separate records. The tracker removal control appears in the vehicle editor when the vehicle supports it.

The repair price uses the inventory vehicle row's RepairCosts integer column. Require a linked record and a verified integer array. Accept whole dollars 1–100,000 or zero to clear the price. Values outside that range have no verified price meaning. This edit does not repair damage or move money. Use either the price control or its underlying developer column in one edit. Apply workshop operations separately for that vehicle.

## Dre’Quan’s Widebody Dubsta · 20 December 2026

The editor adds a new vehicle with model `462fe277`, preset `25520c8f`, build checksum `3a8ddbc6` and an eight-byte plate containing three spaces followed by SNOOP. Verify the registration child, absence of the tracker, destination, preset and original vehicles after export. An existing matching preset or matching build prevents another addition. A standard Dubsta can coexist with the mission build.

Use an owned, uniquely identified indoor garage with an empty space. Two additional layouts qualify after checking capacity and occupancy. Port Gellhorn Station (`6b73f22b`) has index 0 and Billionaire Penthouse (`01c675fb`) has indices 0–2. Preserve all occupants. A reservation, outdoor space or planned property unlock does not qualify. The editor also records base discovery if absent and sets an existing false Boolean `ownednow / dubsta_base_spec` for Story. Discovery alone cannot establish ownership.

Export and Undo passed for the station, two free penthouse spaces and a standard garage. Persistence at each special property still needs individual console checks. See [the verified writer](../app/garage_dubsta.py).

## Vinyl unlock candidates · 17 December 2026

These vehicle mod IDs use the unlock lists, independent of discovery. Match each ID in the section's `c17a88eb` array with the same position in `d681b464`. Positions vary. The test sets each listed source state to 15 and preserves states 14 and 15. The test save and standalone repair matched byte for byte. Shop availability and display labels await in-game verification.

| Catalog description | Unlock ID | Section | Source state |
|---|---|---|---:|
| Off-road Tread 003 · likely [Dirt Track](https://tposegaming.com/gta-6-liveries/), ’95 Bison 900 Twin Stripe colour 17/18 | 3c01fc05 | 7f587594 | 13 |
| Fracture Camo 001 · possible [Fractured](https://gta6-special-car-finder.deed.page/modshop.html?car=bravado-bison) wrap | 1d860200 | 6df5d2cf | 13 |
| Carbon RS construction puzzle · likely [Live Fast, Drive Faster!](https://leonidatake.com/secrets/smokescreen-carbon-rs-port-gellhorn-scoop/) | 01588dbd | 7f587594 | 9 |
| ’79 Youga XL · [Death Metal](https://vice.city/vehicles/bravado-79-youga-xl/), catalog part 2fbc736c | 645305ce | 6df5d2cf | 9 |
| Manchez bridge jump · likely [MyWays Fanatic](https://vice.city/vehicles/maibatsu-manchez/) | adbd45ed | 6df5d2cf | 9 |
| ’72 Deviant · [All-Stars](https://vice.city/vehicles/schyster-72-deviant/), catalog part aa830795 | f043d880 | 7f587594 | 9 |

The two named catalog parts match both ITEMS and NAMES in garagemods.py. The remaining four display names are research leads. Tagged Bike is a separate Carbon RS part (dee2d043, hanging tree).

Across 48 distinct historical saves, Off-road Tread appeared once at 15. The other five had no example at 15. Fourteen other liveries appeared at 9 in earlier saves and 15 in the 480-card release. This comparison alone cannot establish that every state 9 item is obtainable.

## DiscoverableMemory

Use the [discovery key table](sections/vehicles/discovery-keys.tsv) for Progress. The older base vehicle reference and the garage labels below include model IDs. The Rental Bus, Transgressor, Streamer, Furrow and CB69 use separate discovery keys.

| Pool | Type | Checklist | Catalog |
|------|-----:|-----------|---------|
| Base models | 3 | 200 | `generated/ref-base-vehicles.json` (~286) |
| Standouts / uniques | 3 (same type) | extra | [281 preset pairings](generated/standout-pairings.tsv) |

Prose: `notes/reference/base-vehicles.md`, `unique-vehicles.md`

Nine base models took their label from the garage catalogue text. `865b7f60` is the Taxi on the Transport Vehicles page. `d7855a4d` (`bus2_dmg`) stays unnamed. Writing it into the vehicle compendium shows no new vehicle.

| Hash | Name |
|------|------|
| `8316534f` | Streamer 216-C |
| `0bee388d` | B3000 Excavator |
| `375e35b9` | Furrow TC 2350 |
| `8332a49a` | L35P |
| `a9cd7aa5` | Boomazoom |
| `be819c63` | Rental Bus |
| `2a54c47d` | SuperVolito |
| `12516aec` | Swamp Blaster |
| `59b35f0c` | '67 Transgressor |
| `865b7f60` | Taxi |

### Standouts and Wyman's collection

The 25 Standout groups contain 281 verified preset keys. The pairing catalog records the evidence for each display name. Typhoon Squalo (`1139bfbd`) is verified by elimination within the Squalo model. The other 280 names have supporting game labels, garage presets, restoration reward matches or edition data.

The 16 December SARC0001 session 192958 contains all 281 discovered Standout keys. Exactly three presets use the Squalo model. The game text in core/0898 contains three corresponding Progress names.

| Discovery ID | Display name | Progress label suffix | Evidence |
|---|---|---|---|
| `6a8f503d` | Shining Sea Squalo | PATRIOT_08 | Game label and Port Gellhorn preset |
| `c9ff270b` | Street Art Squalo | CANVAS_09 | Game label and Key Lento preset |
| `1139bfbd` | Typhoon Squalo | HIGHLIFE_13 | Remaining Squalo, Ultimate Edition reward |

`vehiclepreset_squalo_char_jason_scuba_se_boat_preset1` hashes to `1139bfbd`. The text key `23932f7a` supplies the name and `caf93719` describes a tropical Squalo. These text IDs are separate from discovery. The name follows by elimination within this model, without a direct text-to-preset link. Across all models there are 286 numbered text labels for 281 catalog entries. None of the five extra labels is a Squalo.

Five vehicles appear in both Standouts and Wyman's Classic Car Collection. The following keys are for discovery and driving only.

| Standout | Preset key | Collection model |
|---|---|---|
| Axanthic Transgressor | `0e5cef56` | transgressor |
| Endurance Mamba GT | `a6dcc57b` | mamba |
| Revival Kit Car | `ba742ef3` | kitcar |
| Survivor Riata | `4a48c34c` | riata |
| Born Free Deviant | `1655a778` | deviant |

Read Collected from `collectibles2.WYMAN`. The two views share the same Driven field. Leave Wyman's collectible entries, shell records and mission chain untouched. Typhoon Squalo belongs to Ultra-Luxe only.

### Critical hash rule

```text
standout_hash = joaat("vehiclepreset_" + preset_id)
```

Hashing bare `preset_id` does **not** tick the standout.

Flags: often **`3`** driven/examined; **`1`** seen.

## Garage / inventory

| Resource | Role |
|----------|------|
| `generated/garage-modules-index.json` | **16** garage* modules (read/apply flags) |
| `generated/garage-catalog.json` | Live garage read (vehicles, spots, trunks, plates, …) |
| `generated/garagetracker-catalog.json` | Tracker repair (experimental) |
| Engine | `garage.py` + stock/paint/mods/police/trunks/plates |

Compendium section often `dbf71c51` (`vehicles_compendium`).

Wyman classic cars: **never** mark via explore fill (`notes/send-explore-editor` neverTouch keys).

## Data

- `data/vehicles.json` — locations / how-to for the webgame UI
- Agent vehicle card rules: `AGENT-RULES.md`

## Review one vehicle before applying

Open the vehicle and choose Changes to inspect the pending edits for its record. The panel groups edits by the vehicle's saved identifier, so matching models and similar plates stay separate. Select an entry to jump back to its control, including a folded developer field. Restore replays that field's saved value through its normal control.

The count on the Changes tab is for one vehicle. Apply changes commits the complete workspace draft, including edits elsewhere. The panel reports how many other edits are waiting. Parking assignments still follow the verified same-garage rules.
