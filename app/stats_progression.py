"""Verified gameplay counters referenced by progression requirements."""
from collections import defaultdict

import challenges as ch
import featurelib as fl
import progression_catalog as pc


TAB = "progression-counters"
SECTION = fl.hexid(fl.STATS)
ST = fl.STORY

# These identities are checked against the extracted simple requirements.
# The drawbridge requirement has a separately verified saved stat identity.
SPECS = (
    ("Money", "Fenced goods proceeds", "lifetimemoneyearned", "soldfence", ST, "int64", "money"),
    ("Money", "Alcohol spending", "lifetimemoneyspent", "alcohol", ST, "int64", "money"),
    ("Money", "Vehicle sale proceeds", "lifetimemoneyearned", "soldvehicles", ST, "int64", "money"),
    ("Money", "Collectible sale proceeds", "lifetimemoneyearned", "soldcollectibles", ST, "int64", "money"),
    ("Combat & wanted", "Three-star wanted levels evaded", "evadedwantedlevel", "level3", ST, "int32", "count"),
    ("Combat & wanted", "Enemy headshots", "headshots", "enemy", ST, "int32", "count"),
    ("Combat & wanted", "Grenades thrown", "shots", "ammo_thrown_grenade", ST, "int32", "count"),
    ("Combat & wanted", "Enemies set on fire", "litonfire", "enemy", ST, "int32", "count"),
    ("Combat & wanted", "Molotovs thrown", "shots", "ammo_molotov", ST, "int32", "count"),
    ("Combat & wanted", "Explosive damage hits on enemies", "explosivedamagehits", "enemy", ST, "u32", "count"),
    ("Combat & wanted", "Melee kills or knockouts", "killsorknockouts", "melee", ST, "int32", "count"),
    ("Combat & wanted", "Police vehicles stolen", "stolen", "copveh", ST, "int32", "count"),
    ("Activities", "Drawbridge jumps", "drawbridgejump", 0, ST, "int32", "count"),
    ("Activities", "Workouts completed", "numworkoutscompleted", 0, ST, "u32", "count"),
    ("Activities", "Stunt jumps completed", "stuntscompleted", "stuntjumps", ST, "u32", "count"),
    ("Activities", "Meditations completed", "totalmeditations", 0, ST, "u32", "count"),
    ("Activities", "Fish caught", "totalcaught", "fish", ST, "int32", "count"),
    ("Shooting ranges", "Bronze or higher medals", "shootingrangebronzemedals", 0, ST, "u32", "count"),
    ("Shooting ranges", "Silver or higher medals", "shootingrangesilvermedals", 0, ST, "u32", "count"),
    ("Shooting ranges", "Gold medals", "shootingrangegoldmedals", 0, ST, "u32", "count"),
    *(("Challenges", label + " challenges completed", "challengescompleted", ident, ST, "int32", "count")
      for ident, _, label in ch.CATEGORIES),
    ("Partner activity", "Time holding hands", "totalplayingtimems", "partnerhandholding", ST, "int64", "ms"),
    ("Partner activity", "Free-roam time with partner", "totalplayingtimems", 0, "withpartnerfreeroam", "int64", "ms"),
    ("Partner activity", "Gang operations with partner", "successfulhits", "allgangs", "withpartner", "int32", "count"),
    ("Partner activity", "Activities completed with partner", "numpartneractivities", 0, ST, "int32", "count"),
    ("Partner activity", "Stores robbed with partner", "robbed", "shop", "withpartner", "u32", "count"),
)


def _requirements():
    targets = defaultdict(list)
    for tracker, unlock, threshold, base, qualifier, scope in pc.catalog()["cheats"]:
        if threshold and base and qualifier and scope:
            identity = tuple(int(part, 16) for part in (base, qualifier, scope))
            targets[identity].append((int(threshold), ch.BY_UNLOCK[int(unlock, 16)][0]))
    targets[(fl.h("drawbridgejump"), 0, fl.h(ST))].append((50, "Super Jump"))
    return targets


def _source_controls(editor, fields, repeated):
    """Prefer the same specialized edit modes used by the original screens."""
    import challenge_counters
    import gang_fields
    import range_counters
    import robbery_fields
    import category_views as cv
    import money_history
    import combat_history
    import travel_history
    import wanted_history

    controls = {}

    def add(items):
        for item in items:
            path = item.get("sourcePath", item.get("path"))
            if path and item.get("path") and not item.get("readOnly") and item["type"] == "integer":
                controls.setdefault(path, item)

    def add_rows(rows):
        add(field for row in rows for field in row["values"])

    add(challenge_counters.controls(editor._save))
    add(range_counters._controls(editor))
    partner = gang_fields.partner_field(fields.stats, repeated, fields.root, True, "hits", "Successful hits")
    add([partner])
    add_rows(robbery_fields.history_rows(editor._save))
    add_rows(money_history.rows(editor))
    add_rows(combat_history.rows(editor, include_death_history=True))
    add_rows(travel_history.rows(editor))
    add_rows(wanted_history.rows(editor))
    add_rows(editor._records_fields(SECTION))
    add_rows(editor._completion_fields(SECTION))
    add(standalone_controls(fields, repeated))
    return controls


def standalone_controls(fields, repeated):
    """Direct saved counters without a separate editor route."""
    import category_views as cv
    for label, base, qualifier, storage, unit in (
        ("Activities completed with partner", "numpartneractivities", 0, "int32", "count"),
        ("Fenced goods proceeds", "lifetimemoneyearned", "soldfence", "int64", "money"),
    ):
        item = cv.game_stat(fields, ST, repeated, "Counter", base, storage, qualifier)
        if type(item.get("value")) is int and 0 <= item["value"] <= fl.savedit.TYPE_RANGE[storage][1]:
            yield dict(item, recordName=label, sourcePath=item["path"], unit=unit,
                       hint="Direct saved counter. Individual source records and cash balances stay independent.")


def rows(editor):
    import category_views as cv
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = cv.StatFields(editor)
    repeated = cv.duplicate_stat_keys(fields.stats)
    controls = _source_controls(editor, fields, repeated)
    requirements = _requirements()
    result = []
    for group, label, base, qualifier, owner, kind, unit in SPECS:
        identity = tuple(fl.h(part) for part in (base, qualifier, owner))
        if identity not in requirements:
            continue
        goals = sorted(requirements[identity])
        target = max(amount for amount, _ in goals)
        stat = fields.stats.row(*identity)
        item = None
        if (identity not in repeated and stat and stat["type"] == kind and
                type(stat["value"]) is int and 0 <= stat["value"] <= fl.savedit.TYPE_RANGE[kind][1]):
            path = fields.path(fields.root, stat["group"], stat["row"])
            existing = controls.get(path)
            if existing:
                # Keep the source's exact expected value and logical route.
                item = dict(existing, label="Counter", recordName=label, unit=unit,
                            sourcePath=path, gameType=kind)
                if kind == "int64":
                    item["value"] = str(stat["value"])
        if item is None:
            reason = "The saved record or its edit route is unavailable."
            value = "Unknown"
            item = dict(label="Counter", value=value, type="string" if value == "Unknown" else "integer",
                        unit=unit, readOnly=True, hint=reason)
        result.append(dict(label=label, description=group, sectionName="Stats",
                           values=[item], progressionTarget=target, progressionGoals=goals,
                           searchAliases=" / ".join(name for _, name in goals)))
    return result
