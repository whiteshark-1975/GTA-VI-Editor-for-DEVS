"""Character comparison and atomic edits on the working copy."""
from collections import Counter
import hashlib
import json
import re
import featurelib as fl
import growth
import guns
import levels
import money
import player
import savedit
import world


SECTION = "22a87829"
PEOPLE = ("lucia", "jason")
TRAINING = {"muscle": "Strength", "cardio": "Cardio", "focus": "Focus"}
TRAINING_HISTORY = {**TRAINING, "weight": "Weight"}
LEVEL_COUNTERS = (("numlevelups", "LevelUps", "Level ups"), ("numleveldowns", "LevelDowns", "Level downs"))
LEVEL_COUNTER_MAX = fl.savedit.TYPE_RANGE["int32"][1]
TRAINING_SESSIONS = {"muscle": "muscleSessions", "cardio": "cardioSessions"}
TRAINING_SESSION_MAX = 2  # levels.METER: completing the next session advances the level and resets the meter.
TRAINING_POINTS = {key: key + "Points" for key in TRAINING}
TRAINING_POINT_MAX = fl.savedit.TYPE_RANGE["int32"][1]
# story000physique characterConfigs, verified by check_opensix_coverage.physique().
# Entries are (nextLevelRequirement, maintenanceRequirement), indexed by the
# saved zero-based level. The final entry belongs to the maximum level.
TRAINING_REQUIREMENTS = {
    "lucia": {
        "muscle": ((30, 72), (60, 72), (90, 72), (90, 48), (120, 48)),
        "cardio": ((30, 120), (60, 120), (90, 96), (100, 96)),
        "focus": ((100, 0), (200, 0), (500, 0), (0, 0)),
    },
    "jason": {
        "muscle": ((30, 72), (60, 72), (90, 72), (90, 48)),
        "cardio": ((30, 120), (60, 120), (90, 96), (100, 96)),
        "focus": ((100, 0), (200, 0), (500, 0), (0, 0)),
    },
}
ATTRIBUTES = {"meter": player.METER_SLOT, **{
    f"skill{i}": slot for i, slot in enumerate(player.SKILL_SLOTS, 1)}}
WALLET_ITEM = money.joaat("currency_container_wallet")
WALLET_BOX = money.joaat("currency_container_wallet_001")
WALLET_SLOT = 0xc83ae766
WALLET_READ_ERRORS = (money.SaveError, fl.FeatureError, KeyError, ValueError, TypeError, IndexError, AttributeError)
ACCOUNT_LABELS = {
    "bank": "BuckMe checking", "savings": "Family Savings",
    "pending": "Pending deposits", "stash": "Safehouse stash",
}
ACCOUNT_ROOTS = {
    "bank": (money.ACCOUNTS["bank"][0], money.BANKS_SLOT),
    "savings": (money.ACCOUNTS["savings"][0], money.BANKS_SLOT),
    "pending": (money.PENDING_ACCOUNT, money.BANKS_SLOT),
    "stash": (money.PROPERTY_STORAGE, 0x7802a00f),
}
LEDGER_LISTS = {"bank": money.LEDGER_CHECKING, "savings": money.LEDGER_SAVINGS, "pending": money.LEDGER_PENDING}
WALLET_COUNTERS = {
    "moneyownednowbank": "Checking counter",
    "moneyownednowsavings": "Savings counter",
    "moneyownednowstash": "Stash counter",
    "moneyownednow": "Combined cash counter",
}
WALLET_COUNTER_MAX = (1 << 63) - 1


def _level_counter(stats, duplicates, who, key, base):
    identity = (fl.h(base), fl.h(key), fl.h(levels.OWNER[who]))
    record = stats.row(*identity)
    if (identity not in duplicates and record and record["type"] == "int32"
            and type(record["value"]) is int and 0 <= record["value"] <= LEVEL_COUNTER_MAX):
        return record
    return None


def training_counter_rows(data):
    """Expose the exact saved history counters independently of the level controls."""
    from category_views import duplicate_stat_keys
    from editor import SaveEditor

    try:
        save = fl.Save(data)
        if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
            return []
        text = save.text(fl.STATS)
        stats = fl.Stats(text)
        duplicates = duplicate_stat_keys(stats)
        root = fl.payload(text, fl.STATS)
    except WALLET_READ_ERRORS:
        return []

    records = []
    for key, title in TRAINING_HISTORY.items():
        linked = key in levels.KEEP_COUNTS
        for base, suffix, label in LEVEL_COUNTERS:
            name = f"{title} {label.lower()}"
            hint = ("An explicit edit overrides the stored counter after any level change in this Apply."
                    if linked else "Edits the saved history counter independently of Strength.")
            values = []
            for who in PEOPLE:
                record = _level_counter(stats, duplicates, who, key, base)
                if record is None:
                    continue
                source = SaveEditor._stat_value_path(root, record["group"], record["row"])
                value = record["value"]
                values.append(dict(label=who.title(), recordName=name, trainingCounter=base, trainingAttribute=key,
                                   linkedLevel=linked, mode="character", section=SECTION, type="integer",
                                   gameType="int32", unit="count", path=f"/character/{who}/{key}{suffix}",
                                   sourcePath=source, sourceSection=f"{fl.STATS:08x}", value=value, minimum=0,
                                   maximum=LEVEL_COUNTER_MAX, expected=[base, key, who, source, value], hint=hint))
            if values:
                records.append(dict(label=name, description=hint, sectionName="Training history", values=values))
    return records


def training_records(data):
    """Keep the saved levels separate from progress, counters and appearance."""
    from category_views import duplicate_stat_keys

    save, physique, stats = levels._load(data)
    looks = levels._looks(save)
    unique_stats = sum(entry[0] == fl.STATS for entry in save.ents) == 1
    duplicates = duplicate_stat_keys(stats) if unique_stats else set()
    for who in PEOPLE:
        for key, title in TRAINING_HISTORY.items():
            record = physique[who].get(key)
            if not record:
                continue
            owner = levels.OWNER[who]
            fields = {"Level": record["level"][1] + 1, "Points": record["points"][1]}
            if record.get("meter"):
                fields["Training meter"] = record["meter"][1]
            current = stats.value("currentlevel", key, owner)
            if type(current) is int:
                fields["Stat level"] = current + 1
            if unique_stats:
                for stat, _, label in LEVEL_COUNTERS:
                    counter = _level_counter(stats, duplicates, who, key, stat)
                    if counter is not None:
                        fields[label] = counter["value"]
            if key == "muscle":
                fields["Body value"] = record["progress"][1]
            if who in looks and key in ("muscle","weight"):
                index = levels.SLOT_MUSCLE if key == "muscle" else levels.SLOT_WEIGHT
                fields["Appearance"] = looks[who][index][1]
            yield (who,key), who.title()+" · "+title, fields


def training_effects(before, after):
    old = {identity: fields for identity, _, fields in training_records(before)}
    for identity, label, fields in training_records(after):
        source = old.pop(identity, None)
        if source is None or source.keys()!=fields.keys():
            raise fl.FeatureError("levels_layout")
        changes = [f"{name} {source[name]} → {value}" for name,value in fields.items()
                   if source[name] != value]
        if changes:
            yield label+" · "+" · ".join(changes)
    if old:
        raise fl.FeatureError("levels_layout")



def _unique_physique_members(entries):
    obj = dict(entries)
    if len(obj) != len(entries):
        raise fl.FeatureError("levels_layout")
    return obj


