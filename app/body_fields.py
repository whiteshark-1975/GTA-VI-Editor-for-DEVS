"""Character appearance edits. The player identity and the inventory stay unchanged."""
import charlooks as engine
import featurelib as fl
import alien_swap
from npc_pool import ROWS

# XENO 16.12.5 /npc/list entry 9001 and /data/parts.json, 17 Dec 2026.
# The separate eye mesh is linked to the head, not in the eight-piece recipe.
HEAD, EYES = "9e9cbab3", "fbe69f9e"
ALIEN = ("3c8adc48", "4e22597f", HEAD, "1c25d5e8", "86aeae58", "662732c6", "7e7874b5", "097a7d79")
WORN = f"{engine.WORN:08x}"
PIECE_NAMES = dict(zip(ALIEN, ("Alien legs and feet","Alien torso and arms","Alien head","Natural lashes",
                               "Eye covers","Leg hair","Teeth","Boxers")))
PIECE_NAMES[EYES] = "Alien eyes"


def piece_name(key, fallback):
    role = engine.ROLES.get(key)
    if key in PIECE_NAMES:
        return PIECE_NAMES[key]
    if fallback and fallback!="Unidentified piece":
        return fallback
    return role.title() if role else "Unidentified piece"


# Let the engine recognise the alien on read-back and allow restoration of Jason.
engine.ROLES.setdefault(HEAD, "head")
engine.ROLES.setdefault(EYES, "eyes")
for kit in ALIEN[:-1]:
    engine._PRESET_KITS.setdefault(kit, "face" if kit in (HEAD,"1c25d5e8","86aeae58","7e7874b5") else "body")
POOL = {}
for code, who, category, label, head, words, reason in ROWS:
    if not reason:
        engine.ROLES.setdefault(head,"head")
        POOL[code] = (who, head, words)


def snapshot(data, who, original):
    info = engine.read(data)
    status = info["characters"][who]
    if status["problem"]:
        return dict(problem="Appearance records unavailable for this character.")
    selected = status["now"]
    base = info if original == data else engine.read(original, lazy=True)
    backup = base["characters"][who]["own"]
    can_restore = bool(backup and WORN in backup["records"])
    options = []
    text = fl.Save(data).text(engine.LOOKS)
    worn_state = engine.worn_state(text,who)
    active = worn_state["kits"]
    worn = " ".join(k+s for k,s in active[1]) if active and active[1] else ""
    pool_match = next((code for code,(person,_,words) in POOL.items()
                       if person==who and words==worn),None)
    if who == "jason":
        recs = engine.records(text, who)
        heads = {k for _,_,kits in recs for k,_ in kits}
        if HEAD in heads:
            selected = "alien_eyes" if EYES in heads else "alien"
        if HEAD in heads and alien_swap.matches(data):
            selected = "alien_reference"
        ready = all(worn_state["ptr"].get(k,(None,None))[1]==WORN for k in (engine.K_ACTIVE,engine.K_LAST))
        options.append(dict(id="alien_reference",name="Alien · Colonies reference",category="Alien",parts=["full"],
                            blocked=not ready or selected!="own",
                            reason="Use Jason’s regular active outfit." if not ready else "Restore the original look first."))
        for code, name in (("alien","Alien · eight-piece variant"),("alien_eyes","Alien · separate eye mesh")):
            options.append(dict(id=code, name=name, category="Alien", parts=["full"],
                                blocked=selected=="alien_reference" or selected!="own" and HEAD not in heads))
    selected = pool_match or selected
    for p in info["presets"][who]:
        parts = [g for g in p["parts"] if g!="outfit" or p.get("confirmed")]
        if not parts:
            continue
        category = "Community" if p.get("confirmed") else "People" if p["kind"]=="people" else "Cast"
        options.append(dict(id=p["id"], name=p["name"], parts=parts, category=category,
                            blocked=bool(pool_match) or selected in ("alien","alien_eyes","alien_reference")))
    for code,person,category,label,_,_,reason in ROWS:
        if person!=who:
            continue
        if code=="npc-9001":
            continue
        if not reason and selected!="own" and not pool_match and selected not in ("alien","alien_eyes"):
            reason="Restore the original appearance first"
        options.append(dict(id=code,name=label,category=category,parts=["full"],pool=True,
                            blocked=bool(reason),reason=reason))
    name = next((p["name"] for p in options if p["id"]==selected), None)
    changed = selected!="own" or (backup and status["own"] and backup["records"]!=status["own"]["records"])
    return dict(name=name or (who.title() if selected=="own" else "Mixed appearance"),
                options=options, restore=bool(can_restore and changed), records=len(status["records"]))


