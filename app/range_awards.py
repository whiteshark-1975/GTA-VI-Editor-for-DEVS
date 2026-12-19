"""Selective shooting awards via Save Garage's rangerewards and guns helpers.
Uses the engine's all-gold gate. This is experimental and grants no inventory items.
"""
import json
import rangerewards as rr
import variant_fields
import range_access
from editor import EditorError


def exact_golds(save):
    import category_views as cv
    stats = rr.fl.Stats(save.text(rr.fl.STATS))
    duplicates=cv.duplicate_stat_keys(stats)
    keys={(t,r) for _,r,t in rr.A._courses()}
    return (len(keys)==42
            and range_access.unique(stats,duplicates,"shootingrangegoldmedals",0,rr.A.ST,"u32")
            and all(range_access.unique(stats,duplicates,"highestmedal",t,r,"u8")
                    and stats.value("highestmedal",t,r)==rr.A.GOLD for t,r in keys))


def gun_inventory(raw):
    try:
        inventory = variant_fields.fields(raw)
    except (rr.fl.FeatureError, KeyError, ValueError, IndexError, TypeError):
        inventory = {}
    result = {}
    for key, award in variant_fields.RANGE_HISTORY.items():
        item = f"{key:08x}"
        result[award] = {}
        for who in ("lucia","jason"):
            row = inventory.get(f"/variant_owner/{who}/{item}")
            result[award][who] = variant_fields.ownership(row)
    return result


def award_history(inventories):
    """Keep both characters when the same AwardId appears in each history."""
    history = {a: [] for a in rr.AWARDS}
    for who, _, index in rr.guns.CHARACTERS:
        entry = rr.guns._award_ids(inventories[index], missing_ok=True)
        if entry is None:
            raise rr.fl.FeatureError("range_rewards_layout")
        for award in set(entry[0]).intersection(history):
            history[award].append(who)
    return history


def inspect(raw):
    report = rr.read(raw)
    if report["problem"]:
        return dict(rows=[], reason="Range award records unavailable")
    save = rr.fl.Save(raw)
    history = award_history(rr.guns._inventories(save.text(rr.money.SEC_INV))[1])
    states = {uid: value for _, ids, flags in rr._blocks(save).values()
              for uid, value in zip(ids, flags)}
    who = None
    eligible = report["eligible"] and exact_golds(save)
    ownership = gun_inventory(raw)
    if eligible and report["canGive"]:
        try:
            who = rr.guns._active_character(raw)
        except rr.fl.FeatureError:
            pass
    rows = []
    for entry, (award, title, kind, ids) in zip(report["rewards"], rr.REWARDS, strict=True):
        assert entry["id"] == rr.fl.hexid(award)
        enabled = sum((states.get(uid, 0) & rr.FLAGS) == rr.FLAGS for uid in ids)
        name = title or "Unnamed tattoo pair"
        people = history[award]
        rows.append(dict(name=name, kind=kind, granted=entry["given"], recordedFor=people,
                         owner=people[0] if len(people)==1 else None,
                         enabled=enabled,total=len(ids),missing=sum(uid not in states for uid in ids),
                         inventory=ownership.get(award),
                         choice="Range award · "+name if who and not entry["given"] else None))
    reason = ("Requires 42 saved gold medals for experimental grants" if not eligible
              else "Active character unavailable" if report["canGive"] and not who else "")
    warnings = []
    if eligible:
        stats = rr.fl.Stats(save.text(rr.fl.STATS))
        for venue, course, tier in rr.A._courses():
            state = range_access.classify(stats, venue, course, tier)
            if state != "played":
                label = rr.A.RANGE_LABELS[course[len(venue):-len("range")]]
                detail = {"locked":"locked", "unplayed":"no finishes", "unknown":"access or finishes unclear"}[state]
                warnings.append(f"{venue.title()} · {label} · {tier.title()} · gold but {detail}")
    return dict(rows=rows, reason=reason, character=who, wraps=course_wraps(save,history),
                accessWarnings=warnings)