def _training_meters(data):
    """Keep the verified physique meter distinct from level and workout totals."""
    from category_views import duplicate_stat_keys

    meters = {
        f"/character/{who}/{path}": dict(label=who.title(), recordName=f"{TRAINING[key]} sessions",
                                         trainingSession=key, type="integer", value="Unavailable", readOnly=True,
                                         hint="The saved training meter could not be verified.")
        for who in PEOPLE for key, path in TRAINING_SESSIONS.items()
    }

    try:
        save, physique, stats = levels._load(data)
        if any(sum(entry[0] == section for entry in save.ents) != 1 for section in (levels.SEC, fl.STATS)):
            return meters
        json.loads(save.text(levels.SEC), object_pairs_hook=_unique_physique_members)
        repeated = duplicate_stat_keys(stats)
    except WALLET_READ_ERRORS:
        return meters

    for who in PEOPLE:
        for key, field_key in TRAINING_SESSIONS.items():
            path = f"/character/{who}/{field_key}"
            item = meters[path]
            record = physique[who][key]
            token = record.get("meter")
            if token is None:
                item["hint"] = "No verified session meter is stored for this training level."
                continue
            item.update(value=token[1], sourceSection=f"{levels.SEC:08x}",
                        sourcePath="/" + "/".join((*levels.PATH, levels.RECORD[who], levels.METER[key])))
            identity = (fl.h("currentlevel"), fl.h(key), fl.h(levels.OWNER[who]))
            mirror = stats.row(*identity)
            level = record["level"][1]
            if (identity in repeated or not mirror or mirror["type"] != "int32" or type(mirror["value"]) is not int
                    or level != mirror["value"] or not 0 <= level <= levels.CHAR_MAX[who][key]):
                item["hint"] = "The stored level and its stat could not be matched."
                continue
            if not 0 <= token[1] <= TRAINING_SESSION_MAX:
                item["hint"] = "The saved sessions are outside the verified training meter range."
                continue
            item.pop("readOnly")
            item.update(path=path, mode="character", section=SECTION, expected=[token[1], level, mirror["value"]],
                        minimum=0, maximum=TRAINING_SESSION_MAX, hint="Sessions toward the next level.")
            if level == levels.CHAR_MAX[who][key]:
                item.update(trainingAtMax=True, hint="The level is at its maximum. Editing this changes only the saved meter.")
    return meters


def _training_points(data):
    """Expose the character-specific saved level progress, independent of sessions."""
    from category_views import duplicate_stat_keys

    controls = {
        f"/character/{who}/{path}": dict(label=who.title(), recordName=f"{TRAINING[key]} points",
                                        trainingPoints=key, type="integer", value="Unavailable", readOnly=True,
                                        hint="The saved training points could not be verified.")
        for who in PEOPLE for key, path in TRAINING_POINTS.items()
    }
    try:
        save, physique, stats = levels._load(data)
        if any(sum(entry[0] == section for entry in save.ents) != 1 for section in (levels.SEC, fl.STATS)):
            return controls
        json.loads(save.text(levels.SEC), object_pairs_hook=_unique_physique_members)
        repeated = duplicate_stat_keys(stats)
    except WALLET_READ_ERRORS:
        return controls
    for who in PEOPLE:
        for key, path_key in TRAINING_POINTS.items():
            path = f"/character/{who}/{path_key}"
            item = controls[path]
            record = physique[who].get(key)
            if not record or record.get("points") is None:
                continue
            token = record["points"]
            level = record["level"][1]
            identity = (fl.h("currentlevel"), fl.h(key), fl.h(levels.OWNER[who]))
            mirror = stats.row(*identity)
            requirements = TRAINING_REQUIREMENTS[who][key]
            if (identity in repeated or not mirror or mirror["type"] != "int32"
                    or type(mirror["value"]) is not int or mirror["value"] != level
                    or not 0 <= level <= levels.CHAR_MAX[who][key]
                    or len(requirements) != levels.CHAR_MAX[who][key]+1
                    or not 0 <= token[1] <= TRAINING_POINT_MAX):
                item.update(value=token[1], hint="The saved level or points are outside the verified storage range.")
                continue
            item.pop("readOnly")
            item.update(value=token[1], minimum=0, maximum=TRAINING_POINT_MAX, gameType="int32",
                        mode="character", section=SECTION, path=path,
                        expected=[token[1], level, mirror["value"]], sourceSection=f"{levels.SEC:08x}",
                        sourcePath="/" + "/".join((*levels.PATH, levels.RECORD[who], levels.POINTS[key])),
                        requirements=[list(pair) for pair in requirements],
                        hint=("Advanced · Strength points were zero in observed game-written saves. "
                              "In-game effects of changing them are unverified." if key=="muscle" else
                              "Saved points. Changing level resets them unless you enter an explicit value."))
    return controls


def _write_physique_values(data, targets, before, error, reader, keys, control_kind, label):
    try:
        current = reader(data)
        save = fl.Save(data)
        text = save.text(levels.SEC)
        edits = []
        for path, target in targets.items():
            control = current[path]
            if control.get("sourcePath") != before[path]["sourcePath"]:
                raise fl.FeatureError("levels_layout")
            if control.get("readOnly"):
                raise error("not_editable", control["hint"])
            if control["value"] == target:
                continue
            who = path.split("/")[2]
            (start, end), value = levels._token(text, who, keys[control[control_kind]])
            if value != control["value"]:
                raise fl.FeatureError("levels_layout")
            edits.append((start, end, target))
        if not edits:
            return data
        for start, end, target in sorted(edits, reverse=True):
            text = fl.splice(text, start, end, str(target).encode("ascii"))
        save.set_text(levels.SEC, text)
        built = save.build()
        reread = reader(built)
        for path, item in current.items():
            if path in targets and item["value"] != targets[path]:
                item = dict(item, value=targets[path], expected=[targets[path], *item["expected"][1:]])
            if reread.get(path) != item:
                raise fl.FeatureError("levels_layout")
        if fl.Save(built).secs != save.secs:
            raise fl.FeatureError("levels_layout")
        return built
    except WALLET_READ_ERRORS:
        raise error("write_failed", f"The saved training {label} edit did not verify.") from None


def _write_training_meters(data, targets, before, error):
    return _write_physique_values(data, targets, before, error, _training_meters,
                                  levels.METER, "trainingSession", "meter")


def _write_training_points(data, targets, before, error):
    return _write_physique_values(data, targets, before, error, _training_points,
                                  levels.POINTS, "trainingPoints", "points")

def _vest_amount_records(data, profile):
    """Resolve the single saved torso armour amount for verified worn or stored vests."""
    save = fl.Save(data)
    if sum(entry[0]==player.LOOKS for entry in save.ents)!=1:
        return {}
    text = save.text(player.LOOKS)
    try:
        outfits = player._outfits(text)
    except WALLET_READ_ERRORS:
        return {}
    output = {}
    for character in profile["characters"]:
        who, state = character["key"], character["vest"]["state"]
        outfit = outfits.get(who)
        if state not in ("worn","stored") or not outfit or len(outfit["parts"])!=player.N_PARTS:
            continue
        parts = [tuple(text[slice(*entry[key])].decode("ascii") for key in
                       (player.K_ARMOUR,player.K_MAX,player.K_PART_FLAG)) for entry in outfit["parts"]]
        # The verified layout saves vest capacity on the torso only. Never
        # distribute a total over multiple independently saved armour parts.
        if any(flag!="false" or (i!=player.VEST_PART and (float(amount)!=0 or float(capacity)!=0))
               for i,(amount,capacity,flag) in enumerate(parts)):
            continue
        amount,capacity,_ = parts[player.VEST_PART]
        value,limit = float(amount),float(capacity)
        if not 0 <= value <= limit <= player.VEST_ARMOUR or limit == 0:
            continue
        output[who] = dict(value=value,limit=limit,
                           expected=[state,text[slice(*outfit["cached"])].decode("ascii"),[list(row) for row in parts]],
                           span=outfit["parts"][player.VEST_PART][player.K_ARMOUR])
    return output


