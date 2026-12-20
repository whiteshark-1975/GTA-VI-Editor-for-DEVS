# 21 — Gym, Professional, love, news

## Character controls and the Stats section

### Training sessions

For each player, ScriptCharacterPhysique (46f14889) stores Strength sessions (9e5680ec) and Cardio sessions (62d12a89). These are counts from 0 to 2, separate from the displayed level. Focus and Weight have no corresponding controls. A level change resets its meter. An explicit session value in the same edit takes precedence after that reset. At maximum level the stored count remains editable.

Verify one physique section, one Stats section, unique records and agreement with the player's currentlevel stat before writing. Missing meters, mismatched levels and counts outside the verified range remain visible where available without generating new records.

The [linked field list](sections/characters/character-fields.tsv) identifies 38 linked Stats records on the shared example. A linked control edits several related values through the character writer. Twelve linked history values also have direct controls. This leaves 26 linked-only records.

* Each capacity updates points and rank alongside both attribute slots. Current health is separate.
* Strength, cardio, focus and weight display the stored level plus one. For cardio, focus and weight the engine increases the appropriate history counter to preserve the difference between level ups and downs. It does not apply this rule to strength.
* Each cash control addresses a personal inventory wallet and its pocket cash mirror. Checking and savings remain separate.
* In the bundled SARC0001 Jason holds $1,144. Lucia has a wallet with an empty cash box and a zero pocket stat. A positive first deposit registers one child under that existing box using the engine row allocator, reserving IDs across inventories. The normal money writer updates its quantity, pocket cash and combined total. The editor checks capacity and re-reads the result. Zero leaves the empty box alone.
* A missing box, ambiguous parent, duplicate cash row or conflicting stat needs investigation. A pocket counter alone cannot prove spendable cash. First deposits still need in-game spend and reload verification.

### Character → Wallet → Accounts & stored cash

The editor lists BuckMe checking, Family Savings, pending deposits and the safehouse stash when the save contains them. On the bundled sample the four balances are $1,966,518, $2,000,000, $368,400 and $0 respectively. The early SARC0003 test fixture has only the stash. A missing account is different from an existing empty one.

The saved checking counter in the sample is $2,350,798. Checking plus pending deposits is $2,334,918. The $15,880 discrepancy triggers an advisory. The money engine updates matching mirrors and leaves an unmatched checking counter alone. Review shows actual changes to the related counters. Combined cash can change independently of the checking counter.

The normal editor uses the engine's per-account limits. Checking, savings and pending edits verify the matching ledger. Stash edits verify inventory and the relevant counters. The editor checks newly created row IDs against the other inventory. Changing the amount in a queue does not prove that the game will release the funds. Verify that separately on console.

## Catalogs (engine + sample)

| Module | File |
|--------|------|
| `levels` | `generated/levels-catalog.json` |
| `growth` | `generated/growth-catalog.json` |
| `player` | `generated/player-catalog.json` |
| `newsapp` | `generated/newsapp-catalog.json` |
| World permanent upgrades | `generated/permanent-stat-upgrades-world.json` |

## Gym / body (`levels.py`)

LEVEL_MAX (engine): Lucia muscle **4** (= UI 5/5), Jason muscle **3** (= UI 4/4); cardio/focus max **3** (= UI 4/4).

```python
levels.apply(b, {
 "lucia": {"muscle": 4, "cardio": 3, "focus": 3},
 "jason": {"muscle": 3, "cardio": 3, "focus": 3},
})
```

Top strength forces weight **0** (do not “max” fat/weight if you want ripped look).

## Capacity bars (`growth.py`)

### Character reader verification · 16 December 2026

Session `20261216-192958`, SARC0001, SHA-256 prefix `2fd917afb9e3`. Both protagonists have health and stamina capacities **90** in both attribute copies and **100** in the points and rank records. The supplied reference screenshots show 90. Keep the four values distinct when reading. A disagreement can occur in a saved game and does not by itself establish corruption. An explicit capacity edit synchronizes all four via `growth.apply`.

| Saved fact | Lucia | Jason |
|---|---:|---:|
| Strength, displayed | 4/5 | 3/4 |
| Cardio, displayed | 3/4 | 3/4 |
| Focus, displayed | 4/4 | 4/4 |
| Weight, displayed | 1/4 | 1/4 |
| Special meter | 100 | 50 |
| Profile score | -7.75 | -7.75 |
| Vest, stored | 150/150 | 150/150 |

Use the character key, since record order differs by section. Strength, cardio, focus and weight display the stored level plus one. The seven skill values in `player.SKILL_SLOTS` are all 99 in this save. Their individual names remain unverified.

The active player has **152.048828** health in `world.read`, independent of the two capacity bars. The health control accepts 1–250. Combined armour is 300/300 and both vests are stored. Equipping, refilling and removing are separate operations. Removal affects inventory and must be requested separately.

The shared Love score is 72 with bounds 0–100 and relationship level 2 here. SARC0003 has score 36 with bounds 22–69. Read the bounds and story locks per save. Raising the score does not force the relationship level. Professional uses score +4 and breaking-point level 0. The demo verified the character batch by rebuilding, parsing and undoing on a copy. In-game persistence of the batch remains untested.

```python
growth.apply(b, {
 "lucia": {"healthmax": 100, "staminamax": 100, "meleestaminamax": 100},
 "jason": {"healthmax": 100, "staminamax": 100, "meleestaminamax": 100},
})
```

Omit `specialabilitymax` / focus bar when absent on the save (layout).

## Professional + relationship (`player.py`)

```python
player.apply(b, {
 "lucia": {"profile": 4.0, "meter": "full"},
 "jason": {"profile": 4.0, "meter": "full"},
 "relationship": 100,
})
```

Profile **+4** = Professional tier (not “min”). Relationship 0–100.

## News (`newsapp.py`)

```python
newsapp.apply(b, {"read": "all"}) # postFlags 0 → 1
```

One-way like the game. Likes are separate if present — mark-read does not invent likes.

## Pack script

`tools/edit_workspace/_apply_remax.py` 
`tools/edit_workspace/_apply_changelog_pack.py` (remake + news + wanted + records + cards)

## Training history for Lucia and Jason

Character → Vitals & training has sixteen history controls on the sample. Each player has Level ups and Level downs for Strength, Cardio, Focus and Weight. These count past changes. Sessions measure progress toward the next level.

Read the unique int32 numlevelups and numleveldowns by owner and attribute. The qualifier for Strength is muscle. Edit in the range 0 to 2,147,483,647. Missing or ambiguous addresses are skipped.

Strength history is independent in this engine. For Cardio, Focus and Weight, changing a level normally grows one count until ups minus downs equals the displayed level minus one. Explicit history edits run after automatic changes. The panel warns about discrepancies. Use automatic counts removes both manual overrides for that player and attribute. Editing a count alone does not raise a character level.