def full_choice(data, who, parts, look):
    text = fl.Save(data).text(engine.LOOKS)
    records = engine.records(text, who)
    worn = engine.worn_state(text, who)
    if not records or not worn["kits"] or len(worn["ptr"])!=2:
        raise fl.FeatureError("looks_layout")
    target = {}
    for sl,_,kits in records:
        kept = [list(x) for x in engine.kept(who,kits)]
        target[f"{sl:08x}"] = kept + look
    target[WORN] = parts
    return dict(restore=dict(records=target, worn=dict(active=WORN,last=WORN)))


def alien_choice(data, eyes):
    keys = list(ALIEN)
    if eyes:
        keys.insert(3,EYES)
    # Keep unrelated kits. Use the same covered outfit as the reference entry.
    parts = [[k, engine.BASE] for k in keys]
    return full_choice(data,"jason",parts,parts[:-1])


def pool_choice(data, who, code):
    person, head, words = POOL[code]
    parts = [[k[:8],k[8:]] for k in words.split()]
    look = [p for p in parts if engine.group_of(who,p[0])]
    if person!=who or not engine.is_head(who,head) or not any(p[0]==head for p in look):
        raise fl.FeatureError("no_look")
    return full_choice(data,who,parts,look)


def apply(data, original, changes, error):
    plan = {"experimental": True}
    before = {}
    for field, change in changes.items():
        who = field.split("/")[0]
        if who not in engine.WHO or field!=who+"/body/look" or not isinstance(change,dict):
            raise error("bad_value","Apply body changes separately from clothing edits.")
        page = snapshot(data,who,original)
        before[field] = page.get("name")
        if change=={"restore":True} and page.get("restore"):
            if who=="jason" and alien_swap.matches(data):
                if len(changes)!=1 or alien_swap.apply(original)!=data:
                    raise error("bad_value","Other changes are present. Use Undo to return to the pre-swap copy.")
                return original,before
            plan[who] = dict(restore=engine.read(original,lazy=True)["characters"][who]["own"])
            continue
        item = next((x for x in page.get("options",[]) if x["id"]==change.get("preset")),None)
        parts = change.get("parts")
        if (not item or item.get("blocked") or not isinstance(parts,list) or not parts
                or any(p not in item["parts"] for p in parts) or set(change)!={"preset","parts"}):
            raise error("bad_value","Choose a compatible body and at least one available part.")
        if item["id"]=="alien_reference":
            if len(changes)!=1:
                raise error("bad_value","Apply the alien reference separately.")
            return alien_swap.apply(data),before
        if item.get("pool"):
            plan[who] = pool_choice(data,who,item["id"])
        elif item["category"]=="Alien":
            plan[who] = alien_choice(data,item["id"]=="alien_eyes")
        else:
            plan[who] = change
    out, log = engine.apply(data,plan)
    if not log or out == data:
        raise error("bad_value","The selected appearance is already in the save.")
    if any(entry.get("cacheSkipped") for entry in log):
        raise error("write_failed","The appearance cache could not be updated safely.")
    checked = engine.read(out,lazy=True)["characters"]
    for who in before:
        person = who.split("/")[0]
        if checked[person]["problem"]:
            raise error("write_failed","Appearance verification failed.")
    return out, before