def _write_vest_amounts(data, targets, before, error):
    save = fl.Save(data)
    observed = _vest_amount_records(data,player.read(data))
    picks = []
    for who,value in targets.items():
        record = observed.get(who)
        name = f"/character/{who}/vestArmour"
        if not record or record["expected"] != before[name]["expected"] or not 0 <= value <= record["limit"]:
            raise error("stale_field","The stored vest armour changed. Reload Character before editing.")
        picks.append((record["span"],world.je.fmt_float(value)))
    text = save.text(player.LOOKS)
    for (start,end), token in sorted(picks,reverse=True):
        text=fl.splice(text,start,end,token)
    save.set_text(player.LOOKS,text)
    built=save.build()
    if fl.Save(built).secs != save.secs:
        raise error("write_failed","The stored vest armour did not survive the save rebuild.")
    return built


def rows(data, *, include_wallet=True):
    profile = player.read(data)
    training = levels.read(data)
    people = {c["key"]: c for c in profile["characters"]}
    bodies = {c["key"]: c for c in training["characters"]}
    try:
        _, capacities, _ = growth._inspect(data)
    except fl.FeatureError:
        capacities = {}
    result = []

    def row(title, group, hint=""):
        result.append(dict(label=title, description=hint, sectionName=group, values=[]))

    def cell(who, key, value, low=0, high=None, snapshot=None, note=""):
        label = who.title()
        if value is None or high is None:
            result[-1]["values"].append(dict(label=label, type="string", readOnly=True, unavailableKey=key,
                value="Unavailable" if value is None else str(value), hint=note))
            return
        result[-1]["values"].append(dict(label=label, type="number" if key in ("profile", "health", "vestArmour") else "integer",
            value=value, minimum=low, maximum=high, expected=value if snapshot is None else snapshot,
            mode="character", section=SECTION, path=f"/character/{who}/{key}", hint=note))

    rel = profile["relationship"]
    row("Love", "Relationship", "Shared score · Relationship level " + str(rel.get("level", "unknown")) +
        (" · Story locked" if rel.get("problem") else ""))
    cell("shared", "love", rel.get("value"), rel.get("lowerCap"), None if rel.get("problem") else rel.get("cap"),
         [rel.get(k) for k in ("value", "lowerCap", "cap", "locked", "disabled")])
    current = world.read(data)
    try:
        active = guns._active_character(data).title()
    except fl.FeatureError:
        active = "Active character unknown"
    row("Health", "Current health", active+" · Above 100 is boosted health")
    cell("shared", "health", current["health"], 1, int(current["healthMax"]))
    row("Armour", "Current armour", "Combined across both characters")
    cell("shared", "armour", 0, 0, 1, [current["armour"], current["armourMax"]])
    result[-1]["values"][-1].update(amount=current["armour"], limit=current["armourMax"])
    for key, title in growth.LABEL.items():
        row(title, "Capacities", "Bar length")
        for who in PEOPLE:
            c = capacities.get(who, {}).get("capacities", {}).get(key, {})
            copies = [c.get(k) for k in ("value", "mirror", "points", "rank")]
            note = "" if not c or c["consistent"] else (
                f"Saved copies differ · Mirror {copies[1]} · Points {copies[2]} · Rank {copies[3]}")
            cell(who, key, c.get("value"), 0, growth.MAX, copies, note)
            if c:
                result[-1]["values"][-1]["capacityCopies"] = copies
                if key=="healthmax":
                    result[-1]["values"][-1]["activeHealth"] = current["health"]
    row("Attribute 24", "Capacities", "Possible health regeneration · effect unconfirmed")
    for who in PEOPLE:
        cell(who, "meter", people[who]["meter"], 0, player.METER_FULL)
    meters = _training_meters(data)
    points = _training_points(data)
    history = {}
    for record in training_counter_rows(data):
        for field in record["values"]:
            history.setdefault((field["label"].lower(), field["trainingAttribute"]), []).append(field)
    for key, title in TRAINING.items():
        row(title, "Training", "Top strength sets weight to level 1" if key == "muscle" else "Level")
        for who in PEOPLE:
            c = bodies[who]["levels"].get(key)
            if c:
                cell(who, key, c["value"] + 1, 1, c["max"] + 1,
                     [c["value"], c["stat"], c.get("progress"), bodies[who]["weight"] if key == "muscle" else None])
            else:
                cell(who, key, None)
            if key in TRAINING_SESSIONS:
                result[-1]["values"][-1]["trainingMeter"] = meters[f"/character/{who}/{TRAINING_SESSIONS[key]}"]
            result[-1]["values"][-1]["trainingPointControl"] = points[f"/character/{who}/{TRAINING_POINTS[key]}"]
            result[-1]["values"][-1]["trainingHistory"] = history.get((who, key), [])
    row("Weight", "Training", "Body weight · Excluded from Max")
    for who in PEOPLE:
        weight = bodies[who]["weight"] or {}
        cell(who, "weight", weight["value"] + 1 if weight else None, 1, training["weightMax"] + 1 if training["weightOffered"] else None,
             [weight, bodies[who]["levels"].get("muscle", {}).get("value")])
        result[-1]["values"][-1]["trainingHistory"] = history.get((who, "weight"), [])
        body = bodies[who]["body"]
        if body and body.get("look"):
            result[-1]["values"][-1]["appearancePreview"] = dict(
                saved=body["look"], muscle=list(levels.MUSCLE_LOOK[who]), weight=list(levels.WEIGHT_LOOK))
    row("Repair body", "Body", "Restore matching strength, body and weight records")
    for who in PEOPLE:
        body = bodies[who]["body"]
        cell(who, "repair", 0, 0, 1, body)
        result[-1]["values"][-1].update(available=bool(body and body["needsRepair"]), known=bool(body))
        if body and "points" in body["problems"]:
            result[-1]["values"][-1]["hint"] = "Repair clears saved Strength and Weight points."
    row("Criminal profile", "Reputation", "Professional sets the score to +4 and clears breaking points")
    for who in PEOPLE:
        c = people[who]
        cell(who, "profile", c["profile"], player.PROFILE_MIN, player.PROFILE_MAX,
             [c["profile"], c["profileLevel"]])
        result[-1]["values"][-1]["presets"] = profile["profiles"]
    row("Breaking points", "Reputation", "0 for Professional · 3 for Irredeemable")
    for who in PEOPLE:
        c = people[who]
        cell(who, "profileLevel", c["profileLevel"], player.PROFILE_LEVEL_MIN, player.PROFILE_LEVEL_MAX,
             [c["profile"], c["profileLevel"]])
    # Named 37-value export aligned to the known capacity and body slots.
    # The names are candidates. Keep the existing paths and engine slot order.
    candidates = {9:"Hunger", 10:"Fatigue", 13:"Body heat", 15:"Overfed",
                  19:"Attribute strength", 20:"Grit", 35:"Shooting skill"}
    for i, slot in enumerate(player.SKILL_SLOTS, 1):
        row(f"Skill {i} · {candidates[slot]}", "Skills", "Candidate name from the attribute order")
        for who in PEOPLE:
            skills = people[who]["skills"]
            cell(who, f"skill{i}", skills[i-1] if skills else None, 0, player.SKILL_MAX)
    import vest_fields
    colours=vest_fields.snapshot(data)
    row("Vest", "Armour", "Body armour colours, wearing or removing a vest changes the saved outfit")
    for who in PEOPLE:
        vest = dict(people[who]["vest"],canWear=colours[who].get("canWear",False))
        cell(who, "vest", 0, 0, 3, vest)
        result[-1]["values"][-1]["vest"] = vest
        result[-1]["values"][-1]["vestColours"]=colours[who]
    amounts = _vest_amount_records(data,profile)
    row("Stored vest armour", "Armour", "Saved amount for each vest. Changing it leaves the outfit and vest capacity unchanged.")
    for who in PEOPLE:
        amount=amounts.get(who)
        vest=people[who]["vest"]
        cell(who,"vestArmour",vest.get("armour"),0,amount["limit"] if amount else None,
             amount["expected"] if amount else None,
             "" if amount else "No verified stored or worn vest armour record to edit.")
        if vest["state"] == "no_vest":
            result[-1]["values"][-1]["vestAbsent"] = True
    if not include_wallet:
        return result
    row("Cash on hand", "Wallet", "Personal cash and linked totals")
    for who, saved in _wallet_states(data).items():
        cell(who, "cash", saved["amount"], 0, saved["limit"], saved["expected"], saved["note"])
        field = result[-1]["values"][-1]
        field["walletStatus"] = saved["status"]
        if saved["pocket"] is not None:
            field["pocketStat"] = str(saved["pocket"])
        if saved["limit"] is not None:
            field.update(unit="money", recordName="Cash on hand")
            if saved["status"] == "empty":
                field["emptyWallet"] = True
    result.extend(account_rows(data))
    result.extend(wallet_counter_rows(data))
    return result