def apply(raw, names):
    """Filter the engine plan before writing. Retain every unselected ID and state."""
    selected = set(names)
    report = inspect(raw)
    who = report.get("character")
    awards = [a for row,(a,*_) in zip(report["rows"],rr.REWARDS) if row["choice"] and row["choice"] in selected]
    if not who or not names or len(awards)!=len(names):
        raise EditorError("protected", "Review the available range awards again.")
    save = rr.fl.Save(raw)
    gold, given, todo, _, raised, added = rr._plan(save)
    if gold != 42 or not set(awards).issubset(todo):
        raise EditorError("protected", "The shooting range prerequisites changed.")
    wanted = {u for a in awards for u in rr.AWARDS[a][1]}
    updates = {u:new for u,_,new in raised if u in wanted}
    inserts = [(u,b,v) for u,b,v in added if u in wanted]
    changed = {}
    for block,(n,ids,flags) in rr._blocks(save).items():
        keys = list(ids)
        values = [updates.get(u,old) for u,old in zip(ids,flags)]
        for u,b,v in inserts:
            if b!=block:
                continue
            at = next((i for i,x in enumerate(keys) if (x & 65535) > (u & 65535)),len(keys))
            keys.insert(at,u)
            values.insert(at,v)
        if keys!=ids or values!=flags:
            changed[block]=(n,keys,values)
    inv = rr.money.SEC_INV
    text = save.text(inv)
    _, inventories = rr.guns._inventories(text)
    views = {who:rr.guns._view(inventories[rr.guns.NTH[who]],who)}
    updated,_ = rr.guns._write_kits(text,inventories,views,{who:dict(rows=[],off=[],awards=awards)})
    save.set_text(inv,updated)
    expected = rr._write_lists(save,changed)
    expected[save.index(inv)] = json.loads(updated)
    result = save.build()
    rr.challenges._verify(raw,result,expected)
    checked = rr.fl.Save(result)
    expected_history = award_history(inventories)
    for award in awards:
        expected_history[award] = [who]
    actual = award_history(rr.guns._inventories(checked.text(inv))[1])
    flags = {u:v for _,ids,states in rr._blocks(checked).values() for u,v in zip(ids,states)}
    if actual != expected_history or any(flags.get(u,0)&rr.FLAGS != rr.FLAGS for u in wanted):
        raise EditorError("protected","Shooting award verification failed.")
    other = "Lucia" if who=="jason" else "Jason"
    effects = []
    if report["accessWarnings"]:
        effects.append("Gold medals conflict with course records. Awards leave access and finishes unchanged.")
        effects.extend(report["accessWarnings"])
    for row in report["rows"]:
        if row["choice"] not in selected:
            continue
        flags=("History only · All flags already enabled" if row["enabled"]==row["total"] else
               f"Flags enabled {row['enabled']} → {row['total']} of {row['total']}")
        effects.append(f"{row['name']} · Experimental award history · {who.title()} unrecorded → recorded"
                       f" · {other} unchanged · {flags}"
                       " · No weapons added")
    return result, effects

# Course associations are guide references, not proof of the reward transition.
# https://www.keengamer.com/articles/guides/gta-6-all-shooting-range-locations-and-gold-medals/
COURSE_WRAPS = {
    "3-Point Range": "Urban Zebra", "Hook Range": "Raven", "Loop Range": "Blood Marks",
    "Maze Range": "Blood Moon", "Compound Range": "Underground Camo", "Villa Range": "Triggered",
    "Market Range": "Veg Patch", "Zombie Range": "Infected", "Hunting Range": "Huntsman",
    "Saloon Range": "Transparent Hacked", "Cops & Robbers Range": "Caution Tape",
    "Alien Range": "To Space and Beyond",
}


def course_progress(save):
    """Keep actual finishes independent of medal rank and wrap flags."""
    import category_views as cv
    stats=rr.fl.Stats(save.text(rr.fl.STATS))
    repeated=cv.duplicate_stat_keys(stats)
    courses={}
    for venue,owner,tier in rr.A._courses():
        name=rr.A.RANGE_LABELS[owner[len(venue):-len("range")]]
        row=courses.setdefault(name,dict(venue=venue.title(),tiers=0,finished=0,gold=0))
        row["tiers"]+=1
        for field,base,kind in (("finished","timescompleted","u32"),("gold","highestmedal","u8")):
            value=stats.value(base,tier,owner)
            if (not range_access.unique(stats,repeated,base,tier,owner,kind)
                    or type(value) is not int or value<0 or (field=="gold" and value>rr.A.GOLD)):
                row[field]=None
            elif row[field] is not None:
                row[field]+=int(value>0 if field=="finished" else value==rr.A.GOLD)
    return courses


def course_wraps(save,history=None):
    progress=course_progress(save)
    return {name:dict(wrap,progress=progress.get(name)) for name,wrap in wrap_report(save,history).items()}


def wrap_report(save, history=None):
    """Match only a unique camo ID. Absence from the lists does not prove a lock."""
    import itemcatalog
    from collections import defaultdict
    if history is None:
        try:
            history = award_history(rr.guns._inventories(save.text(rr.money.SEC_INV))[1])
        except (rr.fl.FeatureError, KeyError, ValueError, TypeError, IndexError, rr.money.SaveError):
            history = {}
    by_id = {targets[0]:history[a] for a,_,kind,targets in rr.REWARDS
             if kind=="wrap" and len(targets)==1 and a in history}
    ids = defaultdict(list)
    for item in itemcatalog.ITEMS:
        if item.get("k")=="camo" and item.get("t") in COURSE_WRAPS.values():
            ids[item["t"]].append(int(item["id"],16))
    states = defaultdict(list)
    try:
        for _,keys,flags in rr._blocks(save).values():
            for uid,flag in zip(keys,flags,strict=True):
                states[uid].append(flag)
    except (rr.fl.FeatureError, ValueError, KeyError, TypeError, IndexError):
        return {}
    result = {}
    for label,title in COURSE_WRAPS.items():
        matches = ids[title]
        flags = states[matches[0]] if len(matches)==1 else None
        status = "Unverified"
        if flags is not None and not flags:
            status = "No flag record"
        elif flags is not None and len(flags)==1:
            status = "Flags enabled" if flags[0] & rr.FLAGS == rr.FLAGS else "Flags incomplete"
        result[label] = dict(name=title,status=status)
        if len(matches)==1 and matches[0] in by_id:
            result[label]["recordedFor"] = by_id[matches[0]]
    return result
