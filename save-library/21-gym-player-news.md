# 21 — Gym, Professional, love, news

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