def attach_stat_details(editor, records):
    """Expose the exact stat mirrors attached to existing character controls."""
    import category_views as cv
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return
    fields = cv.StatFields(editor)
    duplicates = cv.duplicate_stat_keys(fields.stats)
    for row in records:
        for item in row["values"]:
            if item.get("mode") != "character":
                continue
            _, _, who, key = item["path"].split("/")
            if who not in PEOPLE:
                continue
            owner = levels.OWNER[who]
            qualifier = key
            if key in growth.CAPACITY:
                bases = {"points": "Points", "rank": "Rank"}
            elif key in TRAINING or key == "weight":
                bases = {"currentlevel": "Stat level"}
                if key in levels.KEEP_COUNTS:
                    bases.update(numlevelups="Level ups", numleveldowns="Level downs")
            elif key == "cash":
                bases = {"moneyownednowpocket": "Pocket cash"}
                qualifier = 0
            else:
                continue
            linked = []
            for base, label in bases.items():
                identity = (fl.h(base), fl.h(qualifier) if qualifier else 0, fl.h(owner))
                stat = fields.stats.row(*identity)
                if identity in duplicates or not stat or stat["type"] != ("int64" if key=="cash" else "int32"):
                    continue
                raw = stat["value"]
                if type(raw) is not int:
                    continue
                linked.append(dict(label=label, saved=str(raw + (base=="currentlevel")),
                                   sourcePath=fields.path(fields.root,stat["group"],stat["row"])))
            if linked:
                item["linkedStats"] = linked


def _wallet_layout(inventory, who):
    """Return the verified existing cash box and its one cash child, if present."""
    view = guns._view(inventory, who)
    wallets = [row for row in view["rows"] if row["item"] == WALLET_ITEM]
    boxes = [row for row in view["rows"] if row["item"] == WALLET_BOX]
    if not wallets and not boxes:
        return None, None
    if len(wallets) != 1 or len(boxes) != 1:
        raise fl.FeatureError("wallet_layout")
    wallet, box = wallets[0], boxes[0]
    main = inventory[money.K_MAIN]
    quantities = money._data(main[money.K_QTY])
    equipped = main[money.K_FLAG]
    if (wallet["list"] != 1 or wallet["slot"] != WALLET_SLOT or wallet["parent_guid"] != view["root"]
            or box["list"] != 1 or box["slot"] != money.BOX_SLOT or box["parent_guid"] != wallet["guid"]
            or any(quantities[row["pos"]] != 1 or equipped[row["pos"]] is not False for row in (wallet, box))
            or [row["guid"] for row in view["rows"] if row["parent_guid"] == wallet["guid"]] != [box["guid"]]):
        raise fl.FeatureError("wallet_layout")
    children = [row for row in view["rows"] if row["parent_guid"] == box["guid"]]
    if not children:
        return box, None
    if (len(children) != 1 or children[0]["list"] != 1 or children[0]["item"] != money.MONEY_CAT
            or children[0]["slot"] != money.CASH_SLOT or equipped[children[0]["pos"]] is not False):
        raise fl.FeatureError("wallet_layout")
    return box, children[0]


def _wallet_states(data):
    import category_views as cv

    result = {who: dict(amount=None, limit=None, expected=None, pocket=None, status="unavailable",
                        note="Wallet inventory could not be verified.") for who in PEOPLE}
    try:
        save = fl.Save(data)
        if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
            return result
        stats = fl.Stats(save.text(fl.STATS))
        repeated = cv.duplicate_stat_keys(stats)
    except WALLET_READ_ERRORS:
        return result

    def mirror(base, who):
        key = (fl.h(base), 0, fl.h(levels.OWNER[who]))
        row = stats.row(*key)
        if key in repeated or not row or row["type"] != "int64":
            return None
        value = row["value"]
        return value if type(value) is int and 0 <= value < 2**63 else None

    for who, state in result.items():
        state["pocket"] = mirror("moneyownednowpocket", who)
    try:
        if sum(entry[0] == money.SEC_INV for entry in save.ents) != 1:
            return result
        _, inventories = guns._inventories(save.text(money.SEC_INV))
        info = money.scan(data)
    except WALLET_READ_ERRORS:
        return result
    for inv, (who, state) in enumerate(result.items()):
        try:
            box, cash = _wallet_layout(inventories[inv], who)
            accounts = [item for item in info["items"] if item["kind"] == "cash" and item["inv"] == inv]
            if ((cash is None and accounts) or
                    (cash is not None and (len(accounts) != 1 or accounts[0]["idx"] != cash["pos"]))):
                raise fl.FeatureError("wallet_layout")
        except WALLET_READ_ERRORS:
            state.update(status="ambiguous", note="Wallet rows or their ownership are ambiguous.")
            continue
        if box is None:
            state.update(status="missing", note="No verified wallet box is present in this save.")
            continue
        combined = mirror("moneyownednow", who)
        if cash is not None:
            account = accounts[0]
            amount = account["value"]
            state["amount"] = amount
            if (type(amount) is not int or state["pocket"] != amount or combined is None or combined < amount
                    or not 0 <= amount <= account["max"]):
                state.update(status="ambiguous", note="Wallet cash and its saved stats could not be matched.")
                continue
            state.update(status="held", limit=account["max"], expected=[account["idx"], amount, combined], note="")
            continue
        if state["pocket"] != 0 or combined is None:
            state.update(status="ambiguous", note="The wallet box is empty, but its saved stats could not be matched.")
            continue
        state.update(status="empty", amount=0)
        if money.item_over(len(money._data(inventories[inv][money.K_ITEMS])), 1, who=who):
            state["note"] = "The wallet is empty. The inventory is at its item limit."
            continue
        state.update(limit=money.CASH_MAX, expected=[f"empty:{box['guid']}", 0, combined],
                     note="The wallet is empty. Applying a positive value adds one cash item.")
    return result


def wallets(data):
    """Keep wallet identity and mirror checks identical for editing and comparison."""
    for who, state in _wallet_states(data).items():
        yield who, state["amount"], state["limit"], state["expected"], state["note"]


def _insert_wallet_cash(data, who, expected):
    state = _wallet_states(data)[who]
    if state["status"] != "empty" or state["expected"] != expected:
        raise fl.FeatureError("stale_wallet")
    save = fl.Save(data)
    text = save.text(money.SEC_INV)
    top, inventories = guns._inventories(text)
    inv = PEOPLE.index(who)
    box, _ = _wallet_layout(inventories[inv], who)
    rows = money.RowBatch(text, inv)
    # RowBatch allocates from this character's sequence. Reserve the other
    # inventories' GUIDs too so the cash child has its own identity.
    for other in range(len(inventories)):
        if other != inv:
            rows.v["used"].update(money._inventory(text, other)["used"])
    if money.item_over(rows.v["items_n"], 1, who=who):
        raise fl.FeatureError("item_limit")
    parent = rows.parent_index(box["guid"])
    index, guid = rows.add_row(parent, money.MONEY_CAT, money.CASH_SLOT, 0)
    updated = rows.flush()
    new_top, new_inventories = guns._inventories(updated)
    old_view, new_view = (guns._view(items[inv], who) for items in (inventories, new_inventories))
    if ({key: value for key, value in top.items() if key != guns.K_INVS}
            != {key: value for key, value in new_top.items() if key != guns.K_INVS}
            or len(inventories) != len(new_inventories)
            or any(old != new for i, (old, new) in enumerate(zip(inventories, new_inventories, strict=True)) if i != inv)
            or new_view["by_guid"].keys() - old_view["by_guid"].keys() != {guid}
            or any(new_view["by_guid"].get(key) != row for key, row in old_view["by_guid"].items())):
        raise fl.FeatureError("wallet_verification")
    new_box, cash = _wallet_layout(new_inventories[inv], who)
    if new_box != box or not cash or cash["pos"] != index or cash["guid"] != guid:
        raise fl.FeatureError("wallet_verification")
    save.set_text(money.SEC_INV, updated)
    built = save.build()
    observed = _wallet_states(built)[who]
    if observed["expected"] != [index, 0, expected[2]]:
        raise fl.FeatureError("wallet_verification")
    return built, index


