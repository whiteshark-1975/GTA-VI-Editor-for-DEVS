"""Character comparison and atomic edits on the working copy."""
import featurelib as fl
import growth
import levels
import money
import player
import world


SECTION = "22a87829"
PEOPLE = ("lucia", "jason")
TRAINING = {"muscle": "Strength", "cardio": "Cardio", "focus": "Focus"}
ATTRIBUTES = {"meter": player.METER_SLOT, **{
    f"skill{i}": slot for i, slot in enumerate(player.SKILL_SLOTS, 1)}}


def training_records(data):
    """Keep the saved levels separate from progress, counters and appearance."""
    save, physique, stats = levels._load(data)
    looks = levels._looks(save)
    for who in PEOPLE:
        for key, title in {**TRAINING, "weight": "Weight"}.items():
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
            if key in levels.KEEP_COUNTS:
                for stat, label in (("numlevelups", "Level ups"), ("numleveldowns", "Level downs")):
                    value = stats.value(stat, key, owner)
                    if type(value) is int:
                        fields[label] = value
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
        result[-1]["values"].append(dict(label=label, type="number" if key in ("profile", "health") else "integer",
            value=value, minimum=low, maximum=high, expected=value if snapshot is None else snapshot,
            mode="character", section=SECTION, path=f"/character/{who}/{key}", hint=note))

    rel = profile["relationship"]
    row("Love", "Relationship", "Shared score · Relationship level " + str(rel.get("level", "unknown")) +
        (" · Story locked" if rel.get("problem") else ""))
    cell("shared", "love", rel.get("value"), rel.get("lowerCap"), None if rel.get("problem") else rel.get("cap"),
         [rel.get(k) for k in ("value", "lowerCap", "cap", "locked", "disabled")])
    current = world.read(data)
    row("Health", "Current health", "Active character · Above 100 is boosted health")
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
    row("Special meter", "Capacities", "Current charge")
    for who in PEOPLE:
        cell(who, "meter", people[who]["meter"], 0, player.METER_FULL)
    for key, title in TRAINING.items():
        row(title, "Training", "Top strength sets weight to level 1" if key == "muscle" else "Level")
        for who in PEOPLE:
            c = bodies[who]["levels"].get(key)
            if not c:
                cell(who, key, None)
                continue
            cell(who, key, c["value"] + 1, 1, c["max"] + 1,
                 [c["value"], c["stat"], c.get("progress"), bodies[who]["weight"] if key == "muscle" else None])
    row("Weight", "Training", "Body weight · Excluded from Max")
    for who in PEOPLE:
        weight = bodies[who]["weight"] or {}
        cell(who, "weight", weight["value"] + 1 if weight else None, 1, training["weightMax"] + 1 if training["weightOffered"] else None,
             [weight, bodies[who]["levels"].get("muscle", {}).get("value")])
    row("Repair body", "Body", "Restore matching strength, body and weight records")
    for who in PEOPLE:
        body = bodies[who]["body"]
        cell(who, "repair", 0, 0, 1, body)
        result[-1]["values"][-1].update(available=bool(body and body["needsRepair"]), known=bool(body))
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
    for i in range(1, len(player.SKILL_SLOTS)+1):
        row(f"Skill {i}", "Skills", "Individual skill name unverified")
        for who in PEOPLE:
            skills = people[who]["skills"]
            cell(who, f"skill{i}", skills[i-1] if skills else None, 0, player.SKILL_MAX)
    row("Vest", "Armour", "Wearing or removing a vest changes the saved outfit")
    for who in PEOPLE:
        vest = people[who]["vest"]
        cell(who, "vest", 0, 0, 3, vest)
        result[-1]["values"][-1]["vest"] = vest
    if not include_wallet:
        return result
    row("Cash on hand", "Wallet", "Personal cash and linked totals")
    for who,amount,limit,expected,note in wallets(data):
        cell(who,"cash",amount,0,limit,expected,note)
        if limit is not None:
            result[-1]["values"][-1].update(unit="money", recordName="Cash on hand")
    return result


def wallets(data):
    """Keep wallet identity and mirror checks identical for editing and comparison."""
    try:
        info = money.scan(data)
    except money.SaveError:
        info = None
    for inv, who in enumerate(PEOPLE):
        accounts = [i for i in info["items"] if i["kind"] == "cash" and i["inv"] == inv] if info else []
        if len(accounts) != 1:
            yield who,None,None,None,"No unique wallet row in this save"
            continue
        account = accounts[0]
        mirrors = [[v for sid, owner, v in zip(info["statIds"], info["statChars"], info["stats"])
                    if sid == info["statBases"].get(key) and owner == inv+1] for key in ("cash", "combined")]
        amount = account["value"]
        if mirrors[0] != [amount] or len(mirrors[1]) != 1 or not 0 <= amount <= account["max"]:
            yield who,amount,None,None,"Check wallet and stats before editing"
            continue
        yield who,amount,account["max"],[account["idx"], amount, mirrors[1][0]],""


def fields(data):
    return {v["path"]: v for r in rows(data) for v in r["values"] if "path" in v}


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
    caps, gym, person, attrs, targets, world_changes = {}, {}, {}, [], {}, {}
    for name, raw in value.items():
        cell = before[name]
        if expected[name] != cell["expected"]:
            raise error("stale_field", "Reload Character to see the latest values")
        if type(raw) not in (str, int, float):
            raise error("bad_value", "Enter a number")
        _, _, who, key = name.split("/")
        n = editor._coerce(raw, 0.0 if cell["type"] == "number" else 0)
        if not cell["minimum"] <= n <= cell["maximum"]:
            raise error("out_of_range", f"Choose a value from {cell['minimum']} to {cell['maximum']}")
        targets[name] = n
        if key == "cash":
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
    built = data
    wallets = [dict(inv=PEOPLE.index(path.split("/")[2]), idx=before[path]["expected"][0],
                    value=before[path]["value"], newValue=target)
               for path, target in targets.items() if path.endswith("/cash")]
    if wallets:
        built, _ = money.patch(data, wallets)
    for module, choices in ((growth, caps), (levels, gym), (player, person)):
        if choices:
            built, _ = module.apply(built, choices)
    if attrs:
        built = set_attributes(built, attrs)
    if world_changes:
        built, _ = world.apply(built, world_changes)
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
            if cell.get("value") != target or cell["expected"][2] != total + target - old:
                raise error("write_failed", "Wallet and linked totals disagree")
        elif cell.get("value") != target:
            raise error("write_failed", "Character verification failed")
        if name.split("/")[-1] in growth.CAPACITY and after[name]["expected"] != [target]*4:
            raise error("write_failed", "Capacity copies differ")
    if built == data:
        return {"changed": False, "value": value}
    editor._commit(built, section, path, "Character", {k: before[k]["value"] for k in targets}, targets)
    return {"changed": True, "value": value, "history": editor._history[-1]}