def _account_ledger(save, info, kind, *, include_records=False):
    if sum(entry[0] == money.SEC_LEDGER for entry in save.ents) != 1:
        raise fl.FeatureError("ledger_not_found")
    ledger = json.loads(save.text(money.SEC_LEDGER))["$0x24d043f2"]["$0x6296c122"]["$0x45a134ec"]
    entries = ledger[LEDGER_LISTS[kind]]
    columns = (money.K_ENTRY, money.K_OWNER, money.K_DELTA, money.K_BALANCE)
    if not isinstance(entries, list) or not all(isinstance(row, dict) and all(type(row.get(k)) is int for k in columns)
                                                 for row in entries):
        raise fl.FeatureError("ledger_layout")
    ids = Counter(row[money.K_ENTRY] for row in entries)
    if kind == "pending":
        if not info.get("pending_ledger") or any(key and count != 1 for key, count in ids.items()):
            raise fl.FeatureError("ledger_layout")
        balance = sum(row[money.K_DELTA] for row in entries if money._is_pending_active(row))
    else:
        tail = info["ledger_last"] if kind == "bank" else info["savings"]
        if not tail or ids[tail["entry"]] != 1:
            raise fl.FeatureError("ledger_layout")
        balance = tail["balance"]
    return (balance, entries) if include_records else balance


def _account_layout(save, inventory, item):
    kind, inv = item["kind"], item["inv"]
    if type(inv) is not int or not 0 <= inv < len(PEOPLE):
        raise fl.FeatureError("account_layout")
    view = guns._view(inventory, PEOPLE[inv])
    root_item, root_slot = ACCOUNT_ROOTS[kind]
    roots = [r for r in view["rows"] if r["item"] == root_item]
    if len(roots) != 1 or roots[0]["list"] != 1 or roots[0]["slot"] != root_slot:
        raise fl.FeatureError("account_layout")
    amounts = money._inventory(save.text(money.SEC_INV), inv)
    if kind == "pending":
        account = money._pending(amounts)
        children = money._children(amounts, roots[0]["pos"])
        if (not account or set(account["rows"]) != set(children)
                or any(amounts["slot"][i] != money.PENDING_SLOT for i in children)):
            raise fl.FeatureError("account_layout")
        return [roots[0], *(view["by_guid"][amounts["guid"][i]] for i in children)]
    boxes = money._stash(amounts) if kind == "stash" else money._account(amounts, kind)
    if not boxes or len({box["box"] for box in boxes}) != len(boxes):
        raise fl.FeatureError("account_layout")
    if kind == "stash":
        slots = {box["box"]: money.CASH_SLOT for box in boxes}
    else:
        slots = {box: slot for box, slot, _ in money.ACCOUNTS[kind][1]}
        if kind == "bank":
            slots.update({box: slot for box, slot, _ in money.ACCOUNTS["savings"][1]})
    positions = [box["box_row"] for box in boxes]
    for box in boxes:
        children = money._children(amounts, box["box_row"])
        if (box["box"] not in slots or set(box["rows"]) != set(children)
                or any(amounts["slot"][i] != slots[box["box"]] for i in children)):
            raise fl.FeatureError("account_layout")
        positions.extend(children)
    return [roots[0], *(view["by_guid"][amounts["guid"][i]] for i in positions)]


def _account_mirror(info, kind, inv):
    key = info["statStashBase"] if kind == "stash" else info["statBases"].get(kind)
    return [value for base, owner, value in zip(info["statIds"], info["statChars"], info["stats"], strict=True)
            if base == key and owner == inv + 1]


def _account_warning(info, item, ledger_value):
    kind, inv, amount = (item[key] for key in ("kind", "inv", "value"))
    warnings = []
    if ledger_value is not None and ledger_value != amount:
        warnings.append("The account amount and ledger differ.")
    if kind in ("bank", "pending"):
        bank = next((x for x in info["items"] if x["kind"] == "bank" and x["inv"] == inv), None)
        spendable = bank["spendable"] if bank else 0
        pending = info["pending_qty"].get(inv, 0)
        if _account_mirror(info, "checking", inv) != [spendable + pending]:
            warnings.append("The saved checking stat differs from checking plus pending deposits.")
    elif kind == "savings":
        if any(_account_mirror(info, "savings", i) != [amount] for i in range(len(PEOPLE))):
            warnings.append("A saved savings stat differs from the account amount.")
    elif not any(_account_mirror(info, "stash", i) == [amount] for i in range(len(PEOPLE))):
        warnings.append("No saved stash stat matches the account amount.")
    if amount > item["max"]:
        warnings.append("The current amount exceeds the ordinary checking limit." if kind=="bank" else "The current amount exceeds the supported edit limit.")
    return " ".join(warnings)


def _account_state(data):
    save = fl.Save(data)
    if any(sum(entry[0] == section for entry in save.ents) != 1 for section in (money.SEC_INV, fl.STATS)):
        raise fl.FeatureError("account_layout")
    _, inventories = guns._inventories(save.text(money.SEC_INV))
    info = money.scan(data)
    state = {}
    counts = Counter(zip(info["statIds"], info["statChars"], strict=True))
    for kind in ACCOUNT_LABELS:
        matches = [item for item in info["items"] if item["kind"] == kind]
        if not matches:
            if kind == "pending":
                observed = [(inv, val) for inv, val in info["pending_qty"].items() if type(val) is int and val >= 0]
                if len(observed) == 1:
                    inv, value = observed[0]
                    item = dict(kind=kind, inv=inv, value=value)
                    try:
                        _account_layout(save, inventories[inv], item)
                    except WALLET_READ_ERRORS:
                        continue
                    state[kind] = dict(item=item, editable=False, warning="",
                                       hint="No verified checking account or ledger can be matched to these deposits.")
            continue
        item = matches[0]
        if len(matches) != 1:
            state[kind] = dict(item=dict(item, value="Unavailable"), editable=False, warning="",
                               hint="Multiple saved rows claim this account.")
            continue
        try:
            if (type(item["value"]) is not int or item["value"] < 0 or type(item["max"]) is not int
                    or not 0 < item["max"] < 2**31):
                raise fl.FeatureError("account_layout")
            layout = _account_layout(save, inventories[item["inv"]], item)
            ledger_value, ledger_rows = (_account_ledger(save, info, kind, include_records=True)
                                         if kind in LEDGER_LISTS else (None, None))
            if kind in ("bank", "pending"):
                relevant = (info["statBases"]["checking"], info["statBases"]["combined"])
                mirrors = ((base, item["inv"] + 1) for base in relevant)
            elif kind == "savings":
                relevant = info["statBases"]["savings"]
                mirrors = ((base, owner) for base, owner in counts if base == relevant)
                if any(base == relevant and owner not in (1, 2) for base, owner in counts):
                    raise fl.FeatureError("account_layout")
            else:
                relevant = (info["statStashBase"], info["statBases"]["combined"])
                mirrors = ((base, owner) for base in relevant for owner in (1, 2))
            mirrors = set(mirrors)
            if any(base is not None and counts[base, owner] > 1 for base, owner in mirrors):
                raise fl.FeatureError("account_layout")
            linked = [(base, owner, value) for base, owner, value in
                      zip(info["statIds"], info["statChars"], info["stats"], strict=True) if (base, owner) in mirrors]
            if any(type(value) is not int or not -(2**63) <= value < 2**63 for _, _, value in linked):
                raise fl.FeatureError("account_layout")
            related_balances = ([(other["kind"], other["value"], other.get("spendable"), other["max"])
                                 for other in info["items"] if other["inv"] == item["inv"] and
                                 other["kind"] in ("bank", "pending")] if kind in ("bank", "pending") else [])
            fingerprint = hashlib.sha256(json.dumps(
                [layout, ledger_rows, linked, related_balances], sort_keys=True, separators=(",", ":")
            ).encode("ascii")).hexdigest()
            state[kind] = dict(item=item, editable=True, warning=_account_warning(info, item, ledger_value),
                               hint="", fingerprint=fingerprint)
        except WALLET_READ_ERRORS:
            state[kind] = dict(item=item, editable=False, warning="", hint="The account layout or ledger could not be verified.")
    return save, info, state


def account_rows(data):
    """Read shared accounts without using personal wallet amounts as substitutes."""
    try:
        _, _, state = _account_state(data)
    except WALLET_READ_ERRORS:
        return []
    result = []
    for kind, account in state.items():
        item = account["item"]
        label = ACCOUNT_LABELS[kind]
        field = dict(label="Shared", value=item["value"], type="integer", unit="money",
                     accountKind=kind, recordName=label, hint=account["hint"])
        if account["warning"]:
            field["accountWarning"] = account["warning"]
        if account["editable"]:
            field.update(mode="character", section=SECTION, path=f"/character/shared/{kind}", minimum=0,
                         maximum=item["max"], expected=[item["inv"], item["idx"], item["value"], item["max"], account["fingerprint"]])
            if kind=="bank":
                rewrite=bool(item["stacks"] or item["extraRows"] or item["foreignBoxes"])
                field["checkingStackInfo"]={key:item[key] for key in ("tier","stacks","extraRows","spendable","stuck","foreignBoxes","maxStacks","stackCap")}
                field["stackRewriteRequired"]=rewrite
                if 0<item["maxStacks"]<2**31 and (rewrite or item["maxStacks"]>item["max"]):
                    # Preserve the regular field and require a distinct explicit stack edit.
                    values=money._inventory(fl.Save(data).text(money.SEC_INV),item["inv"])
                    quantities=[(values["guid"][pos],values["qty"][pos]) for box in money._account(values,"bank") for pos in box["rows"]]
                    digest=hashlib.sha256(json.dumps(quantities,separators=(",",":")).encode("ascii")).hexdigest()
                    field["checkingStackControl"]=dict(field,checkingStackInfo=field["checkingStackInfo"],checkingStack=True,
                        path="/character/shared/bankStacks",recordName="BuckMe checking · Stack edit",maximum=item["maxStacks"],
                        expected=[*field["expected"],item["maxStacks"],item["stacks"],item["extraRows"],digest])
        else:
            field["readOnly"] = True
        result.append(dict(label=label, description="", sectionName="Wallet", accountKind=kind, values=[field]))
    return result



def wallet_counter_rows(data):
    """Expose the four explicit stored counters independently of the balances."""
    from category_views import duplicate_stat_keys
    from editor import SaveEditor

    try:
        save = fl.Save(data)
        if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
            return []
        text = save.text(fl.STATS)
        stats = fl.Stats(text)
        duplicates = duplicate_stat_keys(stats)
        outer, section = savedit.STAT_PATH
        root = json.loads(text)[outer][section]
    except WALLET_READ_ERRORS:
        return []

    records = []
    for base, label in WALLET_COUNTERS.items():
        values = []
        for inv, who in enumerate(PEOPLE):
            identity = (fl.h(base), 0, fl.h(levels.OWNER[who]))
            stat = stats.row(*identity)
            if (identity in duplicates or not stat or stat["group"] != savedit.MONEY_GROUP
                    or stat["type"] != "int64" or stat["owner"] != inv + 1 or stat["qual"] != 0):
                continue
            value = stat["value"]
            if type(value) is not int or not -(1 << 63) <= value <= WALLET_COUNTER_MAX:
                continue
            source = SaveEditor._stat_value_path(root, stat["group"], stat["row"])
            value = str(value)
            values.append(dict(label=who.title(), recordName=label, walletCounter=base, mode="character",
                               section=SECTION, type="integer", gameType="int64", unit="money", value=value,
                               path=f"/character/{who}/{base}", sourcePath=source, minimum="0",
                               maximum=str(WALLET_COUNTER_MAX), expected=[base, who, source, value]))
        if values:
            records.append(dict(label=label, description="Stored counter override", sectionName="Wallet",
                                walletCounter=base, values=values))
    return records


def _write_stored_counters(data, targets, before, error, counter_rows, kind):
    try:
        save = fl.Save(data)
        text = save.text(fl.STATS)
        current = {item["path"]: item for row in counter_rows(data) for item in row["values"]}
        replacement = []
        for path, target in targets.items():
            field = current.get(path)
            if not field or field["expected"][:-1] != before[path]["expected"][:-1]:
                raise fl.FeatureError("counter_layout")
            if field.get("trainingCounter") and not field["linkedLevel"] and field["value"] != before[path]["value"]:
                raise fl.FeatureError("counter_layout")
            if field["value"] == target:
                continue
            *parts, index = field["sourcePath"].strip("/").split("/")
            start, _ = fl.walk(text, *parts)
            first, last = fl.elements(text, start)[int(index)]
            if text[first:last] != str(field["value"]).encode("ascii"):
                raise fl.FeatureError("counter_verify")
            replacement.append((first, last, str(target).encode("ascii")))
        if not replacement:
            return data
        for first, last, token in sorted(replacement, reverse=True):
            text = text[:first] + token + text[last:]
        save.set_text(fl.STATS, text)
        built = save.build()
        checked = {item["path"]: item for row in counter_rows(built) for item in row["values"]}
        if current.keys() != checked.keys() or any(
                checked[path]["expected"][:-1] != item["expected"][:-1]
                or checked[path]["value"] != targets.get(path, item["value"]) for path, item in current.items()):
            raise fl.FeatureError("counter_verify")
        return built
    except WALLET_READ_ERRORS:
        raise error("write_failed", f"The stored {kind} counter edit did not verify.") from None

def _account_amounts(info):
    return {kind: sorted((item["inv"], item["value"]) for item in info["items"] if item["kind"] == kind)
            for kind in ACCOUNT_LABELS}



def _register_account_rows(before, after, inv):
    """Reserve cross-character GUIDs for rows the money engine just registered."""
    old_text, text = (save.text(money.SEC_INV) for save in (before, after))
    old = money._inventory(old_text, inv)
    new = money._inventory(text, inv)
    _, inventories = guns._inventories(old_text)
    other = set().union(*(money._inventory(old_text, i)["used"] for i in range(len(inventories)) if i != inv))
    original_count = len(old["guid"])
    if new["guid"][:original_count] != old["guid"] or new["parents"][:len(old["parents"])] != old["parents"]:
        raise fl.FeatureError("account_verify")
    created = new["guid"][original_count:]
    if len(set(new["guid"])) != len(new["guid"]) or set(created) & old["used"]:
        raise fl.FeatureError("account_verify")
    if not set(created) & other:
        return after.orig
    reserved = dict(new, used=set(new["used"]) | other)
    changes = {guid: money._fresh_guid(reserved) for guid in created if guid in other}
    for key, column in ((money.K_GUID, "guid"), (money.K_PARENTS, "parents")):
        replacements = {index: (guid, changes[guid]) for index, guid in enumerate(new[column]) if guid in changes}
        if replacements:
            end = money._array_end(text, inv, key)
            text = money._set_many(text, (text.rindex(b"[", 0, end) + 1, end), replacements)
    registered = money._inventory(text, inv)
    for column, values in new.items():
        if column in ("guid", "parents"):
            values = [changes.get(guid, guid) for guid in values]
        if column != "used" and registered[column] != values:
            raise fl.FeatureError("account_verify")
    after.set_text(money.SEC_INV, text)
    return after.build()


def _verify_account_mirrors(info, checked, item, target):
    kind, inv, old = (item[key] for key in ("kind", "inv", "value"))
    for owner in range(len(PEOPLE)):
        combined = _account_mirror(checked, "combined", owner)
        if combined != _account_mirror(info, "combined", owner) and any(
                type(value) is not int or not 0 <= value <= WALLET_COUNTER_MAX for value in combined):
            raise fl.FeatureError("account_verify")
        for mirror in ("cash", "checking", "savings", "stash"):
            values = _account_mirror(info, mirror, owner)
            if kind == mirror and kind in ("savings", "stash"):
                values = [target if value == old else value for value in values]
            elif mirror == "checking" and owner == inv and kind in ("bank", "pending"):
                if kind == "bank":
                    spend = item["spendable"]
                    pending = info["pending_qty"].get(inv, 0)
                    bases = {old: old, spend: spend, old + pending: old, spend + pending: spend}
                    values = [value - bases[value] + target if value in bases else value for value in values]
                else:
                    bank = next((other for other in info["items"] if other["kind"] == "bank" and other["inv"] == inv), None)
                    expected = {bank[key] + old for key in ("value", "spendable", "max")} if bank else {old}
                    values = [value - old + target if value in expected and value >= old else value for value in values]
            if any(type(value) is not int or not -(1 << 63) <= value <= WALLET_COUNTER_MAX for value in values):
                raise fl.FeatureError("account_verify")
            if _account_mirror(checked, mirror, owner) != values:
                raise fl.FeatureError("account_verify")

def _apply_account(data, kind, target, error, *, stacks=False):
    try:
        before, info, state = _account_state(data)
        current = state.get(kind)
        if not current or not current["editable"]:
            raise error("not_editable", "This shared account could not be verified.")
        item = current["item"]
        limit=item["maxStacks"] if stacks else item["max"]
        if target > limit:
            raise error("out_of_range", "The shared account limit changed.")
        if kind=="bank" and not stacks and (item["stacks"] or item["extraRows"] or item["foreignBoxes"]) and target!=item["value"]:
            raise error("bad_value", "Review and choose the checking stack edit before rewriting existing rows.")
        if target == item["value"]:
            return data
        inv = item["inv"]
        built, _ = money.patch(data, [dict(inv=inv, idx=item["idx"], value=item["value"], newValue=target, stacks=stacks)])
        built = _register_account_rows(before, fl.Save(built), inv)
        after, checked, _ = _account_state(built)
        _verify_account_mirrors(info, checked, item, target)
        expected = _account_amounts(info)
        expected[kind] = [(inv, target)]
        if _account_amounts(checked) != expected:
            raise fl.FeatureError("account_verify")
        if kind in LEDGER_LISTS and _account_ledger(after, checked, kind) != target:
            raise fl.FeatureError("account_verify")
        old_text, new_text = (save.text(money.SEC_INV) for save in (before, after))
        _, old_inventories = guns._inventories(old_text)
        _, new_inventories = guns._inventories(new_text)
        if len(old_inventories) != len(new_inventories) or any(
                a != b for i, (a, b) in enumerate(zip(old_inventories, new_inventories, strict=True)) if i != inv):
            raise fl.FeatureError("account_verify")
        old_view = guns._view(old_inventories[inv], PEOPLE[inv])
        new_view = guns._view(new_inventories[inv], PEOPLE[inv])
        minted = new_view["by_guid"].keys() - old_view["by_guid"].keys()
        if any(minted & money._inventory(old_text, i)["used"] for i in range(len(old_inventories)) if i != inv):
            raise fl.FeatureError("account_verify")
        if stacks:
            old_values,new_values=(money._inventory(text,inv) for text in (old_text,new_text))
            bank_rows={pos for box in money._account(old_values,"bank") for pos in box["rows"]}
            if (any(new_view["by_guid"].get(guid)!=row for guid,row in old_view["by_guid"].items()) or
                    any(value!=new_values["qty"][pos] for pos,value in enumerate(old_values["qty"]) if pos not in bank_rows)):
                raise fl.FeatureError("account_verify")
            bank=next(row for row in checked["items"] if row["kind"]=="bank")
            if bank["value"]!=target or bank["stuck"] or bank["stacks"]<item["stacks"]:
                raise fl.FeatureError("account_verify")
            new_bank_rows={new_values["guid"][pos] for box in money._account(new_values,"bank") for pos in box["rows"]}
            if not minted<=new_bank_rows:
                raise fl.FeatureError("account_verify")
            # The engine only rewrites a counter when its old value matches
            # a recognized account basis. Preserve unmatched counters exactly.
            old,spend,pending=item["value"],item["spendable"],info["pending_qty"].get(inv,0)
            checking=_account_mirror(info,"checking",inv)
            candidates=((spend+pending,spend),(old+pending,old),(spend,spend),(old,old))
            basis=next((basis for observed,basis in candidates if checking==[observed]),None)
            combined=_account_mirror(info,"combined",inv)
            expected=[]
            for value in combined:
                amount=basis if basis is not None else old if value>=old+pending else spend
                expected.append(value-amount+target if value>=spend and value>=amount else value)
            if _account_mirror(checked,"combined",inv)!=expected:
                raise fl.FeatureError("account_verify")
            if any(a!=b for entry,a,b in zip(before.ents,before.secs,after.secs,strict=True)
                   if entry[0] not in (money.SEC_INV,money.SEC_LEDGER,fl.STATS)):
                raise fl.FeatureError("account_verify")
        return built
    except WALLET_READ_ERRORS:
        raise error("write_failed", "The shared account change did not verify. Wallet unchanged.") from None


def fields(data):
    controls = {}
    for row in rows(data):
        for field in row["values"]:
            if "path" in field:
                controls[field["path"]] = field
            meter = field.get("trainingMeter")
            if meter and "path" in meter:
                controls[meter["path"]] = meter
            points = field.get("trainingPointControl")
            if points and "path" in points:
                controls[points["path"]] = points
            for counter in field.get("trainingHistory", []):
                controls[counter["path"]] = counter
            stack=field.get("checkingStackControl")
            if stack:
                controls[stack["path"]]=stack
    return controls


def set_attributes(data, edits):
    # player.apply only raises all skills together. Use the engine's per-slot
    # allowlist and byte-preserving typed setter for individual changes.
    save = fl.Save(data)
    text = save.text(player.CHAR)
    for who, key, value in edits:
        obj, tokens = player._attributes(text, player._sets(text, player._root(text))[who])
        slot = ATTRIBUTES[key]
        low, high = player.attribute_rule(text, ["$data", slot])
        if not low <= value <= high:
            raise fl.FeatureError("out_of_range")
        text = fl.typed_set(text, obj, slot, tokens[slot], str(value).encode("ascii"))
    save.set_text(player.CHAR, text)
    return save.build()


def update(editor, section, path, value, expected, error):
    if section != SECTION:
        raise error("bad_value", "Invalid character section")
    if path != "/character/batch":
        value, expected = {path: value}, {path: expected}
    data = editor.working_path.read_bytes()
    before = fields(data)
    if (not isinstance(value, dict) or not isinstance(expected, dict) or not value
            or value.keys() != expected.keys() or not value.keys() <= before.keys()):
        raise error("bad_value", "Unsupported character field")
    caps, gym, person, attrs, targets, world_changes, accounts = {}, {}, {}, [], {}, {}, {}
    stack_edit="/character/shared/bankStacks" in value
    if stack_edit and "/character/shared/bank" in value:
        raise error("bad_value", "Choose either regular checking or checking stack editing.")
    counters = {}
    meters = {}
    points = {}
    history = {}
    vest_amounts = {}
    for name, raw in value.items():
        cell = before[name]
        if expected[name] != cell["expected"]:
            raise error("stale_field", "Reload Character to see the latest values")
        if cell.get("walletCounter"):
            if type(raw) is not str or re.fullmatch(r"[0-9]+", raw) is None:
                raise error("bad_value", "Enter the stored counter as whole decimal digits.")
            digits = raw.lstrip("0") or "0"
            if len(digits) > 19 or int(digits) > WALLET_COUNTER_MAX:
                raise error("out_of_range", f"Choose a value from 0 to {WALLET_COUNTER_MAX}.")
            counters[name] = digits
            continue
        if cell.get("trainingSession") and type(raw) not in (str, int):
            raise error("bad_value", "Enter a whole number of training sessions.")
        if cell.get("trainingCounter") and type(raw) not in (str, int):
            raise error("bad_value", "Enter a whole number for the saved training counter.")
        if cell.get("trainingPoints") and type(raw) not in (str, int):
            raise error("bad_value", "Enter a whole number of training points.")
        if type(raw) not in (str, int, float):
            raise error("bad_value", "Enter a number")
        _, _, who, key = name.split("/")
        n = editor._coerce(raw, 0.0 if cell["type"] == "number" else 0)
        if not cell["minimum"] <= n <= cell["maximum"]:
            raise error("out_of_range", f"Choose a value from {cell['minimum']} to {cell['maximum']}")
        if cell.get("trainingSession"):
            meters[name] = n
            continue
        if cell.get("trainingPoints"):
            points[name] = n
            continue
        if cell.get("trainingCounter"):
            history[name] = n
            continue
        targets[name] = n
        if key == "cash":
            continue
        if key=="bankStacks":
            accounts["bank"]=n
            continue
        if key in ACCOUNT_LABELS:
            accounts[key] = n
            continue
        if key in growth.CAPACITY:
            caps.setdefault(who, {})[key] = n
        elif key in TRAINING or key == "weight":
            gym.setdefault(who, {})[key] = n - 1
        elif key == "repair":
            if not cell["available"] or n != 1:
                raise error("bad_value", "No body repair available")
            gym.setdefault(who, {})["body"] = cell["expected"]["pick"]
        elif key == "health":
            world_changes["health"] = n
            targets[name] = float(world.je.fmt_float(n))
        elif key == "armour":
            if n != 1 or cell["amount"] >= cell["limit"]:
                raise error("bad_value", "No armour to fill")
            world_changes["armour"] = "full"
        elif key == "vestArmour":
            vest_amounts[who] = n
            targets[name] = float(world.je.fmt_float(n))
        elif key == "vest":
            vest = cell["vest"]
            if not {1:vest["canWear"], 2:vest["canRemove"], 3:vest["state"] == "can_add"}.get(n):
                raise error("bad_value", "Vest action unavailable")
            person.setdefault(who, {})[{1:"wearVest", 2:"removeVest", 3:"vest"}[n]] = True
        elif key in ATTRIBUTES:
            attrs.append((who, key, n))
        elif key == "love":
            person["relationship"] = n
        else:
            person.setdefault(who, {})[key] = n
            if key == "profile":
                targets[name] = float(player.profile_token(n))
    for who, choices in gym.items():
        strength = before[f"/character/{who}/muscle"]
        if choices.get("weight") and choices.get("muscle", strength["value"] - 1) == strength["maximum"] - 1:
            raise error("bad_value", "Top strength requires weight level 1")
        if "body" in choices and ("muscle" in choices or "weight" in choices):
            raise error("bad_value", "Apply body repair separately from strength and weight")
    if "armour" in world_changes and any(person.get(w, {}).get("removeVest") for w in PEOPLE):
        raise error("bad_value", "Choose either armour refill or vest removal")
    if vest_amounts and ("armour" in world_changes or any(f"/character/{who}/vest" in value for who in vest_amounts)):
        raise error("bad_value","Apply an individual vest armour edit separately from filling both vests or changing that vest.")
    built = data
    cash_changes = []
    for path, target in targets.items():
        if not path.endswith("/cash"):
            continue
        who = path.split("/")[2]
        current = before[path]
        index, old, combined = current["expected"]
        if combined + target - old >= 2**63:
            raise error("out_of_range", "The linked cash total would exceed its saved range.")
        if current.get("emptyWallet"):
            if not target:
                continue
            try:
                built, index = _insert_wallet_cash(built, who, current["expected"])
            except WALLET_READ_ERRORS:
                raise error("not_editable", "The empty wallet could not be safely initialized.") from None
        cash_changes.append(dict(inv=PEOPLE.index(who), idx=index, value=old, newValue=target))
    if cash_changes:
        built, _ = money.patch(built, cash_changes)
    if accounts:
        ready = _wallet_states(built)
        for path, target in targets.items():
            if path.endswith("/cash"):
                who = path.split("/")[2]
                _, old, total = before[path]["expected"]
                state = ready[who]
                if (state["amount"] != target or state["pocket"] != target or not state["expected"]
                        or state["expected"][2] != total + target - old):
                    raise error("write_failed", "Verify personal cash and its mirrors before editing shared accounts.")
        for kind in ACCOUNT_LABELS:
            if kind in accounts:
                built = _apply_account(built, kind, accounts[kind], error, stacks=stack_edit and kind=="bank")
        after_accounts = _wallet_states(built)
        if any((ready[who]["amount"], ready[who]["pocket"]) != (after_accounts[who]["amount"], after_accounts[who]["pocket"])
               for who in PEOPLE):
            raise error("write_failed", "A shared account change affected personal cash. Wallet unchanged.")
    for module, choices in ((growth, caps), (levels, gym), (player, person)):
        if choices:
            built, _ = module.apply(built, choices)
    if attrs:
        built = set_attributes(built, attrs)
    if world_changes:
        built, _ = world.apply(built, world_changes)
    if vest_amounts:
        built = _write_vest_amounts(built,vest_amounts,before,error)
    after = fields(built)
    for name, target in targets.items():
        cell = after.get(name, {})
        if name.endswith("/vest"):
            vest = cell.get("vest", {})
            if vest.get("state") != {1:"worn", 2:"no_vest", 3:"stored"}[target]:
                raise error("write_failed", "Vest verification failed")
        elif name.endswith("/armour"):
            if cell["amount"] < cell["limit"]:
                raise error("write_failed", "Armour verification failed")
        elif name.endswith("/repair"):
            if cell["available"] or not cell["known"]:
                raise error("write_failed", "Body repair verification failed")
        elif name.endswith("/cash"):
            _, old, total = before[name]["expected"]
            if (cell.get("value") != target or
                    (not accounts and cell["expected"][2] != total + target - old)):
                raise error("write_failed", "Wallet and linked totals disagree")
        elif name.endswith("/bankStacks"):
            if after.get("/character/shared/bank",{}).get("value")!=target:
                raise error("write_failed", "The stacked checking amount did not verify.")
        elif name.rsplit("/", 1)[-1] in accounts:
            if cell.get("value") != target:
                raise error("write_failed", "The shared account amount did not verify.")
        elif cell.get("value") != target:
            raise error("write_failed", "Character verification failed")
        if name.split("/")[-1] in growth.CAPACITY and after[name]["expected"] != [target]*4:
            raise error("write_failed", "Capacity copies differ")
    if meters:
        built = _write_training_meters(built, meters, before, error)
        targets.update(meters)
    if counters:
        built = _write_stored_counters(built, counters, before, error, wallet_counter_rows, "wallet")
        targets.update(counters)
    if history:
        built = _write_stored_counters(built, history, before, error, training_counter_rows, "training")
        targets.update(history)
    if points:
        built = _write_training_points(built, points, before, error)
        targets.update(points)
    if built == data:
        return {"changed": False, "value": value}
    editor._commit(built, section, path, "Character", {k: before[k]["value"] for k in targets}, targets)
    return {"changed": True, "value": value, "history": editor._history[-1]}
