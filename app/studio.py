"""Local save inspection, comparison and reversible transactions."""
import copy
import hashlib
import json
import math
import re
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from editor import EditorError, DEMO_ROOT, valid_atlas_pin
import activities2
import ammo
import category_views
import checklist
import compendium
import discovery
import progress_fields
import challenge_counters
import challenge_rewards
import contact_progress
import challenge_scores
import last_mission
import cheat_extras
import additional_stats
import animal_history
import animal_stat_creation
import preset_stunts
import stunt_liveries
import preset_medals
import range_access
import range_awards
import range_counters
import weapon_discovery
import base_weapon_grants
import studied_fields
import robbery_fields
import vehicles_compendium as vehicles
import featurelib
import card_world_transfer
import gang_fields
import gamenames
import guns
import invrepair
import money
import story_events
import itemnames
import savekeys
import scan_records
import variant_fields
import gym_fields
import xboxsave
import world
import fog
import region_visits
import outfiteditor


def digest(data):
    return hashlib.sha256(data).hexdigest()


def outfit_changes(before,after):
    def looks(data):
        result={}
        for c in outfiteditor.read(data)['characters']:
            if c.get('problem'): raise ValueError('Outfit data unavailable')
            result[c['key']]=dict(current=c.get('current'),slots={s['slot']:s['kits'] for s in c['slots']})
        if set(result)!={'lucia','jason'}: raise ValueError('Outfit data unavailable')
        return result
    old,new=looks(before),looks(after)
    return [dict(who=k,current=old[k]['current']!=new[k]['current'],
                 slots=sum(old[k]['slots'].get(i)!=new[k]['slots'].get(i)
                           for i in old[k]['slots'].keys()|new[k]['slots'].keys())) for k in old]


def discover_models(stage, entries):
    """Apply one verified discovery set and prove the page, aggregate and flag deltas."""
    models = category_views.base_catalog()[0]
    requested = {}
    pages = Counter()
    increments = Counter()
    for change in entries:
        target = category_views.vehicle_discovery_target(change.get("path"))
        if (change.get("section") != "dbf71c51" or not target
                or change.get("expected") is not False or change.get("value") is not True):
            raise EditorError("bad_request", "Invalid discovery selection")
        key, flag = target
        model = models.get(key, {}).get("model")
        if not model or not category_views.can_discover(key, model):
            raise EditorError("not_editable", "This vehicle has no verified discovery mapping.")
        if key in requested:
            if requested[key][1] != flag:
                raise EditorError("bad_request", "Choose one discovery option for each vehicle.")
            continue
        requested[key] = (model, flag)
        pages[vehicles.PAGE_OF[model][0]] += 1
    original = stage.working_path.read_bytes()
    kind = compendium.T_VEHICLES
    driven = {key for key, (_, flag) in requested.items() if flag == 3}
    common_flag = 3 if len(driven) == len(requested) else 1
    try:
        before = vehicles.read(original)
        prior = category_views.vehicle_memory_lists(stage._save)
        listed = {key for key, _ in prior[kind]}
        if requested.keys() & listed:
            raise EditorError("stale_field", "Vehicle already discovered. Refresh the checklist.")
        if any(vehicles.has_legacy_key(model, listed) for model, _ in requested.values()):
            raise EditorError("stale_field", "An older model key is present. The paired discovery record needs review.")
        for page in before["pages"] + before["extraPages"]:
            name, current = page["category"], page["value"]
            if name not in pages:
                continue
            if name == "Transport Vehicles" and not page["consistent"]:
                raise EditorError("not_editable", "Transport counter disagrees with saved discoveries.")
            if type(current) is not int:
                raise EditorError("not_editable", "Linked discovery counters could not be verified.")
            qualifier = int(page["counter"], 16)
            cap = vehicles.CAPS.get(qualifier)
            increments[name] = pages[name]
            if cap is not None and current + pages[name] > cap:
                refill = (category_views.sedan_refill_room(current, prior[kind])
                          if qualifier == category_views.SEDAN_COUNTER else 0)
                if pages[name] > refill:
                    raise EditorError("not_editable", f"{name} page limit is {cap} discoveries.")
                increments[name] = 0
        total = sum(increments.values())
        built, _ = vehicles.apply(original, {"count": len(requested), "flag": common_flag,
                                             "models": [model for model, _ in requested.values()]})
        saved = featurelib.Save(built)
        if driven and common_flag == 1:
            # Keep one canonical engine append and one linked counter/tracker pass for mixed choices.
            text, raised = compendium._raise_flags(saved.text(compendium.SEC), kind, driven, 3)
            if raised != len(driven):
                raise EditorError("write_failed", "The selected driven flags did not verify.")
            saved.set_text(compendium.SEC, text)
            built = saved.build()
        if total == 0:
            # Refilling a full page leaves stats, trackers, and linked percentages byte-identical.
            unchanged = featurelib.Save(original)
            unchanged.set_text(compendium.SEC, saved.text(compendium.SEC))
            built = unchanged.build()
        after = vehicles.read(built)
        observed = category_views.vehicle_memory_lists(featurelib.Save(built))
    except (featurelib.money.SaveError, KeyError, TypeError, ValueError, IndexError) as exc:
        raise EditorError("not_editable", "The saved vehicle discovery records could not be verified.") from exc

    def counters(report):
        return {row["category"]: row["value"] for row in report["pages"] + report["extraPages"]}

    a, b = counters(before), counters(after)
    if (any(type(a.get(page)) is not int or b.get(page) != a[page] + count for page, count in increments.items())
            or after["checklist"]["value"] != before["checklist"]["value"] + total
            or after["studiedVehicles"] != before["studiedVehicles"] + total):
        raise EditorError("write_failed", "Discovery counters disagree or are already capped. No changes applied.")
    ordered = [vehicles.key_of(model) for model in vehicles.ORDER if vehicles.key_of(model) in requested]
    expected = {**prior, kind: prior[kind] + [(key, requested[key][1]) for key in ordered]}
    if observed != expected:
        raise EditorError("write_failed", "Vehicle discovery verification failed.")
    if len(requested) == 1:
        key, (_, flag) = next(iter(requested.items()))
        path = f"/discover{'-driven' if flag==3 else ''}/{key:08x}"
        label = models[key]["name"] + (" · Discover + Driven" if flag == 3 else "")
    else:
        path, label = "/discover", "Discovered vehicles"
    stage._commit(built, "dbf71c51", path, label, a, b)
    effects = [f"{page} · {a[page]} → {b[page]}" if increments[page]
               else f"{page} · Restored {count} missing {'record' if count == 1 else 'records'}"
               for page, count in pages.items()]
    if driven:
        effects.append(f"Marked driven · {len(driven)} newly discovered {'vehicle' if len(driven) == 1 else 'vehicles'}")
    return effects


def session_grant(editor,path):
    for event in reversed(editor._history):
        rows=event["to"] if event.get("path")=="/batch" else [event]
        for row in reversed(rows):
            if path in row.get("keptRewards",[]):
                return False
            if row.get("path")==path:
                return row.get("linkedGrant") is True
    return False


def linked_race_rewards(editor,stage,changes):
    """Offer only threshold crossings. Only this session's linked grants can be withdrawn."""
    def medal_counts(e):
        rows=fields(e,"activities","racing-challenges")["fields"]
        return category_views.race_medal_counts(rows)
    before,after=medal_counts(editor),medal_counts(stage)
    explicit={c["mode"] for c in changes}
    result=[]
    for mode,(key,section,name,label,needed,options) in progress_fields.RACE_REWARDS.items():
        if mode in explicit or mode not in before or mode not in after:
            continue
        path=f"/{mode}/{key:08x}"
        old=progress_fields.reward_state(editor._save,mode)
        if old!=progress_fields.reward_state(stage._save,mode) or old not in progress_fields.reward_choices(mode,old):
            continue
        grant=before[mode]<needed==after[mode] and old==13
        remove=before[mode]==needed>after[mode] and old!=13 and session_grant(editor,path)
        if grant or remove:
            result.append(dict(mode=mode,name=name,action="Grant" if grant else "Remove",
                               group=label,before=before[mode],after=after[mode],needed=needed))
    return result


def nitrous_status(raw):
    """Match the named cheat AND tracker. Do not write tracker history."""
    rows = [c for c in progress_fields.ch.read_cheats(raw)["cheats"]
            if c["id"]=="fde0f9ee" and c["tracker"]=="25f5ca4f" and c["name"]=="Unlimited Nitrous"]
    return rows[0]["unlocked"] if len(rows)==1 and rows[0]["state"] in (0,2) else None


def decide_rewards(stage,offers,decisions):
    if (not isinstance(decisions,dict) or set(decisions)!={x["mode"] for x in offers}
            or any(type(v) is not bool for v in decisions.values())):
        raise EditorError("bad_request","Review the linked rewards again before applying.")
    import gang_rewards
    gang_rewards.discover(stage,[o for o in offers if o["mode"].startswith("standout_") and decisions[o["mode"]]],EditorError)
    for offer in offers:
        mode=offer["mode"]
        if mode.startswith("standout_"):
            continue
        if mode.startswith("kit_"):
            if decisions[mode]:
                gang_rewards.grant(stage,offer,EditorError)
            continue
        if mode.startswith("challenge_"):
            if decisions[mode]:
                stage.update("3000010d","/cheat/"+offer["uid"],True,False,"cheat")
            continue
        if mode.startswith("watch_"):
            import watch_rewards
            if decisions[mode]:
                watch_rewards.grant(stage,offer,EditorError)
            continue
        if mode.startswith(stunt_liveries.OFFER_PREFIX):
            stunt_liveries.decide(stage,offer,decisions[mode],EditorError)
            continue
        if mode=="nitrous":
            grant=offer["action"]=="Grant"
            path="/cheat/fde0f9ee"
            if decisions[mode]:
                stage.update("3000010d",path,grant,not grant,"cheat")
                stage._history[-1]["linkedGrant"]=grant
            elif not grant:
                stage._history[-1].setdefault("keptRewards",[]).append(path)
            continue
        key,section,name,_,_,options=progress_fields.RACE_REWARDS[mode]
        path=f"/{mode}/{key:08x}"
        if decisions[mode]:
            unlocked=progress_fields.REWARD_TARGET[mode]
            grant=offer["action"]=="Grant"
            stage.update(section,path,unlocked if grant else 13,13 if grant else unlocked,mode)
            stage._history[-1]["linkedGrant"]=grant
        elif offer["action"]=="Remove":
            # Keeping a reward converts the earlier conditional grant to a manual choice.
            stage._history[-1].setdefault("keptRewards",[]).append(path)


def sports_review(stats):
    """Count only unique, typed flags. Keep the saved counts independent."""
    import activities2 as act
    import hoops
    duplicates=category_views.duplicate_stat_keys(stats)
    def read(base,q,owner,kind):
        key=(featurelib.h(base),featurelib.h(q) if q else 0,featurelib.h(owner))
        r=stats.row(base,q,owner)
        if r and key not in duplicates and r["type"]==kind:
            return r["value"]
    def line(group,label,base,keys,owner=False,counter=None):
        flags=[read(base,0,k,"bool") if owner else read(base,k,"story000","bool") for k in keys]
        n=sum(flags) if all(type(f) is bool for f in flags) else None
        result=dict(group=group,label=label,count=n,total=len(flags))
        if counter:
            result["counter"]=read(base,hoops.ALL,"story000","u32")
        return result
    locations=[hoops.hoop_name(i) for i in range(hoops.N_HOOPS)]
    return [
        line("Mini golf","Mini golf courses","coursecompleted",dict(act.MINIGOLF),True),
        line("Golf challenges","Golf challenges","fullchallengecompleted",category_views.GOLF_NAMES,True),
        line("Basketball","Hoops found","hoopfound",locations,counter=True),
        line("Hoop totals","Hoops scored","hoopscored",locations,counter=True),
        line("Pool","Pool opponent flags",act.B_POOL_FLAG,act.POOL_VENUES),
        line("Pool tables","Pool tables completed","tablecompleted",category_views.POOL_TABLE_LABELS),
    ]


def activity_checks(stats,sports,membership):
    """Read-only links. Never substitute counters for missing individual evidence."""
    import range_access
    import activities2 as a
    checks=[]
    def add(tab,group,text,choice=None):
        checks.append(dict(tab=tab,group=group,text=text,choice=choice))
    for row in sports:
        if "counter" in row and row["count"]!=row["counter"]:
            saved=row["counter"] if row["counter"] is not None else "unknown"
            actual=row["count"] if row["count"] is not None else "unknown"
            add("sports","Hoop totals",f"{row['label']} · saved {saved}, counted {actual}")
    docs,counter,reason=membership
    if reason=="Purchase counter and documents disagree":
        add("sports","Gyms",f"Gym memberships · saved {counter}, counted {len(docs)}")
    elif reason:
        add("sports","Gyms",reason)
    try:
        audit=range_access.medal_audit(stats)
        if audit is None:
            add("shooting-ranges","Courses","Shooting medals · unverified")
        else:
            for (_,_,owner),message in audit[-1].items():
                site=next((v for v,key,_ in a.RANGES if key==owner),owner)
                add("shooting-ranges","Courses","Ranges · "+message,site if site in ("griffin","rodgers") else None)
    except (featurelib.FeatureError,KeyError,ValueError,TypeError):
        add("shooting-ranges","Courses","Shooting medals · unavailable")
    duplicates=category_views.duplicate_stat_keys(stats)
    def read(base,q,owner,kind):
        key=(featurelib.h(base),featurelib.h(q) if q else 0,featurelib.h(owner))
        record=stats.row(base,q,owner)
        if record and record["type"]==kind and key not in duplicates:
            return record["value"]
    venues=[read("found",0,v,"bool") for v in a.DRONE_VENUES]
    routes=[read("completionstate",r,v,"u8") for v in a.DRONE_VENUES for r in a.DRONE_ROUTES]
    found=sum(venues) if all(type(x) is bool for x in venues) else None
    flown=sum(x!=0 for x in routes) if all(type(x) is int and x in (0,1,3) for x in routes) else None
    for (label,base,kind),count in zip(category_views.DRONE_GLOBAL,(found,flown)):
        saved=read(base,0,a.ST,kind)
        if count is None or saved is None:
            add("top-fun-drones","Overall",f"Drones · {label} · unverified")
        elif saved!=count:
            add("top-fun-drones","Overall",f"Drones · {label} · saved {saved}, counted {count}")
    return checks


def review_progress(raw,stats):
    """Review underlying records and their aggregate counters independently."""
    import activities2 as a
    import gang_fields as gangs
    import robbery_fields
    report={}
    report["sports"]=sports_review(stats)
    report["robberies"]=robbery_fields.review_counts(raw,stats)
    try:
        membership=gym_fields.inspect_save(raw)
    except (featurelib.FeatureError,KeyError,ValueError,TypeError,IndexError):
        membership=(set(),None,"Membership inventory unavailable")
    report["checks"]=activity_checks(stats,report["sports"],membership)
    docs,counter,reason=membership
    known=reason not in ("Membership inventory unavailable","Membership documents need verification")
    report["sports"].append(dict(group="Gyms",label="Gym memberships",count=len(docs) if known else None,
                                 total=len(category_views.gyms.GYMS),counter=counter))
    try:
        art=scan_records.art_status(featurelib.Save(raw))
        if art["unknown"] or art["mapped"] is None:
            message="Ahol Street Art · some records are unverified"
        elif art["found"]!=art["mapped"]:
            message=f"Ahol Street Art · {art['found']} found, {art['mapped']} on map"
        else:
            message=""
        if message:
            report["checks"].append(dict(area="collections",tab="ahol-street-art",text=message))
    except (featurelib.FeatureError,ValueError,TypeError,KeyError,IndexError):
        pass
    try:
        import range_access
        repeated=category_views.duplicate_stat_keys(stats)
        def counted(base):
            if all(range_access.unique(stats,repeated,base,q,a.ST,"u32") for q in a.RACES):
                return sum(stats.value(base,q)>0 for q in a.RACES)
        win_key=a.LINE["races"][2]
        credit_key=(a.TP,a.LINE["races"][3],a.ST)
        won=counted("raceswon")
        saved=stats.value(*win_key) if range_access.unique(stats,repeated,*win_key,"u32") else None
        credit=stats.value(*credit_key) if range_access.unique(stats,repeated,*credit_key,"float") else None
        report["races"]=dict(entered=counted("racesplayed"),won=won,total=len(a.RACES),counter=saved,credit=credit)
        if saved is None or won is None or saved!=won:
            status="unverified" if None in (saved,won) else f"saved {saved}, counted {won}"
            report["checks"].append(dict(tab="racing",text="Races · Unique wins · "+status))
    except (featurelib.FeatureError,ValueError,TypeError,KeyError):
        pass
    try:
        gang_report=gangs.gangs.read(raw)
        sites=[x for x in gang_report["locations"] if gangs.visible(x)]
        base=[x for x in sites if x["id"]!=gangs.BONUS]
        gang_duplicates = category_views.duplicate_stat_keys(stats)
        saved_slots = {loc["id"]: gangs.slots(stats, int(loc["id"], 16), gang_duplicates, require_complete=True)
                       for loc in base}
        slots = [slot for linked in saved_slots.values() if linked is not None for slot in linked]
        slots_verified = all(linked is not None for linked in saved_slots.values())
        issue=gangs.clearance_issue(gang_report)
        if issue:
            report["checks"].append(dict(area="gangs",text=issue))
        for loc in base:
            linked = saved_slots[loc["id"]]
            if linked is None:
                title = loc["mapName"] or loc["label"]
                report["checks"].append(dict(area="gangs", tab=loc["gang"], query=title,
                                              text=f"{title} · saved loot slots could not be verified"))
                continue
            count=sum(item["taken"] for item in linked)
            if type(loc["itemsFound"]) is int and count!=loc["itemsFound"]:
                title=loc["mapName"] or loc["label"]
                report["checks"].append(dict(area="gangs",tab=loc["gang"],query=title,
                    text=f"{title} · {loc['itemsFound']} loot found, {count} linked pickup{'s' if count!=1 else ''} taken"))
        expected={featurelib.hexid(featurelib.h(name)) for name,*_ in gangs.gangs.LOCATIONS
                  if name not in gangs.gangs.NOT_COUNTED}
        complete=len(base)==len(expected) and {x["id"] for x in base}==expected
        def verified_flags(key):
            if complete and all(type(x.get(key)) is bool for x in base):
                return sum(x[key] for x in base)
        report["gangs"]=dict(total=len(expected),found=verified_flags("discovered"),
            cleared=verified_flags("cleared"),recorded=len(slots) if complete and slots_verified else None,
            taken=sum(s["taken"] for s in slots) if complete and slots_verified else None,
            bonus=any(x["id"]==gangs.BONUS for x in sites))
    except (featurelib.FeatureError,ValueError,TypeError,KeyError):
        pass
    return report


def drone_progress(save,stats):
    from menu_counts import drone_progress as read
    return read(save,stats)


def ammo_choices(save, promotions=()):
    """Offer existing medal results only. Never count promoted medals as prior progress."""
    import menu_counts, socialposts
    report=menu_counts.medal_totals(save,"shooting-ranges")
    if not report.get("ammo"):
        return []
    ch=progress_fields.ch
    flags,_=ch._unlock_lists(save)
    chapter=socialposts.chapter(save) if sum(e[0]==socialposts.SEC_TAGS for e in save.ents)==1 else None
    access=chapter==(5,4) and flags[ch.MARKER][2]==15
    rows=[]
    for r in report["ammo"]:
        control=r.get("control")
        reason=("Unsupported flag" if not control else
                "Already unlocked" if control["value"] else
                "Post-story access unconfirmed" if not access else
                "Check missing medal results" if report["unknown"] or report["total"]!=42 else
                "Requires 25 qualifying medals" if r["count"]<25 else
                "Saved tracker incomplete" if not r["complete"] else "")
        tier=r["medal"].lower()+(" or better" if r["medal"]!="Gold" else "")
        row=dict(name=r["name"],reason=reason,detail=f'{r["count"]} verified {tier} · 25 needed',
                 path=control["path"] if control else None)
        # A silver promoted to gold already counted for bronze and silver.
        levels=preset_medals.act.MEDALS
        gain=sum(levels.index(m.lower())<levels.index(r["medal"].lower()) for m in promotions)
        if gain and report["total"]==42 and not report["unknown"]:
            row["projection"]=f'{r["count"]} → {r["count"]+gain} {tier} with selected medals'
        rows.append(row)
    return rows


def preset_plan(e, raw):
    """Only add eligible choices after inspecting this exact save."""
    import checklist
    import tasks
    f = featurelib.Save(raw)
    if (f.head[:16] != bytes.fromhex("4a53415603000000260000002c000000")
            or sum(entry[0] == tasks.SEC_COMPLETION for entry in f.ents) != 1):
        raise EditorError("not_editable", "This preset needs a recognized Story save layout.")
    stats = featurelib.Stats(f.text(featurelib.STATS))
    pct = stats.value(*checklist.OVERALL)
    report = vehicles.read(raw)
    catalog = category_views.base_catalog()[0]
    groups, choices = [], {}
    for page in report["pages"]:
        name = page["category"]
        items, edits = [], []
        for model in page["missing"]:
            key = vehicles.key_of(model)
            record = catalog.get(key)
            if (not record or record["model"] != model or not category_views.can_discover(key,model)):
                continue
            items.append(record["name"])
            edits.append(dict(mode="vehicle_discovery", section="dbf71c51",
                              path=f"/discover/{key:08x}", expected=False, value=True))
        reason = ""
        blocked = not page["consistent"] or pct is None or abs(checklist.overall(stats) - pct) > .0001
        if not page["consistent"]:
            reason = "Page counter differs from the records"
        elif blocked:
            reason = "Overall completion needs review"
        elif len(items) < page["models"] - page["listed"]:
            reason = "Unconfirmed or restricted models excluded"
        if blocked:
            items, edits = [], []
        if edits:
            choices[name] = edits
        groups.append(dict(name=name, items=sorted(items), saved=page["listed"],
                           total=page["models"], reason=reason))
    import animal_discovery
    from editor import ANIMAL_PAGES
    animals=[]
    animal_names={f'{a["hash"]:08x}':a["label"] for a in compendium.CANDIDATES[compendium.T_ANIMALS]}
    missing=animal_discovery.eligible(raw)
    animal_issue=animal_discovery.discrepancy(f) if not missing else ""
    try:
        sightings, variants=animal_discovery.sightings(f)
    except animal_discovery.READ_ERRORS:
        sightings, variants=set(), set()
    for tab in next(d["subnav"] for d in e.domains() if d["id"]=="animals"):
        if tab["id"] not in animal_discovery.PAGES:
            continue
        page_ids=ANIMAL_PAGES[tab["id"]]
        title="Animals · "+tab["title"]
        added=[k for k in page_ids if k in missing]
        page_keys={int(k,16) for k in page_ids}
        saved=len(sightings & page_keys)
        if added:
            choices[title]=[dict(mode="animal_discovery",section="dbf71c51",path="/animals/"+k,
                                 expected=False,value=True) for k in added]
        animals.append(dict(name=title,saved=saved,total=len(page_ids),viaVariant=len(variants & page_keys),
                            items=sorted(animal_names[k] for k in added),
                            reason=(animal_issue or "Review animal records and completion counters") if saved+len(added)<len(page_ids) else ""))
    rows = fields(e,"activities","racing-challenges")["fields"]
    counts = category_views.race_medal_counts(rows)
    rewards = []
    for mode,(key,section,name,label,needed,options) in progress_fields.RACE_REWARDS.items():
        gold = counts.get(mode)
        saved = progress_fields.reward_state(f,mode)
        if saved not in progress_fields.reward_choices(mode,saved):
            reason = "Unsupported reward state"
        elif saved != 13:
            reason = "Already unlocked"
        elif gold is not None and gold<needed and len(rows)==13:
            reason=f"Needs {needed-gold} more gold " + ("medal" if needed-gold==1 else "medals")
        elif gold != needed or len(rows) != 13:
            reason = "Gold requirement unconfirmed"
        else:
            reason = ""
            choices[name] = [dict(mode=mode,section=section,path=f"/{mode}/{key:08x}",
                                  value=progress_fields.REWARD_TARGET[mode], expected=13)]
        detail = f"{gold}/{needed} gold" if gold is not None else "Medals unverified"
        rewards.append(dict(name=name, mode=mode, due=saved==13 and len(rows)==13 and gold is not None and gold<needed, detail=f"{label} · {detail}",reason=reason))
    places = []
    names, records = discovery._state(f.text(discovery.SEC))
    for c in discovery.read(raw)["categories"]:
        if c["kind"] != "place" or not c["name"]:
            continue
        key = int(c["id"],16)
        name = "Map · " + c["label"]
        count = c["locations"] - c["found"]
        if not c.get("padOk",True) or c["locations"] != discovery.CATEGORIES[key][1] or (key in names and key in records):
            reason = "Inconsistent discovery record"
        elif c["state"] == "complete":
            reason = "Already discovered"
        elif count <= 0 or key in discovery.UNCONFIRMED:
            reason = "Unverified discovery state"
        else:
            reason = ""
            choices[name] = [dict(mode="place_discovery",section="940e954d",path="/place/"+c["id"],
                                  expected=category_views.place_expected(records,key),value=True)]
        places.append(dict(name=name,saved=c["found"],total=c["locations"],reason=reason))
    scans = []
    coll = scan_records.coll
    tabs = coll._tables(f.text(coll.SEC))
    gate = coll.scan_gate(tabs, stats)
    now = coll._save_time(f)
    scan_rows = scan_records.rows(f)
    for category in ("Landmarks","Sculptures","Curiosities"):
        name = "WAiNK · " + category
        entries = [r for r in scan_rows if r["scanGroup"] == category]
        unknown = sum(not r["values"] for r in entries)
        saved = sum(bool(r["values"] and r["values"][0]["value"]) for r in entries)
        missing = [r for r in entries if r["values"] and not r["values"][0]["value"] and not r["unverified"]]
        reason = ""
        if unknown:
            reason = "Missing or unsupported scan records"
        elif saved == len(entries):
            reason = "Already discovered"
        elif not gate["open"]:
            reason = "Requires completed story for bulk scans"
        elif not 0 < now <= 253402300799 or len(missing)+saved != len(entries):
            reason = "Scan state or save time unverified"
        elif missing:
            choices[name] = [dict(mode="scan",section=scan_records.SECTION,path=r["values"][0]["path"],
                                  value=scan_records.utc_text(now),expected=["0",0]) for r in missing]
        scans.append(dict(name=name,saved=saved,total=len(entries),unknown=unknown,reason=reason,
                          items=[] if reason else [r["label"] for r in missing]))
        if not reason and category=="Curiosities":
            import challenge_rewards as cr
            paths={c["path"] for c in choices.get(name,[])}
            count=sum(f"/scan/{key:08x}" in paths for key in cr.SPACE_SCANS)
            if count and cr.locked(raw,cr.POWDERED,"c77c2c46","Powdered Sugar",cr.SPACE_CONDITION):
                scans[-1]["rewards"]=[dict(mode="challenge_"+cr.POWDERED,name="Powdered Sugar",
                    due=True,defaultOn=False,detail=f"C0-B8 scans · {3-count} → 3 · manual filter unlock · in-game trigger unverified")]
    stunts = preset_stunts.inspect(f.text(featurelib.STATS))
    stunt_rows = e._stunt_fields("0635cbd9") if any(not g["reason"] for g in stunts) else []
    for group in stunts:
        missing = set(group.pop("missing"))
        if not group["reason"]:
            targets = [r for r in stunt_rows if r["atlasId"] in missing]
            if (len(targets) != len(missing) or len({r["atlasId"] for r in targets}) != len(missing)
                    or any(r.get("unverified") for r in targets)):
                group["reason"] = "Review missing or ambiguous locations first"
                continue
            group["locations"] = [r["label"] if r["mappedStunt"] else r["label"]+" (Not on map)" for r in targets]
            group["unmapped"] = sum(not r["mappedStunt"] for r in targets)
            group["locationIds"] = [r["atlasId"] for r in targets]
            group["activity"] = targets[0]["activity"]
            choices[group["name"]]=[dict(mode="preset_stunts",path=group["key"])]
    jumps=next(g for g in stunts if g["key"]=="stuntjumps")
    owned=nitrous_status(raw)
    uncertain=jumps.get("unknown",0)
    due=owned is False and not uncertain and not jumps["reason"] and jumps["saved"]<50<=jumps["total"]
    reason=("Already unlocked" if owned else "Unsupported cheat state" if owned is None else
            "Jump results need verification" if uncertain else
            "Requires 50 completed jumps" if jumps["saved"]<50 else "")
    progress=f'{jumps["saved"]} confirmed jumps · {uncertain} unknown' if uncertain else f'{jumps["saved"]} jumps'
    jumps["rewards"]=[dict(mode="nitrous",name="Unlimited Nitrous",due=due,reason=reason,
                           detail=progress+" · requires 50 · menu flag only")]
    for row in stunt_liveries.snapshot(f):
        due=row["state"]==13 and not uncertain and not jumps["reason"] and jumps["saved"]<130==jumps["total"]
        livery_reason="Already unlocked" if row["state"]==15 else "Saved livery flag unverified" if row["state"] is None else "Review in Stunt Jumps" if jumps["saved"]==130 else "Requires 130 completed jumps"
        jumps["rewards"].append(dict(mode=stunt_liveries.OFFER_PREFIX+row["key"],name=row["label"],due=due,reason=livery_reason,
            detail=f'{jumps["saved"]} jumps · requires 130 · livery availability only'))
    if not reason:
        choices["Unlimited Nitrous"]=[dict(mode="cheat",section="3000010d",path="/cheat/fde0f9ee",expected=False,value=True)]
    activities=preset_medals.inspect(f.text(featurelib.STATS))
    for group in activities:
        picks=group.pop("picks")
        if group["key"]=="racechallenges" and group["amount"]:
            events=[]
            keys={featurelib.h(q) for q in picks}
            for row in rows:
                if row.get("trialKey") not in keys:
                    continue
                medal=next((v for v in row["values"] if v.get("mode")=="race_medal"),None)
                if medal is None:
                    continue
                best=next((v for v in row["values"] if v["label"] in ("Best time","Best score")),None)
                events.append(dict(name=row["label"],medal=category_views.MEDALS[medal["value"]],
                                   best=best["value"] if best else None,unit=best.get("unit") if best else None))
            if len(counts)!=2 or len(events)!=len(picks):
                group.update(amount=0,reason="Missing or ambiguous Race Challenge medals")
            else:
                group["events"]=events
        if group["amount"]:
            choices[group["name"]]=[dict(mode="preset_medals",path=group["key"])]
    promotions=next((g["breakdown"]["medals"] for g in activities
                     if g["key"]=="shootingranges" and g["amount"]),())
    ammo=ammo_choices(f,promotions)
    for entry in ammo:
        if not entry["reason"]:
            choices[entry["name"]]=[dict(mode="cheat",section="3000010d",path=entry["path"],expected=False,value=True)]
    range_report=range_awards.inspect(raw)
    for award in range_report["rows"]:
        if award["choice"]:
            choices[award["choice"]]=[dict(mode="range_award",path=award["choice"])]
    return dict(ammo=ammo,cheatContext=category_views.cheat_context(f),review=review_progress(raw,stats),drones=drone_progress(f,stats),rangeAwards=range_report,target=getattr(e,"source_name",e.source.name),revision=digest(raw),
                groups=groups,animals=animals,places=places,scans=scans,stunts=stunts,activities=activities,rewards=rewards,completion=pct),choices


def preset_preserved(original, exported):
    """Compare protected records in the exact loose file, independently of the preset writer."""
    import socialposts, tasks, teleport, sidemissions
    before, after = featurelib.Save(original), featurelib.Save(exported)
    protected = {tasks.SEC_COMPLETION:"Mission completion records", tasks.SEC_AMBIENT:"Ambient objectives",
                 socialposts.SEC_TAGS:"Chapter tags", teleport.PED:"Player data", teleport.SPAWN:"Spawn data"}

    def sections(save,key):
        return [data for entry, data in zip(save.ents, save.secs) if entry[0]==key]

    def shared_access(save):
        ch = progress_fields.ch
        try:
            return ch._unlock_lists(save)[0][ch.MARKER][2]
        except featurelib.FeatureError:
            return None

    if shared_access(before) != shared_access(after):
        raise EditorError("protected", "Shared story access changed. Nothing applied.")

    def cards(save):
        table = scan_records.coll._tables(save.text(scan_records.coll.SEC))["I"]
        return {key: column[1] for key, column in table["cols"].items()}

    for key,label in protected.items():
        if sections(before,key)!=sections(after,key):
            raise EditorError("protected", label+" changed. Nothing applied.")
    def marker_data(save):
        if len(sections(save,discovery.SEC))!=1:
            raise EditorError("protected","Cannot verify map markers. Nothing applied.")
        data=featurelib.payload(save.text(discovery.SEC),discovery.SEC)
        # A map category can move to Discovered. Individual marker flags and
        # discovery order (including uncatalogued events) must survive intact.
        markers={k:v for k,v in data.items() if k not in (discovery.K_DISCOVERED,discovery.K_RECORDS)}
        flags=markers.get(featurelib.key("FlagState"))
        if not isinstance(flags,list) or not isinstance(markers.get(featurelib.key("DiscoveryOrder")),list):
            raise EditorError("protected","Cannot verify map marker flags and discovery order. Nothing applied.")
        return json.dumps(markers,sort_keys=True),len(flags)
    pins,count=marker_data(before)
    if marker_data(after)[0]!=pins:
        raise EditorError("protected","Map marker flags or discovery history changed. Nothing applied.")
    if cards(before) != cards(after):
        raise EditorError("protected", "Collectible card history changed. Nothing applied.")
    completion = tasks.records(before)
    records = [owner for owner, kind in completion if kind==1 and owner in category_views.STORY_CHAPTER]
    optional = sum(kind in sidemissions.OPTIONAL_TYPES and key in sidemissions.SMD.TASKS
                   for key,kind in completion)
    owners = {key for key,_ in completion} | set(category_views.STORY_CHAPTER) | set(sidemissions.SMD.TASKS)

    def results(save):
        stats = featurelib.Stats(save.text(featurelib.STATS))
        # A mission can have timed rows before its first completion. Walk the
        # table directly so a duplicate identity cannot hide the earlier row.
        rows=[]
        for group,columns in stats.groups.items():
            for i,value in enumerate(columns["value"]):
                owner=stats.tables["owner"][columns["owner"][i]]
                if owner in owners:
                    base=stats.tables["base"][columns["base"][i]]
                    qual=stats.tables["qual"][columns["qual"][i]]
                    rows.append((group,columns["type"],base,qual,owner,value))
        return rows

    protected_stats=results(before)
    if protected_stats != results(after):
        raise EditorError("protected", "Recorded mission stats changed. Nothing applied.")
    chapter = socialposts.chapter(before)
    try:
        player = guns._active_character(original).title()
    except featurelib.FeatureError:
        player = None
    return dict(records=len(records), optionalRecords=optional, otherRecords=len(completion)-len(records)-optional,
                missionStats=len(protected_stats), markerFlags=count, chapter=chapter[0] if chapter else None,
                completed=chapter[1] if chapter else None, player=player,
                ambient=bool(sections(before,tasks.SEC_AMBIENT)))


def preset_verify(original, built, changes):
    """Derive the permitted payload from the original and the selected records only."""
    import activities2
    import challenges
    import checklist
    expected = featurelib.Save(original)
    effects = []
    discoveries = [category_views.vehicle_discovery_target(c["path"]) for c in changes if c["mode"] == "vehicle_discovery"]
    if any(not target or target[1] != 1 for target in discoveries):
        raise EditorError("protected", "The preset accepts only standard discoveries.")
    keys = {target[0] for target in discoveries}
    if keys:
        models = [m for m in vehicles.ORDER if vehicles.key_of(m) in keys]
        if len(models) != len(keys):
            raise EditorError("protected","Unrecognized vehicle selection.")
        expected.set_text(compendium.SEC,compendium._append(
            expected.text(compendium.SEC),compendium.T_VEHICLES,
            [vehicles.key_of(m) for m in models],1))
        stats = featurelib.Stats(expected.text(featurelib.STATS))
        prior = stats.value(*checklist.OVERALL)
        increments = Counter(vehicles.PAGE_OF[m][1] for m in models)
        increments.update({vehicles.C_BASE:len(keys),vehicles.C_VEHICLES:len(keys)})
        moved = {}
        for qualifier,amount in increments.items():
            old = stats.value(vehicles.STUDIED,qualifier)
            if type(old) is not int:
                raise EditorError("protected","Missing vehicle counter.")
            stats.set(vehicles.STUDIED,qualifier,old+amount,"Discovery")
            moved[(featurelib.h(vehicles.STUDIED),featurelib.h(qualifier),featurelib.h("story000"))] = (old,old+amount)
            if qualifier in (vehicles.C_BASE,vehicles.C_VEHICLES):
                label = "Base models" if qualifier == vehicles.C_BASE else "Vehicles studied"
                effects.append(f"{label} · {old} → {old+amount}")
        total = stats.value(vehicles.STUDIED,vehicles.C_BASE)
        stats.set(*vehicles.PCT,featurelib.pct32(total,vehicles.FOR_100),"Base models")
        checklist.refresh_overall(stats)
        final = stats.value(*checklist.OVERALL)
        if final + .0001 < prior:
            raise EditorError("protected","Overall completion would decrease.")
        effects.append(f"Game completion · {prior:.2f}% → {final:.2f}%")
        expected.set_text(featurelib.STATS,stats.apply()[0])
        tracker,log = activities2.mirror_trackers(expected.text(challenges.SEC),moved)
        expected.set_text(challenges.SEC,tracker)
        updated = sum(x["what"]=="tracker_score" for x in log)
        if updated:
            effects.append(f"Linked challenge scores updated · {updated}")
    import animal_discovery
    animal_actions = [animal_discovery.target(change["path"]) for change in changes if change["mode"] == "animal_discovery"]
    if any(not action or action[1] != 1 for action in animal_actions):
        raise EditorError("protected", "The preset accepts only Seen animal discoveries.")
    animal_ids = [action[0] for action in animal_actions]
    if animal_ids:
        expected = featurelib.Save(animal_discovery.apply(expected.build() if keys else original, animal_ids))
    kinds=[c["path"] for c in changes if c["mode"]=="preset_stunts"]
    if kinds:
        adjusted,summary=preset_stunts.apply(expected.build() if keys or animal_ids else original,kinds)
        expected=featurelib.Save(adjusted)
        effects.extend(summary)
    medals=[c["path"] for c in changes if c["mode"]=="preset_medals"]
    if medals:
        adjusted,summary=preset_medals.apply(expected.build() if keys or animal_ids or kinds else original,medals)
        expected=featurelib.Save(adjusted)
        effects.extend(summary)
    for change in changes:
        mode = change["mode"]
        if mode=="cheat" and change["path"]!="/cheat/fde0f9ee":
            eligible={r["path"]:r["name"] for r in ammo_choices(featurelib.Save(original)) if not r["reason"]}
            if change["path"] not in eligible or change["value"] is not True:
                raise EditorError("protected","Shooting range cheat requirements changed.")
            uid=int(change["path"].split("/")[-1],16)
            expected=featurelib.Save(progress_fields.set_unlock(expected.build(),uid,True))
            effects.append("Unlock "+eligible[change["path"]]+" in Cheats")
        if mode=="nitrous" or (mode=="cheat" and change["path"]=="/cheat/fde0f9ee"):
            if nitrous_status(expected.build()) is not False:
                raise EditorError("protected","Unexpected nitrous flag.")
            expected=featurelib.Save(progress_fields.set_unlock(expected.build(),0xfde0f9ee,True))
            effects.append("Unlock Unlimited Nitrous")
        if mode.startswith(stunt_liveries.OFFER_PREFIX):
            key=mode.removeprefix(stunt_liveries.OFFER_PREFIX)
            expected=featurelib.Save(stunt_liveries.patch(expected.build(),key,13,15,EditorError))
            effects.append("Unlock "+stunt_liveries.LABELS[key]+" availability")
        if mode in progress_fields.RACE_REWARDS:
            key,section,name,_,_,options = progress_fields.RACE_REWARDS[mode]
            found,lists = progress_fields.weaponunlocks._lists(expected)
            n,pos,old = found[key]
            if old != 13 or expected.ents[n][0] != int(section,16):
                raise EditorError("protected","Unexpected reward source.")
            span,tokens = lists[n]
            updated = list(tokens)
            updated[pos] = str(progress_fields.REWARD_TARGET[mode]).encode()
            expected.secs[n] = featurelib.splice(expected.secs[n],*span,b",".join(updated))
            effects.append("Unlock " + name)
    places = [int(c["path"][-8:],16) for c in changes if c["mode"]=="place_discovery"]
    if places:
        before = expected.text(discovery.SEC)
        names, records = discovery._state(before)
        after, rest = discovery._state(featurelib.Save(built).text(discovery.SEC))
        if (after != names + places or set(rest) != set(records)-set(places)
                or any(category_views.place_expected(rest,k)!=category_views.place_expected(records,k) for k in rest)):
            raise EditorError("protected","Unexpected map discovery changes.")
        added = 0
        for key in places:
            meta = discovery.CATEGORIES[key]
            if meta[3] != "place" or key in names:
                raise EditorError("protected","Unsupported map category.")
            added += meta[1] - records.get(key,{}).get("found",0)
            next_save, _ = discovery.apply(expected.build(),dict(categories=[key],mode="move"))
            expected = featurelib.Save(next_save)
        effects.append(f"Map · {added} new locations across {len(places)} categories")
    scans = [int(c["path"][-8:],16) for c in changes if c["mode"]=="scan"]
    if scans:
        coll = scan_records.coll
        text = expected.text(coll.SEC)
        tabs = coll._tables(text)
        stamp = coll._save_time(expected)
        edits = defaultdict(dict)
        for key in scans:
            pin = scan_records.PINS.get(key)
            pos = tabs["U"]["pos"].get(key,[])
            if (not pin or not pin["Marker ID"] or key in scan_records.EXCLUDED
                    or pin["Category"] not in ("Landmarks","Sculptures","Curiosities")
                    or len(pos)!=1 or coll._entry(tabs,"U",pos[0])!=(0,0)):
                raise EditorError("protected","Only confirmed empty scan records can be filled.")
            edits["U",coll.K_TIME][pos[0]]=str(stamp).encode()
            edits["U",coll.K_FLAGS][pos[0]]=str(coll.DONE).encode()
        expected.set_text(coll.SEC,coll._write(text,tabs,edits))
        effects.append(f"WAiNK · {len(scans)} new scans at the save time")
    import challenge_rewards
    if any(c["mode"]=="challenge_"+challenge_rewards.POWDERED for c in changes):
        eligible=challenge_rewards.collectible_offers(original,expected.build(),[c for c in changes if c["mode"]=="scan"])
        if not any(o["uid"]==challenge_rewards.POWDERED for o in eligible):
            raise EditorError("protected","The three C0-B8 scans could not be verified.")
        expected=featurelib.Save(progress_fields.set_unlock(expected.build(),int(challenge_rewards.POWDERED,16),True))
        effects.append("Unlock Powdered Sugar filter")
    grants=[c["path"] for c in changes if c["mode"]=="range_award"]
    if grants:
        adjusted,summary=range_awards.apply(expected.build(),grants)
        expected=featurelib.Save(adjusted)
        effects.extend(summary)
    if expected.build() != built:
        raise EditorError("protected","Save differs outside the selected preset changes. Nothing applied.")
    return effects


def download_bytes(editor, data, verify):
    """Use exactly the same loose JSAV framing for previews and real downloads."""
    checked = verify(data)
    return data if data == editor.original_path.read_bytes() else checked


def check_gang_totals(editor, changes):
    """Block two sources for one counter, but allow independent linked deltas."""
    if len(changes)<2 or not any(c["mode"]=="gang" for c in changes):
        return
    engine=gang_fields.gangs
    locations={featurelib.hexid(engine._owner(name)):tab for name,tab,*_ in engine.LOCATIONS if tab}
    bases=dict(engine.PER_GANG)
    direct=[]
    linked=set()
    raw=set()
    slot_edits=set()
    slot_operations=set()
    partner_edits=set()
    stilt_edits=set()
    recount=False
    refresh_progress=False
    for edit in changes:
        path=edit["path"]
        if edit["mode"] is None:
            try:
                if int(edit["section"],16)&featurelib.M32 == featurelib.STATS:
                    prefix,_,index=path.rpartition("/")
                    if index.isdecimal():
                        raw.add(prefix+"/"+str(int(index)))
            except ValueError:
                continue
        if edit["mode"]!="gang":
            continue
        slot_match=(gang_fields.SLOT_ITEM_PATH.fullmatch(path) or gang_fields.STILT_TAKEN_PATH.fullmatch(path))
        if slot_match:
            owner,slot=slot_match.groups()
            identity=(owner,int(slot))
            if identity in slot_edits:
                raise EditorError("bad_request","Apply one edit at a time to a saved item key and its paired Taken flag.")
            slot_edits.add(identity)
            continue
        if not path.startswith("/gang/") or path.count("/")!=3:
            continue
        _,_,who,key=path.split("/")
        if who in locations and key in ("loot","hideout","clear"):
            slot_operations.add(who)
        if who == "partner" and key in bases:
            if key in partner_edits:
                raise EditorError("bad_request", "Choose one edit for each saved partner counter.")
            partner_edits.add(key)
        elif who=="all" and key in bases and key!="cleared":
            direct.append((engine.ALL,key))
        elif who==gang_fields.STILT_ID:
            if key in gang_fields.STILT_SCALARS:
                if key in stilt_edits:
                    raise EditorError("bad_request", "Choose one edit for each saved Stilt House record.")
                stilt_edits.add(key)
        elif who in gang_fields.QUAL and key in bases:
            direct.append((gang_fields.QUAL[who],key))
            linked.add((engine.ALL,key))
            refresh_progress |= key=="cleared"
        elif who in locations and key=="clear":
            # The legacy helper recounts five totals across all gangs.
            recount=True
            linked.update((qual,name) for qual in (*gang_fields.QUAL.values(),engine.ALL)
                          for name in gang_fields.TOTAL_LABELS)
            refresh_progress=True
        elif who in locations:
            keys={"hits":("hits","uniqueHits"),"loot":("itemsFound",),
                  "hideout":("itemsFound","cleared")}.get(key,())
            for name in keys:
                linked.update(((gang_fields.QUAL[locations[who]],name),(engine.ALL,name)))
            refresh_progress |= key=="hideout"
    if any(owner in slot_operations for owner,_ in slot_edits):
        raise EditorError("bad_request","Apply the saved item key separately from linked loot changes at this hideout.")
    if recount and stilt_edits:
        raise EditorError("bad_request", "Apply the Stilt House record separately from the hideout recount.")
    if raw and (linked or direct or slot_edits or slot_operations or partner_edits or stilt_edits):
        fields=category_views.StatFields(editor)
        for key in partner_edits:
            field = fields.get("", bases[key], engine.ALL, gang_fields.PARTNER_OWNER)
            if field and field["path"] in raw:
                raise EditorError("bad_request", "Apply this partner counter separately from its raw or Cheats control.")
        stilt_keys=gang_fields.STILT_SCALARS if recount else stilt_edits
        for key in stilt_keys:
            base=gang_fields.STILT_SCALARS[key][0]
            field=fields.get("",base,0,int(gang_fields.STILT_ID,16))
            if field and field["path"] in raw:
                raise EditorError("bad_request", "Apply the raw Stilt House record separately from its direct edit or the hideout recount.")
        slots=slot_edits | {(owner,slot) for owner in slot_operations
                            for slot in range(1,len(gang_fields.SLOT_KEYS)+1)}
        for owner,slot in slots:
            for base in (engine.B_SLOT_ITEM,engine.B_SLOT_TAKEN):
                field=fields.get("",base,gang_fields.SLOT_KEYS[slot-1],int(owner,16))
                if field and field["path"] in raw:
                    raise EditorError("bad_request","Apply the raw slot edit separately from changes to its saved key or linked loot.")
        for qual,key in set(direct)|linked:
            field=fields.get("",bases[key],qual)
            if field and field["path"] in raw:
                direct.append((qual,key))
        if refresh_progress:
            for base,qual in (("totalprogressmade",engine.ALL),checklist.OVERALL):
                field=fields.get("",base,qual)
                if field and field["path"] in raw:
                    raise EditorError("bad_request","Apply the gang clearance edit separately from manual checklist percentages.")
    if len(set(direct))!=len(direct) or linked.intersection(direct):
        raise EditorError("bad_request","This gang counter is already affected by another edit. Apply one change first, then review the updated totals.")


def apply_kit_flags(stage, changes):
    """Validate all kit identities and write their Boolean values in one pass."""
    controls, stats = category_views.kit_collected_controls(stage,[c["path"] for c in changes])
    updated = {}
    for edit in changes:
        field = controls.get(edit["path"])
        if edit["section"] != "0635cbd9" or not field:
            raise EditorError("not_editable","Choose a verified kit flag.")
        if type(edit["value"]) is not bool:
            raise EditorError("bad_value","Kit collected must be checked or unchecked.")
        if edit["expected"] != field["expected"]:
            raise EditorError("stale_field","The kit flag changed. Reload before editing.")
        if field["value"] == edit["value"]:
            continue
        base, qualifier, owner = field["expected"][:3]
        location = stats.where[(base,qualifier,owner)]
        if location in updated:
            raise EditorError("bad_request","Choose one edit for each saved kit flag.")
        updated[location]=edit["value"]
        stats.set(base,qualifier,edit["value"],"Kit collected",owner)
    if not updated:
        return
    try:
        text, log = stats.apply()
        observed = featurelib.Stats(text)
        if observed.tables != stats.tables or observed.groups.keys() != stats.groups.keys() or len(log) != len(updated):
            raise EditorError("write_failed","The kit batch did not verify.")
        for group, original in stats.groups.items():
            values = [updated.get((group,i),v) for i,v in enumerate(original["value"])]
            if observed.groups[group] != {**original,"value":values}:
                raise EditorError("write_failed","The kit batch changed an unrelated stat.")
        original = stage.working_path.read_bytes()
        save = featurelib.Save(original)
        save.set_text(featurelib.STATS,text)
        built = save.build()
        if featurelib.Save(built).secs != save.secs:
            raise EditorError("write_failed","The kit flags did not survive the save rebuild.")
    except (featurelib.money.SaveError,KeyError,ValueError,TypeError) as exc:
        raise EditorError("write_failed","The kit batch could not be verified.") from exc
    stage._commit(built,"0635cbd9","/kit-flags","Kit collected",None,log)


def batch(editor, body, verify, preview=False):
    try:
        return _batch(editor,body,verify,preview)
    except (EditorError,featurelib.FeatureError,money.SaveError) as exc:
        import inventory_capacity
        capacity=inventory_capacity.failed(editor.working_path.read_bytes,exc)
        if capacity is None:raise
        failure=EditorError('item_limit',inventory_capacity.failure_message(capacity))
        failure.inventory_capacity=capacity
        raise failure from exc


def _batch(editor, body, verify, preview=False):
    original = editor.working_path.read_bytes()
    revision = digest(original)
    if body.get('working') != str(editor.working_path) or body.get('revision') != revision:
        raise EditorError('stale_field', 'The working save changed. Reload before applying.')
    changes = body.get('changes')
    if not isinstance(changes, list) or not changes:
        raise EditorError('bad_request')
    record_targets=set()
    for change in changes:
        if (not isinstance(change,dict) or not isinstance(change.get("path"),str)
                or (change.get("mode") is not None and not isinstance(change["mode"],str))
                or "expected" not in change or "value" not in change
                or (change.get("mode")!="studio" and not isinstance(change.get("section"),str))):
            raise EditorError("bad_request","Incomplete edit. Reload the save before trying again.")
        if change.get("mode") in ("card","collection",progress_fields.OCIO_MODE,"robbery","scan","stunt_run_value","kit_collected",
                                   gang_fields.DISCOVERY_MODE,region_visits.MODE,range_counters.MODE,weapon_discovery.MODE,
                                   "mission_total",animal_stat_creation.MODE):
            target=(change["mode"],change["section"].lower(),change["path"].lower())
            if target in record_targets:
                raise EditorError("bad_request","This record has multiple changes to the same field. Choose one value.")
            record_targets.add(target)
    # Raw fields may omit mode. Reward checks must see the same shape as browser edits.
    changes=[c if "mode" in c else dict(c,mode=None) for c in changes]
    import tackle_fields
    import dacity_coin
    import safehouse_stock
    import key_cloner_access
    import tool_access
    if any(c["mode"]==tool_access.MODE for c in changes):tool_access.check_conflicts(changes,EditorError)
    import optional_cheats
    if any(c["mode"]==optional_cheats.MODE for c in changes):optional_cheats.check_conflicts(featurelib.Save(original),changes,EditorError)
    import race_access
    if any(c["mode"]==race_access.MODE for c in changes):race_access.check_conflicts(changes,EditorError)
    if any(c["mode"]==key_cloner_access.MODE for c in changes):key_cloner_access.check_conflicts(featurelib.Save(original),changes,EditorError)
    import weapon_coupons
    import phone_cases
    import phone_items
    import reward_documents
    import garage_shop_services
    import garage_listings
    import property_rewards
    if any(c["mode"]==property_rewards.MODE for c in changes):property_rewards.check_conflicts(featurelib.Save(original),changes,EditorError)
    if any(c["mode"]==stunt_liveries.MODE for c in changes):stunt_liveries.check_conflicts(featurelib.Save(original),changes,EditorError)
    import treasure_unlocks
    import bank_payees
    if any(c["mode"] in (bank_payees.FLAG_MODE,bank_payees.TOP_FUN_MODE) for c in changes):bank_payees.check_conflicts(changes,EditorError,featurelib.Save(original))
    if any(c["mode"]==treasure_unlocks.MODE for c in changes):treasure_unlocks.check_conflicts(changes,EditorError)
    if any(c["mode"]=="catalog_unlock" for c in changes):
        import clothing_shop
        clothing_shop.check_conflicts(featurelib.Save(original),changes,EditorError)
        import weapon_shop_offers
        weapon_shop_offers.check_conflicts(featurelib.Save(original),changes,EditorError)
        import linked_shop_offers
        linked_shop_offers.check_conflicts(featurelib.Save(original),changes,EditorError)
        import advanced_reward_flags
        advanced_reward_flags.check_conflicts(featurelib.Save(original),changes,EditorError)
    if any(c["mode"]==garage_listings.MODE for c in changes):
        garage_listings.check_conflicts(featurelib.Save(original),changes,EditorError)
    if any(c["mode"]==garage_shop_services.SALES_MODE for c in changes):garage_shop_services.check_sales_conflicts(changes,EditorError)
    if any(c["mode"]==garage_shop_services.MODE for c in changes):
        garage_shop_services.check_conflicts(featurelib.Save(original),changes,EditorError)
    import social_feed
    feed_edits=[c for c in changes if c["mode"]==social_feed.MODE]
    if feed_edits and any(c["mode"]!=social_feed.MODE and (str(c.get("section", "")).lower().removeprefix("0x")==social_feed.SECTION or c["mode"]=="studio" and c["path"]=="story-event/collab1010") for c in changes):
        raise EditorError("bad_request","Review social feed flags separately from the dedicated story event or raw social section.")
    import saved_media
    if any(c["mode"]==saved_media.MODE for c in changes):saved_media.check_conflicts(changes,EditorError)
    import tutorial_prompts
    if any(c["mode"]==tutorial_prompts.MODE for c in changes):tutorial_prompts.check_conflicts(changes,EditorError)
    import ambient_interactions
    ambient_edits=[c for c in changes if c["mode"]==ambient_interactions.MODE]
    if ambient_edits and any(c["mode"]!=ambient_interactions.MODE and str(c.get("section", "")).lower().removeprefix("0x")==ambient_interactions.SECTION for c in changes):
        raise EditorError("bad_request","Apply the recorded interactions separately from raw interaction changes.")
    import heist_fields
    heist_edits=[c for c in changes if c["mode"]==heist_fields.MODE]
    if heist_edits and any(c["mode"]!=heist_fields.MODE and str(c.get("section", "")).lower().removeprefix("0x")==heist_fields.SECTION for c in changes):
        raise EditorError("bad_request","Apply the bank preparation separately from raw heist board changes.")
    import message_history
    if any(c["mode"]==message_history.MODE for c in changes):message_history.check_conflicts(changes,EditorError)
    import phone_settings
    if any(c["mode"]==phone_settings.MODE for c in changes):phone_settings.check_conflicts(changes,EditorError)
    import body_shapes
    if any(c["mode"]==body_shapes.MODE for c in changes):body_shapes.check_conflicts(changes,EditorError)
    import character_schedules
    if any(c["mode"]==character_schedules.MODE for c in changes):character_schedules.check_conflicts(changes,EditorError)
    import active_content_tags
    if any(c["mode"]==active_content_tags.MODE for c in changes):active_content_tags.check_conflicts(changes,EditorError)
    import world_event_membership
    if any(c["mode"]==world_event_membership.MODE for c in changes):world_event_membership.check_conflicts(changes,EditorError)
    import house_paint
    if any(c["mode"]==house_paint.MODE for c in changes):house_paint.check_conflicts(changes,EditorError)
    import persistent_character_deaths
    if any(c["mode"]==persistent_character_deaths.MODE for c in changes):persistent_character_deaths.check_conflicts(changes,EditorError)
    import story_unlocks
    if any(c["mode"]==story_unlocks.MODE for c in changes):story_unlocks.check_conflicts(changes,EditorError)
    gate_targets={(c["section"].lower().removeprefix("0x"),c["path"]) for c in changes if c["mode"]=="help_gate"}
    if any(c["mode"]!="help_gate" and (str(c.get("section","")).lower().removeprefix("0x"),c["path"]) in gate_targets for c in changes):
        raise EditorError("bad_request","Choose one edit for each story-linked Help gate.")
    import watch_world_records
    watch_world_edits=[c for c in changes if c["mode"]==watch_world_records.MODE]
    if watch_world_edits:watch_world_records.check_conflicts(changes,EditorError)
    card_pickups = set()
    transfers=[c for c in changes if c["mode"]=="studio" and c["path"]==card_world_transfer.PATH]
    if len(transfers)>1:
        raise EditorError("bad_request","Choose one matched capture at a time.")
    kits = [c for c in changes if c.get("mode") == "kit_collected"]
    if kits:
        kit_paths = {c["path"] for c in kits}
        for change in changes:
            if change["mode"] == "kit_collected" or str(change.get("section","")).lower().removeprefix("0x") != "0635cbd9":
                continue
            canonical = "/".join(str(int(part)) if re.fullmatch(r"[0-9]{1,14}",part) else part
                                 for part in change["path"].split("/"))
            if canonical in kit_paths:
                raise EditorError("bad_request","Choose either the kit flag or its raw stat edit.")
    import visit_fields
    visit_plan=visit_fields.plan(editor,changes,EditorError)
    visit_keys={key for key,_,_,_ in visit_plan}
    collection_times = progress_fields.plan_collection_times(editor._save, changes, EditorError)
    progress_fields.check_ocio_batch(editor._save, changes, EditorError)
    stats_paths = Counter(c["path"] for c in changes if c.get("section") == "0635cbd9")
    repeated_paths = {path for path, count in stats_paths.items() if count > 1}
    if repeated_paths and any(field["path"] in repeated_paths for field in category_views.race_history(editor)):
        raise EditorError("bad_request", "Choose one edit for each saved racing counter.")
    if any(change.get("mode") == "gym_membership" for change in changes):
        fields = category_views.StatFields(editor)
        counter = category_views.gym_membership_counter(fields, category_views.duplicate_stat_keys(fields.stats))
        if counter and any(change.get("section") == "0635cbd9" and change["path"] == counter["path"]
                           for change in changes):
            raise EditorError("bad_request", "Apply the stored gym counter separately from adding a membership.")
    range_counters.check_batch(editor, changes, EditorError)
    weapon_discovery.check_batch(editor, changes, EditorError)
    studied_fields.check_batch(editor, changes, EditorError)
    robbery_sums=robbery_fields.plan_completion_sums(editor._save,changes,EditorError)
    robbery_fields.check_history_batch(editor._save, changes, EditorError)
    robbery_fields.check_bank_records_batch(editor._save, changes, EditorError)
    robbery_fields.check_extra_branch_batch(editor._save, changes, EditorError)
    challenge_counters.check_batch(editor._save, changes, EditorError)
    try:
        contact_progress.check_batch(editor,changes,EditorError)
    except contact_progress.READ_ERRORS as exc:
        raise EditorError("not_editable", "The target deck counters could not be verified.") from exc
    last_mission.check_batch(editor._save, changes, EditorError)
    cheat_extras.check_batch(editor._save, changes, EditorError)
    additional_stats.check_batch(changes, EditorError)
    animal_history.check_batch(editor, changes, EditorError)
    import hunting_sales
    hunting_sales.check_batch(editor._save,changes,EditorError)
    animal_stat_creation.check_batch(changes, EditorError)
    try:
        challenge_scores.check_batch(editor._save, changes, EditorError)
    except challenge_scores.READ_ERRORS as exc:
        raise EditorError("not_editable", "The saved challenge scores could not be verified.") from exc
    check_gang_totals(editor, changes)
    edited_discovery = {c["path"].rsplit("/", 1)[0] for c in changes if c["mode"] == gang_fields.DISCOVERY_MODE}
    if any(c["mode"] == "gang" and c["path"].endswith(("/hideout", "/clear"))
           and c["path"].rsplit("/", 1)[0] in edited_discovery for c in changes):
        raise EditorError("bad_request", "Apply the saved discovery flag separately from linked changes to this hideout.")
    fog_edits=[c for c in changes if c['mode']=='studio' and c['path']=='fog']
    if len(fog_edits)>1:
        raise EditorError('bad_request','Choose one map discovery operation.')
    if fog_edits and any(c['mode']==region_visits.MODE for c in changes):
        raise EditorError("bad_request", "Apply individual region visits separately from bulk map discovery.")
    region_edits=[c for c in changes if c['mode']==region_visits.MODE]
    if fog_edits or region_edits:
        visit_paths=[r['sourcePath'] for r in region_visits.fields(featurelib.Save(original),editor._stat_value_path).values()]
        if any(c['mode'] is None and str(c.get('section','')).lower().removeprefix('0x')==region_visits.SECTION and
               any(p==c['path'] or p.startswith(c['path'].rstrip('/')+'/') or c['path'].startswith(p+'/') for p in visit_paths)
               for c in changes):
            raise EditorError('bad_request','Apply raw visit changes separately from this map operation.')
    preset = any(c.get("mode")=="studio" and c.get("path")=="preset" for c in changes)
    if preset:
        if len(changes)!=1 or changes[0].get("expected")!=revision:
            raise EditorError("bad_request","Apply the preset separately from other edits.")
        selected = changes[0].get("value")
        plan,choices = preset_plan(editor,original)
        if isinstance(selected,list):
            rejected=[r["name"]+" · "+r["reason"] for r in plan["rewards"]
                      if r["name"] in selected and r["name"] not in choices]
            if rejected:
                raise EditorError("bad_request"," · ".join(rejected)+". Nothing applied.")
        if (not isinstance(selected,list) or not selected or
                any(not isinstance(x,str) or x not in choices for x in selected)
                or len(set(selected))!=len(selected)):
            raise EditorError("bad_request","Choose available preset options once each.")
        changes = [edit for name in selected for edit in choices[name]]
    with tempfile.TemporaryDirectory(dir=editor.work_dir) as folder:
        stage = copy.copy(editor)
        stage.work_dir = Path(folder)
        stage.working_path = Path(folder)/'working.sarc'
        stage.working_path.write_bytes(original)
        stage._staging = True
        stage._history, stage._undo_stack, stage._redo_stack = [], [], []
        stage._save = featurelib.Save(original)
        stage._weapon_data_cache = stage._completion_actuals_cache = None
        packed = [c for c in changes if c.get("mode") == "catalog_state"]
        if packed:
            import progression_catalog
            if len(packed) != len(changes):
                raise EditorError("bad_request", "Apply advanced unlock states separately from other edits.")
            saved = progression_catalog.read(original)["savedUnlocks"]
            targets = {(r["section"],r["path"]):r["value"] for r in saved}
            for c in packed:
                target = (c["section"],c["path"])
                if (target not in targets or type(c["expected"]) is not int
                        or targets.pop(target) != c["expected"]):
                    raise EditorError("stale_field", "Review the saved unlock state again.")
                if type(c["value"]) is not int or not 0 <= c["value"] <= 255:
                    raise EditorError("bad_value", "Enter a whole unlock state from 0 to 255.")
            changes = [dict(c, mode=None) for c in changes]
        actions = [c for c in changes if c.get("mode") == "action_score"]
        if actions:
            import progression_catalog
            built = progression_catalog.update_actions(original, changes, EditorError)
            stage._commit(built, "3000010d", "/action_score", "Action scores edited", 0, len(actions))
        profile = [c for c in changes if c.get("mode") == "profile_award"]
        if profile:
            import progression_catalog
            built = progression_catalog.complete_profile(stage.working_path.read_bytes(), changes, EditorError)
            stage._commit(built, "3000010d", "/profile_award", "Profile awards completed", 0, len(profile))
        base_grants=[c for c in changes if c.get("mode")==base_weapon_grants.MODE]
        if len(base_grants)>1 or (base_grants and base_grants[0]["path"]!=base_weapon_grants.BATCH):
            raise EditorError("bad_request","Stage base weapon grants as one inventory batch.")
        covered_bases=set()
        if base_grants:
            grant=base_grants[0]
            # A selected variant can supply its base. Give that pair together so
            # kit-less base recipes do not look like damaged inventory mid-batch.
            offered=variant_fields.fields(original) if any(c["mode"]=="variant_owner" for c in changes) else {}
            for change in changes:
                if change["mode"]!="variant_owner":
                    continue
                requested=change["value"] if change["path"]=="/variant_owner/batch" else {change["path"]:change["value"]}
                if not isinstance(requested,dict):
                    continue
                for path,wanted in requested.items():
                    field=offered.get(path)
                    if wanted is True and field and variant_fields.ownership(field) is False and not field["readOnly"]:
                        _,_,who,key=path.split("/")
                        base=variant_fields.CATALOG[int(key,16)][0]
                        covered_bases.add(f"/base_weapon_grant/{who}/{base:08x}")
            try:
                base_weapon_grants.update(stage,grant["section"],grant["path"],grant["value"],grant["expected"],
                                          EditorError,covered_bases)
            except base_weapon_grants.READ_ERRORS as exc:
                raise EditorError("not_editable",f"The base weapon grant could not verify ({exc}). Inventory unchanged.") from exc
        discoveries=[c for c in changes if c.get('mode')=='vehicle_discovery']
        effects=discover_models(stage,discoveries) if discoveries else []
        weapons=[c for c in changes if c.get("mode")==weapon_discovery.MODE]
        if weapons:
            try:
                effects.extend(weapon_discovery.apply(stage,weapons,EditorError))
            except weapon_discovery.READ_ERRORS as exc:
                raise EditorError("not_editable","The saved weapon discovery could not be verified.") from exc
        standouts=[c for c in changes if c.get('mode')=='standout_discovery']
        if standouts:
            import standout_discovery
            effects.extend(standout_discovery.apply(stage,standouts,EditorError))
        import animal_discovery
        animals = [change for change in changes if change.get("mode") == "animal_discovery"]
        animal_picks = {}
        if animals:
            for change in animals:
                target = animal_discovery.target(change.get("path"))
                if (change.get("section") != "dbf71c51" or not target or change.get("expected") is not False
                        or change.get("value") is not True):
                    raise EditorError("bad_request", "Select only undiscovered animals.")
                ident, flag = target
                if ident in animal_picks:
                    raise EditorError("bad_request", "Choose one discovery option for each animal.")
                animal_picks[ident] = flag
            examined = [ident for ident, flag in animal_picks.items() if flag == 3]
            try:
                updated = animal_discovery.apply(stage.working_path.read_bytes(), list(animal_picks), examined=examined)
            except featurelib.FeatureError as exc:
                raise EditorError("not_editable", "Animal discoveries or counters changed. Reload and review your selection.") from exc
            names = [entry["label"] for entry in compendium.CANDIDATES[compendium.T_ANIMALS]
                     if f'{entry["hash"]:08x}' in animal_picks]
            stage._commit(updated, "dbf71c51", "/animals", "Animals discovered", [], names)
            main, standard = animal_discovery.STUDIED, animal_discovery.TABS
            start = featurelib.Stats(featurelib.Save(original).text(featurelib.STATS))
            end = featurelib.Stats(featurelib.Save(updated).text(featurelib.STATS))
            heading = "Animals discovered" if examined else "Animals marked as seen"
            note = f"Marked examined · {len(examined)}. Species statistics stay unchanged." if examined else "Examined and species statistics stay unchanged."
            effects.append(f"{heading} · {start.value(*main)} → {end.value(*main)} of 255. "
                           f"Standard · {start.value(*standard)} → {end.value(*standard)} of 232. {note}")
            offset_note = animal_discovery.other_offset_note(featurelib.Save(updated))
            if offset_note:
                effects.append(offset_note)
        examinations = animal_discovery.stage_examinations(stage, changes, EditorError)
        if examinations:
            effects.append(f"Existing sightings marked examined · {len(examinations)}. Discovery counts are kept.")
        if preset:
            kinds=[c["path"] for c in changes if c["mode"]=="preset_stunts"]
            if kinds:
                previous=stage.working_path.read_bytes()
                adjusted,summary=preset_stunts.apply(previous,kinds)
                stage._commit(adjusted,"0635cbd9","/stunt-groups","Stunt completion",None,summary)
            medals=[c["path"] for c in changes if c["mode"]=="preset_medals"]
            if medals:
                adjusted,summary=preset_medals.apply(stage.working_path.read_bytes(),medals)
                stage._commit(adjusted,"0635cbd9","/medals","Activity medals",None,summary)
        time_changes=[]
        health_rewards=[]
        story_reoffers=[]
        fittings=[c for c in changes if c.get("mode")=="gun_setup"]
        robbery_bulk=[c for c in changes if c.get("mode")=="robbery" and c.get("robberyBulk") is True and (c["mode"],c["path"]) not in visit_keys]
        story_bulk=[c for c in changes if c.get("mode")=="game_stat" and c.get("storyBulk") is True]
        staged_ranges = not preset and range_counters.stage_results(stage, changes, EditorError)
        import collection_bulk
        try:
            bulk_collections = collection_bulk.stage(stage, changes, EditorError)
        except collection_bulk.READ_ERRORS as exc:
            raise EditorError("not_editable", "The collection records or available inventory space could not be verified.") from exc
        card_pickups.update(int(c["path"][-8:], 16) for c in changes
                            if c["mode"] == "card" and c["path"] in bulk_collections
                            and c.get("collectionBulk") is True)
        import activity_auto
        try:
            staged_stunts = activity_auto.stage_stunts(stage,changes,EditorError)
        except (featurelib.FeatureError,ValueError,TypeError,KeyError,IndexError) as exc:
            raise EditorError("not_editable", "The stunt reference results could not be verified.") from exc
        try:
            staged_challenges = challenge_counters.stage_completions(stage,changes,EditorError)
        except challenge_counters.READ_ERRORS as exc:
            raise EditorError("not_editable", "The challenge completion records could not be verified.") from exc
        effects.extend(visit_fields.stage(stage,visit_plan,EditorError))
        effects.extend(region_visits.stage(stage,original,region_edits,EditorError))
        for change in ([] if staged_ranges else changes):
            mode = change.get('mode')
            if (mode,change["path"]) in visit_keys:continue
            if mode in ("gun_setup", challenge_scores.MODE):
                continue
            if mode=="robbery" and change.get("robberyBulk") is True:
                continue
            if mode=="game_stat" and change.get("storyBulk") is True:
                continue
            if change["path"] in bulk_collections and change.get("collectionBulk") is True:
                continue
            if change["path"] in staged_stunts and change.get("stuntAuto") is True:
                continue
            if change["path"] in staged_challenges and change.get("challengeBulk") is True:
                continue
            if mode=="memory_flag" and change["path"] in examinations:
                continue
            if mode in ('vehicle_discovery', 'standout_discovery', 'animal_discovery', 'kit_collected', 'catalog_unlock', 'pocket_supply', 'variant_award_history', 'phone_contact', 'phone_news', phone_settings.MODE, message_history.MODE, 'story_hair', 'shop_intro', 'help_gate', story_unlocks.MODE, persistent_character_deaths.MODE, active_content_tags.MODE, world_event_membership.MODE, watch_world_records.MODE, "range_milestone_match", house_paint.MODE, character_schedules.MODE, body_shapes.MODE, 'range_waiver', 'tattoo_edit', 'encounter_expiry', 'barber_edit', 'radio_unlock', 'salon_edit', 'vest_colour', 'hunting_sale', region_visits.MODE, heist_fields.MODE, ambient_interactions.MODE, tutorial_prompts.MODE, saved_media.MODE, social_feed.MODE, tackle_fields.MODE, dacity_coin.MODE, safehouse_stock.MODE, key_cloner_access.MODE, tool_access.MODE, optional_cheats.MODE, race_access.MODE, weapon_coupons.MODE, phone_cases.MODE, phone_items.MODE, reward_documents.MODE, garage_shop_services.MODE, garage_shop_services.SALES_MODE, garage_listings.MODE, treasure_unlocks.MODE, bank_payees.PAYEE_MODE, bank_payees.FLAG_MODE, bank_payees.TOP_FUN_MODE, stunt_liveries.MODE, property_rewards.MODE,
                        base_weapon_grants.MODE, weapon_discovery.MODE, progress_fields.COLLECTION_TIME_MODE) or (
                    preset and mode in ("preset_stunts", "preset_medals", "range_award")):
                continue
            expected = change['expected']
            if mode in ('garage', 'wardrobe'):
                if expected != revision:
                    raise EditorError('stale_field','Inventory changed. Reload the save.')
                expected = digest(stage.working_path.read_bytes())
            if mode == 'variant_owner' and stage._history:
                batched = change["path"] == "/variant_owner/batch"
                if batched and not isinstance(expected, dict):
                    raise EditorError("bad_value", "Invalid ownership request")
                requested = expected if batched else {change["path"]: expected}
                old = variant_fields.fields(original)
                now = variant_fields.fields(stage.working_path.read_bytes())
                for key in requested:
                    if (key not in old or key not in now or old[key]['expected'] != requested[key]
                            or old[key]['value'] != now[key]['value']):
                        raise EditorError('stale_field','Variant ownership changed.')
                expected = ({key:now[key]['expected'] for key in requested} if batched
                            else now[change["path"]]["expected"])
            if mode=='studio':
                data=stage.working_path.read_bytes()
                if expected!=revision: raise EditorError('stale_field')
                value=change['value']
                path=change['path']
                if path=='clock':
                    if not re.fullmatch(r'(?:[01][0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9])?',str(value)):
                        raise EditorError('bad_value','Choose a valid time.')
                    import time_records
                    previous_time=time_records.check_clock(data)
                    hour,minute,*seconds=map(int,value.split(':'))
                    second=seconds[0] if seconds else world.read(data)['clock']['second']
                    built,log=world.apply(data,{'time':{'hour':hour,'minute':minute,'second':second}})
                    checked_time=time_records.check_clock(built)
                    log[0].update({"from":previous_time,"to":checked_time})
                    for old,new in zip(time_records.clock_report(data)["entries"],time_records.clock_report(built)["entries"],strict=True):
                        time_changes.append(dict(label=old["label"],path=old["path"],before=old["value"],after=new["value"]))
                    clock=world.read(built)['clock']
                    if (clock['hour'],clock['minute'],clock['second'])!=(hour,minute,second): raise EditorError('write_failed')
                elif path=='magazine_styles' and value is True:
                    import style_rewards
                    built,log=style_rewards.apply(data,EditorError)
                    effects.extend(log)
                elif path=='fog':
                    built,log,summary=region_visits.map_discovery(stage,original,data,value,EditorError)
                    effects.extend(summary)
                elif path==card_world_transfer.PATH:
                    continue
                elif re.fullmatch(r"/card-pickup/[0-9a-f]{8}", path) and value is True:
                    card_pickups.add(int(path[-8:], 16))
                    continue
                elif path.startswith("story-event/"):
                    if type(value) is not str or value not in story_events.SECTIONS or path != "story-event/"+value or value in story_reoffers:
                        raise EditorError("bad_request","Choose a supported story event once.")
                    story_reoffers.append(value)
                    continue
                elif path.startswith("health-reward/"):
                    if type(value) is not str or value not in progress_fields.RACE_REWARDS or path != "health-reward/"+value or value in health_rewards:
                        raise EditorError("bad_request","Choose one verified race reward at a time.")
                    health_rewards.append(value)
                    continue
                elif value in ('lucia','jason') and path in ("repair", "repair/"+value):
                    if path != "repair":
                        before_repair=next(c for c in invrepair.read(original)["characters"] if c["key"]==value)
                        now=next(c for c in invrepair.read(data)["characters"] if c["key"]==value)
                        if before_repair["state"]!="repairable" or now!=before_repair:
                            raise EditorError("stale_field","The inventory repair changed. Review Save health again.")
                    built,log=invrepair.apply(data,{'characters':[value]})
                    if not any(x['key']==value and x['state']=='ok' for x in invrepair.read(built)['characters']):
                        raise EditorError('write_failed')
                    stage._commit(built,'studio',path,"Inventory repair · "+value.title(),None,log)
                    continue
                else: raise EditorError('bad_request')
                stage._commit(built,'studio',path,path,None,log)
                continue
            if mode=='time_record':
                import time_records
                timer=time_records.validate(stage,change['section'],change['path'],change['value'])
                time_changes.append(dict(label=timer["label"],path=timer["path"],before=timer["value"],after=change["value"]))
                mode=None
            if mode in ("profile_award", "action_score"):
                continue
            stage.update(change['section'],change['path'],change['value'],expected,mode,
                         expected_map_best=change.get("expectedMapBest"), card_pickups=card_pickups)
        robbery_fields.stage_location_bulk(stage,robbery_bulk,EditorError)
        category_views.stage_story_results(stage,story_bulk,EditorError)
        story_events.stage(stage,original,story_reoffers,EditorError)
        if heist_edits:effects.extend(heist_fields.apply(stage,original,heist_edits,EditorError))
        if ambient_edits:effects.extend(ambient_interactions.apply(stage,original,ambient_edits,EditorError))
        prompt_edits=[c for c in changes if c.get("mode")==tutorial_prompts.MODE]
        if prompt_edits:effects.extend(tutorial_prompts.apply(stage,original,prompt_edits,EditorError))
        media_edits=[c for c in changes if c.get("mode")==saved_media.MODE]
        if media_edits:effects.extend(saved_media.apply(stage,original,media_edits,EditorError))
        if feed_edits:effects.extend(social_feed.apply(stage,original,feed_edits,EditorError))
        if health_rewards:
            original_rewards=health_race_rewards(editor)
            current_rewards=health_race_rewards(stage)
            for mode in health_rewards:
                grant=current_rewards.get(mode)
                if not grant or grant!=original_rewards.get(mode):
                    raise EditorError("stale_field","The saved gold results or reward changed. Review Save health again.")
                stage.update(grant["section"],grant["path"],grant["value"],grant["expected"],mode)
        if kits:
            apply_kit_flags(stage,kits)
        if base_grants:
            base_weapon_grants.verify_requested(stage.working_path.read_bytes(),base_grants[0]["value"],EditorError)
        if collection_times:
            adjusted, reviewed = progress_fields.apply_collection_times(
                stage.working_path.read_bytes(), collection_times, EditorError)
            if reviewed:
                for item in reviewed:
                    item["label"] = category_views.collection_time_record_name(int(item["path"][-8:], 16)) + " · Recorded time (UTC)"
                time_changes.extend(reviewed)
                stage._commit(adjusted, progress_fields.COLLECTION_TIME_SECTION, "/collection_time", "Collection timestamps",
                              {item["path"]: item["before"] for item in reviewed},
                              {item["path"]: item["after"] for item in reviewed})
        if fittings:
            import gun_setups
            try:
                effects.extend(gun_setups.apply(stage,fittings,EditorError))
            except (featurelib.FeatureError,gun_setups.gg.money.SaveError,ValueError,KeyError,IndexError,TypeError) as exc:
                raise EditorError("not_editable","Unable to verify this gun setup. Nothing applied.") from exc
        offers=linked_race_rewards(editor,stage,changes) if ((preset and "racechallenges" in medals) or any(c.get("mode")=="race_medal" for c in changes)) else []
        if ((preset and "stuntjumps" in kinds) or any(c.get("mode") in ("stunt_jump","stunt_challenge") for c in changes)) and not any(c.get("path")=="/cheat/fde0f9ee" for c in changes):
            def jump_count(save):
                return preset_stunts.jump_count(save.text(featurelib.STATS))
            before,after=jump_count(editor._save),jump_count(stage._save)
            if before is not None and after is not None and (before<50)!=(after<50):
                old=nitrous_status(original)
                grant=before<50 and old is False
                remove=after<50 and old is True and session_grant(editor,"/cheat/fde0f9ee")
                if (grant or remove) and nitrous_status(stage.working_path.read_bytes()) is old:
                    offers.append(dict(mode="nitrous",action="Grant" if grant else "Remove",name="Unlimited Nitrous",
                                       group="Stunt jumps",before=before,after=after,needed=50))
        if ((preset and "stuntjumps" in kinds) or any(c.get("mode") in ("stunt_jump","stunt_challenge") for c in changes)):
            offers.extend(stunt_liveries.offers(editor,stage,changes,session_grant))
        if any(c.get("mode")=="challenge" for c in changes):
            import challenge_rewards
            offers.extend(challenge_rewards.offers(original,stage.working_path.read_bytes(),changes))
        if any(c.get("mode") in ("collection","card","scan") for c in changes):
            import challenge_rewards
            offers.extend(challenge_rewards.collectible_offers(original,stage.working_path.read_bytes(),changes))
        if any(c.get("mode") in ("collection","gang") for c in changes):
            import watch_rewards
            offers.extend(watch_rewards.offers(original,stage,changes,EditorError))
            import gang_rewards
            offers.extend(gang_rewards.offers(editor._save,stage,changes,effects))
        linked_edits=[c["expected"] for c in changes if c.get("mode") in ("weapon_stat","consumption_stat","mission_total")
                      or (c.get("mode")=="money_stat" and c["expected"][0]==featurelib.h("numpurchased"))]
        if linked_edits:
            import weapon_records
            explicit={c["path"] for c in changes if c.get("section")=="0635cbd9"}
            links=weapon_records.linked_totals(editor,stage._save.text(featurelib.STATS),
                                                linked_edits,explicit,EditorError)
            if links:
                from progress_compare import duration
                labels={}
                if any(c.get("mode") == "mission_total" for c in changes):
                    import mission_totals
                    labels.update({v["path"]:(r["label"], "count") for r in mission_totals.rows(editor)
                                   for v in r["values"] if v["label"] == "Total"})
                if any(c[0]==featurelib.h("numpurchased") for c in linked_edits):
                    import money_history
                    labels.update({v["path"]:(r["label"],"purchase count") for r in money_history.rows(editor)
                                   for v in r["values"] if v.get("purchaseCount") and v["label"]=="Total"})
                weapon_tabs=("guns","melee","explosives") if any(
                    c[0] in (featurelib.h("kills"),featurelib.h("heldduration")) for c in linked_edits) else ()
                labels.update({v["path"]:(r["label"],v["label"]) for tab in weapon_tabs
                        for r in editor._weapon_fields(tab) for v in r["values"]
                        if v["label"] in ("Held time","Kills") and v.get("path")})
                import consumption_records
                if any((c[0], c[3]) in consumption_records.HISTORY_LINKS for c in linked_edits):
                    labels.update({v["path"]:(r["historyGroup"]+" · "+r["label"], "count")
                                   for r in consumption_records.history_rows(editor) for v in r["values"]
                                   if v["label"] == "Total"})
                if any(c[0]==featurelib.h("numconsumed") for c in linked_edits):
                    labels.update({v["path"]:(r["description"]+" · "+r["label"],"Count")
                                   for r in consumption_records.rows(editor) for v in r["values"]
                                   if v.get("path") and v["label"]=="Shared"})
                if any(c[1] in weapon_records.GEAR for c in linked_edits):
                    import category_views as cv
                    fields=cv.StatFields(editor)
                    labels.update({v["path"]:(r["label"],v["label"])
                                   for r in weapon_records.gear_rows(fields,cv.duplicate_stat_keys(fields.stats))
                                   for v in r["values"]+r["weaponHistory"] if v.get("path")})
            for pointer,old,new in links:
                stage.update("0635cbd9",pointer,new,old)
                name,label=labels.get(pointer,("Weapon","Total"))
                show=duration if label=="Held time" else str
                effects.append(f"{name} · Shared {label.lower()} · {show(old)} → {show(new)}")
        if (offers and not preview) or "rewardChoices" in body:
            decide_rewards(stage,offers,body.get("rewardChoices"))
            if preset:
                changes = changes + [dict(mode=o["mode"]) for o in offers if body["rewardChoices"][o["mode"]]]
        grants=[c["path"] for c in changes if c["mode"]=="range_award"] if preset else []
        if grants:
            adjusted,summary=range_awards.apply(stage.working_path.read_bytes(),grants)
            stage._commit(adjusted,"range_award","/range-awards","Shooting range awards",None,summary)
        for change in changes:
            if change.get("mode") == challenge_scores.MODE:
                stage.update(change["section"],change["path"],change["value"],change["expected"],challenge_scores.MODE)
        if transfers:
            effects.append(card_world_transfer.apply(editor,stage,revision,transfers[0],EditorError))
        if card_pickups:
            adjusted, summary = progress_fields.apply_card_pickups(stage.working_path.read_bytes(), card_pickups, EditorError)
            if summary["changed"]:
                stage._commit(adjusted, "studio", "/card-pickup", "Card pickups", None, summary)
            effects.append(
                f"Card pickups · {summary['world_added']} records added · "
                f"{summary['world_repaired']} repaired · {summary['world_present']} world records already present · "
                f"{summary['counts_raised'] + summary['counts_present']} pickup counts verified"
            )
        if watch_world_edits:effects.extend(watch_world_records.apply(stage,original,watch_world_edits,EditorError))
        named_unlocks=[c for c in changes if c.get("mode")=="catalog_unlock"]
        if named_unlocks:
            import progression_catalog
            progression_catalog.apply_named_unlocks(stage,original,named_unlocks,EditorError)
        supplies=[c for c in changes if c.get("mode")=="pocket_supply"]
        if supplies:
            import pocket_supplies
            pocket_supplies.apply(stage,original,supplies,EditorError)
        variant_history=[c for c in changes if c.get("mode")=="variant_award_history"]
        if variant_history:
            import variant_award_history
            variant_award_history.apply(stage,original,variant_history,EditorError)
        phone_changes=[c for c in changes if c.get("mode") in ("phone_contact","phone_news")]
        if phone_changes:
            import phone_records
            phone_records.apply(stage,original,phone_changes,EditorError)
        phone_settings_edits=[c for c in changes if c.get("mode")==phone_settings.MODE]
        if phone_settings_edits:effects.extend(phone_settings.apply(stage,original,phone_settings_edits,EditorError))
        message_edits=[c for c in changes if c.get("mode")==message_history.MODE]
        if message_edits:effects.extend(message_history.apply(stage,original,message_edits,EditorError))
        hair_changes=[c for c in changes if c.get("mode")=="story_hair"]
        if hair_changes:
            import story_hair_fields
            effects.extend(story_hair_fields.apply(stage,original,hair_changes,EditorError))
        tutorial_changes=[c for c in changes if c.get("mode")=="shop_intro"]
        if tutorial_changes:
            import shop_intro_fields
            effects.extend(shop_intro_fields.apply(stage,original,tutorial_changes,EditorError))
        gate_changes=[c for c in changes if c.get("mode")=="help_gate"]
        if gate_changes:
            import help_gates
            effects.extend(help_gates.apply(stage,original,gate_changes,EditorError))
        story_unlock_edits=[c for c in changes if c["mode"]==story_unlocks.MODE]
        if story_unlock_edits:effects.extend(story_unlocks.apply(stage,original,story_unlock_edits,EditorError))
        death_edits=[c for c in changes if c["mode"]==persistent_character_deaths.MODE]
        if death_edits:effects.extend(persistent_character_deaths.apply(stage,original,death_edits,EditorError))
        tag_edits=[c for c in changes if c["mode"]==active_content_tags.MODE]
        if tag_edits:effects.extend(active_content_tags.apply(stage,original,tag_edits,EditorError))
        world_event_edits=[c for c in changes if c["mode"]==world_event_membership.MODE]
        if world_event_edits:effects.extend(world_event_membership.apply(stage,original,world_event_edits,EditorError))
        house_edits=[c for c in changes if c["mode"]==house_paint.MODE]
        if house_edits:effects.extend(house_paint.apply(stage,original,house_edits,EditorError))
        schedule_edits=[c for c in changes if c.get("mode")==character_schedules.MODE]
        if schedule_edits:effects.extend(character_schedules.apply(stage,original,schedule_edits,EditorError))
        shape_edits=[c for c in changes if c.get("mode")==body_shapes.MODE]
        if shape_edits:effects.extend(body_shapes.apply(stage,original,shape_edits,EditorError))
        waiver_changes=[c for c in changes if c.get("mode")=="range_waiver"]
        if waiver_changes:
            import range_waivers
            effects.extend(range_waivers.apply(stage,original,waiver_changes,EditorError))
        tattoo_changes=[c for c in changes if c.get("mode")=="tattoo_edit"]
        if tattoo_changes:
            import tattoo_fields
            effects.extend(tattoo_fields.apply(stage,original,tattoo_changes,EditorError))
        encounter_changes=[c for c in changes if c.get("mode")=="encounter_expiry"]
        if encounter_changes:
            import encounter_fields
            effects.extend(encounter_fields.apply(stage,original,encounter_changes,EditorError))
        radio_changes=[c for c in changes if c.get("mode")=="radio_unlock"]
        if radio_changes:
            import radio_fields
            effects.extend(radio_fields.apply(stage,original,radio_changes,EditorError))
        hunting_changes=[c for c in changes if c.get("mode")=="hunting_sale"]
        if hunting_changes:
            effects.extend(hunting_sales.apply(stage,original,hunting_changes,EditorError))
        vest_changes=[c for c in changes if c.get("mode")=="vest_colour"]
        if vest_changes:
            import vest_fields
            effects.extend(vest_fields.apply(stage,original,vest_changes,EditorError))
        salon_changes=[c for c in changes if c.get("mode")=="salon_edit"]
        if salon_changes:
            import salon_fields
            effects.extend(salon_fields.apply(stage,original,salon_changes,EditorError))
        barber_changes=[c for c in changes if c.get("mode")=="barber_edit"]
        if barber_changes:
            import barber_fields
            effects.extend(barber_fields.apply(stage,original,barber_changes,EditorError))
        stock_edits=[c for c in changes if c["mode"]==safehouse_stock.MODE]
        if stock_edits:effects.extend(safehouse_stock.apply(stage,original,stock_edits,EditorError))
        tool_grants=[c for c in changes if c["mode"]==tackle_fields.MODE]
        if tool_grants:effects.extend(tackle_fields.apply(stage,original,tool_grants,EditorError))
        access_edits=[c for c in changes if c["mode"]==key_cloner_access.MODE]
        if access_edits:effects.extend(key_cloner_access.apply(stage,original,access_edits,EditorError))
        tool_access_edits=[c for c in changes if c["mode"]==tool_access.MODE]
        if tool_access_edits:effects.extend(tool_access.apply(stage,original,tool_access_edits,EditorError))
        optional_cheat_edits=[c for c in changes if c["mode"]==optional_cheats.MODE]
        if optional_cheat_edits:effects.extend(optional_cheats.apply(stage,original,optional_cheat_edits,EditorError))
        race_access_edits=[c for c in changes if c["mode"]==race_access.MODE]
        if race_access_edits:effects.extend(race_access.apply(stage,original,race_access_edits,EditorError))
        coupon_grants=[c for c in changes if c["mode"]==weapon_coupons.MODE]
        if coupon_grants:effects.extend(weapon_coupons.apply(stage,original,coupon_grants,EditorError))
        phone_item_grants=[c for c in changes if c["mode"]==phone_items.MODE]
        if phone_item_grants:effects.extend(phone_items.apply(stage,original,phone_item_grants,EditorError))
        case_grants=[c for c in changes if c["mode"]==phone_cases.MODE]
        if case_grants:effects.extend(phone_cases.apply(stage,original,case_grants,EditorError))
        document_grants=[c for c in changes if c["mode"]==reward_documents.MODE]
        if document_grants:effects.extend(reward_documents.apply(stage,original,document_grants,EditorError))
        coin_edits=[c for c in changes if c["mode"]==dacity_coin.MODE]
        if coin_edits:effects.extend(dacity_coin.apply(stage,original,coin_edits,EditorError))
        service_grants=[c for c in changes if c["mode"]==garage_shop_services.MODE]
        if service_grants:effects.extend(garage_shop_services.apply(stage,original,service_grants,EditorError))
        sales_edits=[c for c in changes if c["mode"]==garage_shop_services.SALES_MODE]
        if sales_edits:effects.extend(garage_shop_services.apply_sales(stage,original,sales_edits,EditorError))
        listing_edits=[c for c in changes if c["mode"]==garage_listings.MODE]
        if listing_edits:effects.extend(garage_listings.apply(stage,original,listing_edits,EditorError))
        property_edits=[c for c in changes if c["mode"]==property_rewards.MODE]
        if property_edits:effects.extend(property_rewards.apply(stage,original,property_edits,EditorError))
        treasure_edits=[c for c in changes if c["mode"]==treasure_unlocks.MODE]
        if treasure_edits:effects.extend(treasure_unlocks.apply(stage,original,treasure_edits,EditorError))
        bank_edits=[c for c in changes if c["mode"] in (bank_payees.PAYEE_MODE,bank_payees.FLAG_MODE,bank_payees.TOP_FUN_MODE)]
        if bank_edits:effects.extend(bank_payees.apply(stage,original,bank_edits,EditorError))
        livery_edits=[c for c in changes if c["mode"]==stunt_liveries.MODE]
        if livery_edits:effects.extend(stunt_liveries.apply(stage,original,livery_edits,EditorError))
        range_matches=[c for c in changes if c["mode"]=="range_milestone_match"]
        if range_matches:
            import race_results
            effects.extend(race_results.apply_range_matches(stage,original,range_matches,EditorError))
        built = stage.working_path.read_bytes()
        robbery_fields.verify_completion_sums(featurelib.Save(built),robbery_sums,EditorError)
        for key,signature in robbery_sums.items():
            effects.append(f"{robbery_fields.r.LINES[key][0].title()} · Aggregate {signature['aggregate']} → {sum(signature['members'])} · Category counters, location flags and percentage unchanged.")
        if animal_picks:
            memory = compendium._lists(featurelib.Save(built).text(compendium.SEC))[compendium.T_ANIMALS]
            selected = {int(ident, 16): flag for ident, flag in animal_picks.items()}
            if Counter((key, flag) for key, flag in memory if key in selected) != Counter(selected.items()):
                raise EditorError("bad_request", "Another edit changed a selected animal discovery. Apply these separately.")
        animal_stat_creation.verify_batch(stage._save, changes, EditorError)
        download = download_bytes(editor,built,verify)
        memberships = [c["path"].removeprefix(gym_fields.PREFIX) for c in changes if c.get("mode")=="gym_membership"]
        if memberships:
            old, _, original_issue = gym_fields.inspect_save(original)
            current, _, issue = gym_fields.inspect_save(download)
            if original_issue or issue or current != old.union(memberships):
                raise EditorError("not_editable","Memberships and purchase counter disagree. Nothing applied.")
            effects.append(f"Gym memberships · {len(old)} → {len(current)} of 8")
        if preset:
            effects.extend(preset_verify(original,built,changes))
            if animals:
                import checklist
                effects=[x for x in effects if not x.startswith("Game completion · ")]
                final=featurelib.Stats(featurelib.Save(built).text(featurelib.STATS))
                effects.append(f"Game completion · {start.value(*checklist.OVERALL):.2f}% → {final.value(*checklist.OVERALL):.2f}%")
            preserved = preset_preserved(original,download)
        # A verifier may realign the loose file, never rewrite its payload.
        if download.rstrip(b"\0") != built.rstrip(b"\0"):
            raise EditorError("protected","Export changed the reviewed save payload. Nothing applied.")
        if not preview and "previewSha256" in body and body["previewSha256"]!=digest(download):
            raise EditorError("stale_field","The edits differ from the reviewed download. Nothing applied. Preview the selection again.")
        if editor.working_path.read_bytes() != original:
            raise EditorError('stale_field')
        if preview:
            if any(c.get("mode") in ("trial_time", "trial_score") for c in changes):
                import race_results
                before_map = race_results.trial_map_records(featurelib.Save(original))
                after_map = race_results.trial_map_records(stage._save)
                for key, description in activities2.RACE_CHALLENGES:
                    qualifier = featurelib.h(key)
                    if qualifier in before_map and qualifier in after_map:
                        before, after = before_map[qualifier][2], after_map[qualifier][2]
                        if before != after:
                            score = qualifier in category_views.SCORE_TRIALS
                            label = category_views.activity_label(category_views.RACE_TRIALS,
                                                                  activities2._name(key), description)
                            unit = "points" if score else "ms"
                            effects.append(f"{label} · Map best {'score' if score else 'time'} · {before} → {after} {unit}")
            if not preset and all(c.get("mode") in ("range_medal","race_medal") for c in changes):
                if any(c.get("mode")=="range_medal" for c in changes):
                    effects.append("Range medals update linked medal counts. Completion credit, award history and finishes stay unchanged.")
                if any(c.get("mode")=="race_medal" for c in changes):
                    effects.append("Race medals leave the saved gold counter, completion credit and best results unchanged.")
            if any(c.get("mode")=="character" and any(
                    key.endswith(("/cardio","/focus","/muscle","/weight","/repair","/muscleSessions","/cardioSessions",
                                  "/musclePoints","/cardioPoints","/focusPoints"))
                    for key in (c["value"] if c.get("path")=="/character/batch" else [c["path"]]))
                    for c in changes):
                import character_fields
                effects.extend(character_fields.training_effects(original,built))
            if any(c.get("mode")=="character" and any(
                    key.endswith("/cash") or key.rsplit("/",1)[-1].startswith("moneyownednow")
                    or key in {"/character/shared/"+kind for kind in ("bank","bankStacks","savings","pending","stash")}
                    for key in (c["value"] if c.get("path")=="/character/batch" else [c["path"]]))
                    for c in changes):
                import character_fields as cf
                old_money,new_money=map(cf.money.scan,(original,built))
                for inv,who in enumerate(cf.PEOPLE):
                    if not any(i["kind"]=="cash" and i["inv"]==inv for i in old_money["items"]) and any(
                            i["kind"]=="cash" and i["inv"]==inv for i in new_money["items"]):
                        effects.append(f"{who.title()} · Adds one cash entry to the empty wallet.")
                    for kind,label in (("checking","Checking"),("combined","Combined cash"),
                                       ("savings","Savings"),("stash","Stash"),("cash","Pocket cash")):
                        old,new=(cf._account_mirror(info,kind,inv) for info in (old_money,new_money))
                        if len(old)==len(new)==1 and old!=new:
                            amounts=" → ".join("$"+format(n,",").replace(",",".") for n in (old[0],new[0]))
                            effects.append(f"{who.title()} · {label} counter · {amounts}")
                account_keys={key for c in changes if c.get("mode")=="character"
                              for key in (c["value"] if c.get("path")=="/character/batch" else [c["path"]])}
                for row in cf.account_rows(built):
                    if "/character/shared/"+row["accountKind"] not in account_keys and not (row["accountKind"]=="bank" and "/character/shared/bankStacks" in account_keys):
                        continue
                    warning=row["values"][0].get("accountWarning")
                    if warning and warning not in effects:
                        effects.append(warning)
                if "/character/shared/bankStacks" in account_keys:
                    old=next(x for x in old_money["items"] if x["kind"]=="bank")
                    new=next(x for x in new_money["items"] if x["kind"]=="bank")
                    effects.append(f"Checking stack rewrite · {old['stacks']} → {new['stacks']} additional stack rows · {old['extraRows']} overflow rows reviewed.")
                    if cf._account_mirror(old_money,"checking",old["inv"])==cf._account_mirror(new_money,"checking",new["inv"]):
                        effects.append("The saved checking counter is unchanged. Review it separately if the saved counter differs from the account balance.")
            import range_access
            warnings=range_access.conflicts(stage._save,changes)
            if warnings:
                effects.extend(["Review shooting results · no automatic unlocks or finishes", *warnings])
            next_range=[]
            if preset and "shootingranges" in medals:
                # Only report options actually available on the verified export.
                # Keep these separate from grants in the current transaction.
                for row in ammo_choices(featurelib.Save(download)):
                    if not row["reason"] and row["name"] not in choices:
                        next_range.append(dict(name=row["name"],kind="Cheat"))
                for row in range_awards.inspect(download)["rows"]:
                    if row["choice"] and row["choice"] not in choices:
                        next_range.append(dict(name=row["name"],kind="Experimental range award"))
            return dict(compare(editor,original,built),timeChanges=time_changes,effects=effects,rewardOffers=offers,
                        nextRangeOptions=next_range,
                        preserved=preserved if preset else None,
                        rangeWarnings=warnings,
                        download=dict(sha256=digest(download),size=len(download)),
                        rewardChoices=body.get("rewardChoices"),
                        rewards=[x["name"] for x in offers if x["action"] in ("Grant","Unlock")
                                 and body.get("rewardChoices",{}).get(x["mode"],x["action"]=="Grant")])
        if body.get('protectOutfits') and any(c['slots'] or c['current'] for c in outfit_changes(original,built)):
            raise EditorError('protected','Outfit protection blocked this batch. Review the preview first.')
        if built != original:
            review=dict(
                preset=selected if preset else [],
                rewards=[dict(name=o["name"],action=o["action"] if body["rewardChoices"][o["mode"]]
                              else ("Keep" if o["action"]=="Remove" else "Skip")) for o in offers],
                download=digest(download))
            if (not preset and not offers and len(changes)==1 and changes[0].get("mode")=="robbery"
                    and len(stage._history)==1 and stage._history[0].get("section")=="940e954d"
                    and stage._history[0].get("path")==changes[0]["path"]
                    and type(stage._history[0].get("from")) is int and type(stage._history[0].get("to")) is int):
                review["standaloneRobbery"]=True
            editor._commit(built, 'batch','/batch',' · '.join(dict.fromkeys(str(x['label']) for x in stage._history)),
                           revision,stage._history,review=review)
            if transfers:
                editor.card_world_transfer = None
    return {'applied':len(changes),'revision':digest(built)}


def inventory(data):
    invs = guns._inventories(featurelib.Save(data).text(guns.SEC))[1]
    result = []
    internal = {featurelib.h(s):s for s in itemnames.ITEM_NAMES}
    for who,n in guns.NTH.items():
        inv = invs[n]
        rows = guns._view(inv,who)['rows']
        names = {}
        for r in rows:
            key = r['item']
            name = ' · '.join(filter(None,gamenames.ITEMS.get(f'{key:08x}',[])))
            names[r['guid']] = name or internal.get(key,'Unknown item').replace('_',' ').title()
        for r in rows:
            values = inv[guns.LISTS[r['list']-1]]
            def column(field):
                v=values[field]
                return (v if isinstance(v,list) else v['$data'])[r['pos']]
            result.append(dict(owner=who,title=names[r['guid']],parent=names.get(r['parent_guid'],''),
                               quantity=column(guns.Q),flags=column(guns.F),guid=str(r['guid']),
                               container=str(r['parent_guid']),slot=f"{r['slot']:08x}",item=f"{r['item']:08x}"))
    return result


def award_differences(old_text, new_text):
    """Compare inventory award IDs and counts independently from weapon rows."""
    try:
        before, after = (guns._inventories(text)[1] for text in (old_text, new_text))
        rows = []
        for _, name, index in guns.CHARACTERS:
            left, right = (guns._award_ids(inv[index], missing_ok=True) for inv in (before, after))
            if left is None or right is None:
                rows.append(dict(name=name, state="unavailable"))
                continue
            a, b = [Counter(zip(*pair, strict=True)) for pair in (left, right)]
            rows.append(dict(name=name, state="unchanged" if a == b else "changed"))
        return rows
    except (featurelib.FeatureError, KeyError, TypeError, IndexError, ValueError):
        return None


def compare(editor, before, after):
    def sections(data):
        save = featurelib.Save(data)
        indexed = {f'{e[0]:08x}':text for e,text in zip(save.ents,save.secs)}
        if len(indexed) != len(save.ents) or len(indexed) != len(save.secs):
            raise EditorError("bad_request", "Cannot compare saves with duplicate or missing section IDs.")
        return indexed
    a,b = sections(before),sections(after)
    changes=[]
    missing=object()
    def label(k):
        return savekeys.KEY_NAMES.get(int(k[3:],16),k) if re.fullmatch(r'\$0x[\da-fA-F]{8}',k) else k
    def compact(x):
        if x is missing: return '—'
        if isinstance(x,(dict,list)): return f'{len(x)} entries'
        return str(x)[:180]
    for key in sorted(a.keys()|b.keys()):
        if a.get(key)==b.get(key): continue
        rows=[]
        count=0
        def walk(x,y,path):
            nonlocal count
            if type(x)==type(y) and x==y: return
            if isinstance(x,dict) and isinstance(y,dict):
                for k in sorted(x.keys()|y.keys()): walk(x.get(k,missing),y.get(k,missing),path+[label(k)])
                return
            if isinstance(x,list) and isinstance(y,list):
                for i in range(max(len(x),len(y))):
                    walk(x[i] if i<len(x) else missing,y[i] if i<len(y) else missing,path+[str(i)])
                return
            count+=1
            if len(rows)<400:
                flip = hex(x^y) if type(x)==type(y)==int and min(x,y)>=0 else ''
                rows.append(dict(path=' / '.join(path),before=compact(x),after=compact(y),xor=flip))
        walk(json.loads(a.get(key,b'null')),json.loads(b.get(key,b'null')),[])
        changes.append(dict(section=editor.section_names.get(key,key),hash=key,count=count,rows=rows))
    items=[]
    capacity=None
    if a.get('d3f59a5e')!=b.get('d3f59a5e'):
        import inventory_capacity
        capacity=inventory_capacity.compare(before,after)
        def index(data):
            rows=inventory(data)
            result={(r['owner'],r['guid']):r for r in rows}
            if len(result)!=len(rows): raise ValueError('Repeated inventory identifier')
            return result
        try:
            old,new=index(before),index(after)
            for k in sorted(old.keys()|new.keys()):
                if old.get(k)!=new.get(k):
                    items.append(dict(owner=k[0],title=(new.get(k) or old[k])['title'],
                                      change='Added' if k not in old else 'Removed' if k not in new else 'Modified',
                                      before=old.get(k),after=new.get(k)))
        except (featurelib.FeatureError,KeyError,ValueError,IndexError):
            items=None
    try:
        outfits=outfit_changes(before,after)
    except (ValueError,TypeError,KeyError,IndexError,featurelib.FeatureError):
        outfits=None
    awards = award_differences(a.get("d3f59a5e"), b.get("d3f59a5e")) if a.get("d3f59a5e") != b.get("d3f59a5e") else []
    return dict(before=digest(before),after=digest(after),outfits=outfits,sections=len(a.keys()|b.keys()),changes=changes,items=items,awards=awards,**({"inventoryCapacity":capacity} if capacity is not None else {}))


def fields(e,area,tab=''):
    domain=next(d for d in e.domains() if d['id']==area)
    section=next((t['section'] for t in domain.get('subnav',[]) if t['id']==tab),domain['sections'][0])
    return e.fields(section,limit=500,domain=area,subnav=tab)


def health_race_rewards(e, page=None):
    """Offer one existing unlock only when all 13 known result rows were read."""
    page=fields(e,"activities","racing-challenges") if page is None else page
    rows=page["fields"]
    if len(rows)!=13:
        return {}
    counts=category_views.race_medal_counts(rows)
    rewards={}
    for mode,(key,section,name,group,needed,_) in progress_fields.RACE_REWARDS.items():
        if (counts.get(mode)==needed and progress_fields.reward_state(e._save,mode)==13
                and sum(entry[0]==int(section,16) for entry in e._save.ents)==1):
            rewards[mode]=dict(section=section,path=f"/{mode}/{key:08x}",mode=mode,label=name,
                               value=progress_fields.REWARD_TARGET[mode],expected=13,group=group,gold=needed)
    return rewards


def health_challenge_rewards(data):
    """Offer a review only when saved challenge records meet a known locked reward."""
    try:
        milestones = challenge_rewards.milestones(data)
    except (featurelib.FeatureError, featurelib.money.SaveError, ValueError, TypeError, KeyError, IndexError):
        return []
    return [
        dict(title=entry["name"],
             detail=f"{entry['count']} completed · Requires {entry['limit']} · Menu flag locked · "
                    f"Tracker {'complete' if entry['trackerDone'] else 'incomplete'}",
             area="challenges", tab="combat" if entry["group"] == "overall" else entry["group"],
             status="check", reviewLabel="Review challenge reward", challengeReward=entry["name"])
        for entry in milestones if (entry["count"] >= entry["limit"] and entry["state"] == 0
                                     and entry["unlocked"] is False and type(entry["trackerDone"]) is bool)
    ]


def health_ranges(save, data):
    findings = []
    if sum(entry[0] == featurelib.STATS for entry in save.ents) == 1:
        try:
            stats = featurelib.Stats(save.text(featurelib.STATS))
            duplicates = category_views.duplicate_stat_keys(stats)
            for venue, course, tier in activities2._courses():
                if not range_access.unique(stats, duplicates, "highestmedal", tier, course, "u8"):
                    continue
                medal = stats.value("highestmedal", tier, course)
                if type(medal) is not int or medal not in (2, 3, 4):
                    continue
                access = range_access.classify(stats, venue, course, tier, duplicates)
                if access == "played":
                    continue
                label = activities2.RANGE_LABELS[course[len(venue):-len("range")]]
                detail = {"locked":"Saved medal · Difficulty locked", "unplayed":"Saved medal · No saved finishes",
                          "unknown":"Saved medal · Access or finishes unavailable"}[access]
                findings.append(dict(title=f"{venue.title()} · {label} · {tier.title()}", detail=detail,
                                     area="activities", tab="shooting-ranges", query=label,
                                     status="info" if access == "unknown" else "check",
                                     reviewLabel="Review range access"))
        except (featurelib.FeatureError, featurelib.money.SaveError, ValueError, TypeError, KeyError, IndexError):
            pass
    try:
        report = range_awards.inspect(data)
    except (featurelib.FeatureError, featurelib.money.SaveError, ValueError, TypeError, KeyError, IndexError):
        return findings
    recipient = report.get("character")
    for award in report["rows"]:
        recorded = award.get("recordedFor")
        unlocked = award.get("granted")
        if (type(unlocked) is not bool or not isinstance(recorded, list)
                or any(who not in ("lucia", "jason") for who in recorded) or unlocked != bool(recorded)):
            continue
        if recipient in ("lucia", "jason") and award.get("choice") and unlocked is False:
            findings.append(dict(title=award["name"], detail=f"42 golds verified · No award entry · Recipient {recipient.title()}",
                                 area="activities", tab="shooting-ranges", status="check",
                                 rangeChoice=dict(choice=award["choice"], name=award["name"],
                                                  character=recipient, revision=digest(data))))
        elif unlocked is True and award["missing"] == 0 and award["enabled"] < award["total"]:
            findings.append(dict(title=award["name"], detail=f"Award recorded · {award['enabled']} of {award['total']} linked flags enabled",
                                 area="stats", tab="completion", status="check",
                                 reviewLabel="Review range award history"))
    return findings


def health_card_pickups(cards):
    missing = {False: [], True: []}
    unknown = {False: 0, True: 0}
    for card in cards:
        roles = {value["role"]: value["value"] for value in card["values"] if "role" in value}
        if roles.get("found") is not True and roles.get("sold") is not True:
            continue
        method = card.get("countPickup")
        if type(method) is not bool:
            continue
        recorded = card.get("pickupRecorded")
        if recorded is False:
            missing[method].append(dict(label=card["label"], progress="Sold" if roles.get("sold") is True
                                        else "Found" if roles.get("sold") is False else "Found · Sale unknown"))
        elif recorded is not True:
            unknown[method] += 1
    findings = []
    for method, label in ((False, "World pickups"), (True, "Pickup counts")):
        if not cards:
            break
        rows = missing[method]
        sold = sum(entry["progress"] == "Sold" for entry in rows)
        detail = f"{len(rows)} missing ({len(rows)-sold} found · {sold} sold) · {unknown[method]} unavailable"
        findings.append(dict(title="Cards · "+label, detail=detail,
                             area="collections", tab="collectible-cards", status="check" if rows else "info",
                             reviewLabel="Review card pickups", pickupReview=rows))
    return findings


def health(e):
    data=e.working_path.read_bytes()
    checks=[]
    def add(title,detail,where,status='info',tab=''):
        checks.append(dict(title=title,detail=detail,area=where,status=status,tab=tab))
    for c in invrepair.read(data)['characters']:
        add(c['name']+' · Inventory links',', '.join(f"{k.replace('_',' ')} × {v}" for k,v in c['problems'].items()) or
            ('No structural problems detected' if c['state']=='ok' else 'Unsupported inventory layout'),
            'wardrobe','ok' if c['state']=='ok' else 'check',c['key'])
        if c['state']=='repairable':
            checks[-1].update(repair=c['key'],preview=c['changes'])
    variants=variant_fields.fields(data)
    for who in ('lucia','jason'):
        v=[variant_fields.ownership(variants.get(f"/variant_owner/{who}/{key:08x}")) for key in variant_fields.CATALOG]
        issues=v.count(None)
        add(who.title()+' · Variants',f"{v.count(True)} / {len(v)} owned · {v.count(False)} not owned · {issues} unknown",
            'weapons','check' if issues else 'info','variants')
    for c in ammo.read(data)['characters']:
        ordinary=[x['label'] for x in c.get('missing',[]) if not x['special'] and not x['nonLethal']]
        add(c['name']+' · Ammunition','Absent ordinary types: '+', '.join(ordinary) if ordinary else
            c.get('problem') or 'No ordinary types missing','weapons','info','guns')
    races=fields(e,'activities','racing-challenges')
    rewards=health_race_rewards(e,races)
    for r in races['menu']:
        medals,status=[v['value'] for v in r['values'][:2]]
        add(r['label'],medals+' gold · '+status,'activities',
            'ok' if status=='Unlocked' else 'check' if status=='Unverified' or medals=='Unknown' or
            ' / ' in medals and len(set(medals.split(' / ')))==1 else 'info','racing-challenges')
        control=next((v for v in r["values"] if v.get("mode") in rewards),None)
        if control:
            checks[-1]["rewardFix"]=rewards[control["mode"]]
    checks.extend(health_ranges(e._save, data))
    checks.extend(health_challenge_rewards(data))
    garage=fields(e,'garage')['fields'][0]
    issues=[dict(label=x.get("variant") or x["name"],plate=x.get("plate"),guid=x["guid"])
            for x in garage["cars"] if not x["linked"]]
    add('Garage registration',f"{len(garage['cars'])} vehicles · "+(f'{len(issues)} unlinked' if issues else 'All records linked'),
        'garage','check' if issues else 'ok')
    if issues:
        checks[-1]["unlinkedVehicles"]=issues
    cards=[c for r in fields(e,'collections','collectible-cards')['fields'] for c in r['detailRows']]
    for role in ('found','sold'):
        values=[next((v["value"] for v in c["values"] if v.get("role")==role),None) for c in cards]
        n=sum(v is True for v in values)
        unknown=sum(type(v) is not bool for v in values)
        summary=(f'{n} / {len(cards)}' if cards else 'Records unavailable')+(f' · {unknown} unknown' if unknown else '')
        add('Cards · '+role,summary+(' · Sold cards can be absent at home' if role=='sold' else ''),
            'collections','info','collectible-cards')
    checks.extend(health_card_pickups(cards))
    return checks


def normalized(s):
    return re.sub(r'[^a-z0-9]','',s.lower())


TEAMS={'Flamingos':'vice-city-flamingos','Manatees':'vice-city-manatees','Narcos':'vice-city-narcos',
       'Club Futbol':'vice-city-club-de-futbol','Swingers':'liberty-city-swingers','Wrath':'liberty-city-wrath',
       'Penetrators':'liberty-city-penetrators','Corkers':'los-santos-corkers','Pounders':'los-santos-pounders',
       'Panic':'los-santos-panic','BY Wrestling':'backyard-wrestling','Hooker':'americas-next-top-hooker',
       'Delights':'delights','JOH':'jack-of-hearts','N1N':'nine1nine','Ratface':'legends-of-ratface',
       'Am Hero':'right-wing','Eduni':'ed-comics'}
# Measured variants establish these aliases. The listed pins have only been reported.
CARD_REPORTED_ALIASES={
    '137b77d0':('collectible-card-082','Amie (Pink)'),
    '6f1cd701':('collectible-card-052','Amie (Purple)'),
    '1f9efe8f':('card-right-wing-002','Immigrintasma (Red)'),
    '841cceb8':('card-vice-city-manatees-016','Junior Taufua (Silver)'),
    '85ea4553':('card-vice-city-manatees-018','Junior Taufua (Pink)'),
    'aaf44d24':('card-legends-of-ratface-001','Captain Krueks (Maroon)'),
    'd477ad69':('card-vice-city-manatees-019','Maleek Rivers (Gold)'),
    'cd135d16':('card-right-wing-005','Red White & Boom (White)'),
    'eabd9406':('card-right-wing-016','Burning Desire (Red)'),
}
TRIALS=dict(zip(('Ambrosia Raceway','Hamlet BMX','Boone Speedway','Gellhorn Raceway','Gellhorn drag strip',
                 'Mount Kalaga downhill','Mud Club air time','Mud Club drag strip','Mud Club hill climb',
                 'Mud Club dirt track','Mud Club oval','Mud Club swamp run','Waning Sands motocross'),
                ('Ambrosia Raceway - Raceway Trial','Hamlet - BMX Stunt Run','Boone Speedway - Speedway Trial',
                 'Gellhorn Raceway - Raceway Trial','Gellhorn Raceway - Dragway Trial','Mount Kalaga - Cycling Trial',
                 'Thrillbilly Mud Club - Air Time Stunt Run','Thrillbilly Mud Club - Drag Trial',
                 'Thrillbilly Mud Club - Hill Climb Trial','Thrillbilly Mud Club - Dirt Track Trial',
                 'Thrillbilly Mud Club - Oval Trial','Thrillbilly Mud Club - Swamp Run Trial','Waning Sands - Motocross Stunt Run')))


def _card_site_observations(group, evidence, pins):
    """Verified pickup observations keyed by pin, with one count per independent ID."""
    evidence=evidence if isinstance(evidence,dict) else {}
    observations=evidence.get('observations')
    legacy=evidence.get('pin')
    legacy_valid=isinstance(legacy,str) and valid_atlas_pin(evidence) and len(pins.get((group,legacy),()))==1
    references={legacy} if isinstance(legacy,str) else set()
    explicit=set()
    identities=defaultdict(set)
    if isinstance(observations,list):
        for sample in observations:
            if not isinstance(sample,dict) or not isinstance(sample.get('pin'),str):
                continue
            pin=sample['pin']
            references.add(pin)
            explicit.add(pin)
            provenance=sample.get('observationId')
            reported=pins.get((group,pin),())
            if not (isinstance(provenance,str) and provenance.strip() and valid_atlas_pin(sample)
                    and len(reported)==1):
                continue
            same_legacy=legacy_valid and pin==legacy and (sample['x'],sample['y'])==(evidence['x'],evidence['y'])
            if same_legacy or math.hypot(sample['x']-reported[0]['x'],sample['y']-reported[0]['y'])<=15:
                identities[provenance.strip()].add((pin,sample['x'],sample['y']))
    grouped=defaultdict(list)
    for matches in identities.values():
        if len({match[0] for match in matches})==1:
            pin,x,y=min(matches)
            grouped[pin].append((x,y))
    measured={}
    for pin, points in grouped.items():
        x,y=(evidence['x'],evidence['y']) if pin==legacy and legacy_valid else min(points)
        measured[pin]=dict(x=x,y=y,observations=len(points))
    if legacy_valid and legacy not in explicit:
        measured[legacy]=dict(x=evidence['x'],y=evidence['y'],observations=1)
    return measured,references,legacy


def _card_atlas_sites(card, group, evidence, names, pins, props):
    key=card['cardKey']
    measured,references,legacy=_card_site_observations(group,evidence,pins)
    candidates=[p for pin in references for p in pins.get((group,pin),())]
    candidates.extend(names[group,normalized(card['label'])])
    if key in CARD_REPORTED_ALIASES:
        pin, alias=CARD_REPORTED_ALIASES[key]
        candidates.extend(p for p in names[group,normalized(alias)] if p['key']==pin)

    def observed_prop(pin):
        # A nearby prop helps order leads. It does not confirm the item or pickup.
        return any((not linked or linked==key) and math.hypot(pin['x']-x,pin['y']-y)<=15
                   for linked,x,y in props.get(pin['label'],()))

    def priority(pin):
        ident=pin['key']
        return (ident not in measured, ident!=legacy, -measured.get(ident,{}).get('observations',0),
                not observed_prop(pin),ident,pin['x'],pin['y'])

    ranked=sorted(candidates,key=priority)
    locations={}
    for pin in ranked:
        locations.setdefault((pin['x'],pin['y']),pin)
    sites=list(locations.values())
    uncertain=len(sites)>1 and not measured and sum(observed_prop(p) for p in sites)!=1
    return sites,measured,references,legacy,uncertain


def atlas(e):
    source=[p for p in json.loads((DEMO_ROOT/'static/atlas/pins.json').read_text('utf8')) if valid_atlas_pin(p)]
    out=[]
    lookup=defaultdict(list)
    pins_by_id=defaultdict(list)
    for p in source:
        pins_by_id[p['group'],p['key']].append(p)
        name=re.split(r'\s+[\u00b7–—-]\s+',p['label'])[0] if p['group'].startswith('card-') else p['label']
        if p['group'].startswith('card-'):
            name=name.removesuffix(' (Standard)')
            name=re.sub(r'\((Light|Dusty|Deep|Navy|Bright) (Red|Pink|Blue|Orange)\)$',r'(\2)',name)
        if p['group']=='gang-operation':
            name=name.split(': ')[-1].split(' (')[0]
            name={'Nova Auto Junkyard':'M7 Compound','M7 Weed Grow':'Weed Grow'}.get(name,name)
        if p['group']=='garage':
            name={'7th Avenue Garage':'7th Ave Garage'}.get(name,name.split(" (Vanessa")[0])
        lookup[p['group'],normalized(name)].append(p)
    def push(p,category,label,done,detail,area,tab='',query='',choice='',photo=None):
        out.append(dict(x=p['x'],y=p['y'],id=p['key'],group=category,label=label,done=done,detail=detail,
                        area=area,tab=tab,query=query,choice=choice,photo=p.get('photo') or photo))
    def match(group,name,*args):
        found=lookup[group,normalized(name)]
        if len(found)==1: push(found[0],*args)
    stunts={r['atlasId']:r for r in e._stunt_fields('0635cbd9')}
    scans={f'{k:08x}':r for k,r in zip(scan_records.KEYS,scan_records.rows(e._save))}
    for p in source:
        key=p['key']
        if key in stunts:
            r=stunts[key]
            if not r["mappedStunt"] or p["group"]!=r["activity"]:
                continue
            v={x['label']:x['value'] for x in r['values'] if x}
            base=p['group']=='base'
            done=v.get('Par time beaten' if base else 'Jumped with challenge')
            detail=' · '.join(k for k in ('Discovered','Jumped','Landed') if v.get(k))
            if base:
                detail+=f" · Par {v.get('Pin par time','?')}s"
                best=v.get('Best time')
                detail+=f" · Best {best}s" if best else " · No best time"
            else: detail+=' · '+e.stunt_names[int(key,16)].get('challenge','')
            push(p,'BASE jumps' if base else 'Stunt jumps',r['label'],done,detail.strip(' ·'),'activities','stunts',r['label'],p['group'])
            out[-1].update(finished=v.get('Landed' if base else 'Jumped'),discovered=v.get('Discovered'))
        elif key in scans:
            r=scans[key]
            value=r['values'][0]['value'] if r['values'] else None
            tab='waink-locations'
            push(p,p['group'],r['label'],bool(value) if value is not None else None,value or 'Scan record','collections',tab,r['label'])
    # Generated from confirmed collectible and inventory pairs by check_card_locations.py.
    path=DEMO_ROOT/'static/atlas/card-pickups.json'
    pickup_pins=json.loads(path.read_text('utf8')) if path.is_file() else {}
    from card_world import catalog as world_cards
    props=defaultdict(list)
    try:
        for _,linked,label,x,y,_ in world_cards().values():
            if all(type(axis) in (int,float) and math.isfinite(axis) for axis in (x,y)):
                props[label].append((linked,x,y))
    except (OSError,ValueError,TypeError):
        props.clear()
    cards=[]
    claims=defaultdict(set)
    measured_claims=defaultdict(set)
    for row in fields(e,'collections','collectible-cards')['fields']:
        for c in row['detailRows']:
            group='card-'+TEAMS.get(row['label'],'')
            special=pickup_pins.get(c["cardKey"])
            candidates,measured,references,legacy,uncertain=_card_atlas_sites(c,group,special,lookup,pins_by_id,props)
            if candidates:
                cards.append((c,row['label'],group,candidates,measured,references,legacy,uncertain))
                for pin in candidates:
                    claims[pin['key']].add(c["cardKey"])
                    if pin['key'] in measured:
                        measured_claims[pin['key']].add(c["cardKey"])
    for c,team,group,candidates,measured,references,legacy,uncertain in cards:
        flags={v.get('role'):v['value'] for v in c['values']}
        sites=[]
        for index,pin in enumerate(candidates,1):
            ident=pin['key']
            observation=measured.get(ident) if len(measured_claims[ident])==1 else None
            count=observation["observations"] if observation else 0
            conflict=len(claims[ident])>1 or len(pins_by_id[group,ident])>1
            unresolved=not observation and (conflict or ident in references)
            point=observation or pin
            site=dict(id=f"card-site-{c['cardKey']}-{index}" if conflict and not observation else ident,
                      x=point['x'],y=point['y'],photo=pin.get('photo') or None,pickupVerified=bool(observation),
                      directions=pin.get("directions",""), observations=count,
                      confidence="high" if count>=2 else "medium" if count else "unknown" if unresolved else "low",
                      worldRecord=c.get("worldRecord") if observation and ident==legacy else None)
            sites.append(site)
        found,sold=flags.get('found'),flags.get('sold')
        if type(found) is not bool or type(sold) is not bool or (sold and not found):
            found=sold=None
        push(candidates[0],'Cards',c['label'],found,team+(' · Sold' if sold else ''),
             'collections','collectible-cards',c['label'])
        out[-1].update(**sites[0],team=team,cardKey=c["cardKey"],sold=sold,
                       identityUnresolved=any(site["confidence"]=="unknown" for site in sites))
        if len(sites)>1:
            out[-1].update(sites=sites,provisionalSites=any(site["confidence"]=="low" for site in sites))
            if uncertain:
                out[-1]['siteUncertain']=True
    for t in next(d for d in e.domains() if d['id']=='gangs')['subnav']:
        page = fields(e,'gangs',t['id'])
        bonus = (page.get('menu') or [{}])[0].get('bonus')
        for row in [*page['fields'], bonus]:
            if row and 'master' in row:
                match('gang-operation',row['label'],'Hideouts',row['label'],row['master']['value'],row['description'],
                      'gangs',t['id'],row['label'],'',row.get('photo'))
    for r in fields(e,'activities','racing-challenges')['fields']:
        medal=r['values'][0]['value']
        match('race-challenge',TRIALS.get(r['label'],''),'Race challenges',r['label'],
              medal=='gold' if medal in ("none","passed","bronze","silver","gold") else None,
              'Medal · '+str(medal),'activities','racing-challenges',r['label'],'',r.get('photo'))
    for r in fields(e,'garage')['fields'][0]['locations']:
        if not r.get('reference'):
            match('garage',r['label'],'Garages',r['label'],r['owned'],f"{len(r['spaces'])} spaces",'garage','',r['label'])
    counts=Counter(p['id'] for p in out)
    return [p for p in out if counts[p['id']]==1]



def backups(root):
    for p in sorted(root.glob('????-??-??/*/*'), reverse=True):
        if not re.fullmatch(r'SARC\d{4}|original\.sarc', p.name) or root.resolve() not in p.resolve().parents:
            continue
        yield p


def backup_file(root, ident):
    for p in backups(root):
        if p.relative_to(root).as_posix()==ident:
            return p
    raise EditorError('bad_request','Backup unavailable.')


def upload(body):
    import base64
    return base64.b64decode(body['data'],validate=True)


def inspect(body):
    data=upload(body)
    if data.startswith(b'ASAV'):
        info=xboxsave.detect(data)
        return {k:info.get(k) for k in ('platform','slot','title','time','percent','encrypted','checksumOk','story','size')}
    if not data.startswith(b'JSAV'):
        raise EditorError('bad_request','Select a standalone JSAV or ASAV file.')
    save=featurelib.Save(data)
    return dict(platform='JSAV',size=len(data),sections=len(save.secs),fingerprint=digest(data)[:12])


def baseline(e,body,root):
    if 'data' in body:
        data=upload(body)
    elif 'id' in body:
        data=backup_file(root,body['id']).read_bytes()
    else:
        data=e.original_path.read_bytes()
    if not data.startswith(b'JSAV'):
        raise EditorError('bad_request','Compare requires a decrypted JSAV.')
    return data


def search_index(e,only=None):
    results=[]
    for d in e.domains():
        if d.get('nav') is False or (only and d['id']!=only): continue
        area=d['id']
        for t in d.get('subnav') or [{}]:
            tab=t.get('id','')
            heading=d['title']+(' / '+t['title'] if t else '')
            def entry(name,query='',choice='',description='',**target):
                detail = heading + (" · " + description if description else "")
                results.append(dict(label=name,area=area,tab=tab,detail=detail,query=query,choice=choice,**target))
            entry(heading)
            if area in ('wardrobe','character'): continue
            try:
                payload=fields(e,area,tab)
            except (ValueError,KeyError,IndexError,EditorError,featurelib.FeatureError):
                continue
            for row in payload['fields']:
                if area=='garage':
                    places = {space["id"]: place["label"] for place in row["locations"] for space in place["spaces"]}
                    for car in row['cars']:
                        label = car.get("variant") or car["name"]
                        plate = car.get("plate")
                        place = places.get(car.get("spot"), str(car["where"]).replace("_", " ").capitalize())
                        entry(" · ".join(filter(None, (label, plate))),description=place,garageGuid=car["guid"],
                              aliases=" ".join(filter(None,(car["name"],car.get("owner"),plate))))
                    continue
                for c in row.get('detailRows',[]): entry(c['label']+' · '+row['label'],c['label'])
                if row.get('label'):
                    choice=row.get('activity','') if tab=='stunts' else ''
                    if tab in ('cars','service','guns','variants','shooting-ranges'):
                        desc=normalized(row.get('description',''))
                        choice=next((x['id'] for x in t.get('children',[]) if normalized(x['title'])==desc),'')
                    route = {"sports":"sport", "money-history":"moneyGroup", "travel":"travelGroup",
                             "combat":"combatGroup"}.get(tab)
                    group = row.get("editGroup")
                    target = {route:group} if route and group else {}
                    entry(row['label'],row['label'],choice,row.get("description") or "",
                          aliases=" ".join(str(value) for value in (row.get("valueLabel"),row.get("effect")) if value),**target)
    return results


def read(e,action,root):
    if action=='times':
        import time_records
        return list(time_records.rows(e))
    if action=='backups':
        return [dict(id=p.relative_to(root).as_posix(),size=p.stat().st_size,
                     label=p.parent.parent.name+'  '+p.parent.name[:8].replace('-',':')+'  ·  '+p.name)
                for p in backups(root)]
    if action=='history':
        return e._history
    def stock():
        data=e.working_path.read_bytes()
        rows=inventory(data)
        for car in fields(e,'garage')['fields'][0]['cars']:
            for thing in car.get('cargo',[]):
                rows.append(dict(owner='trunks',title=str(thing),parent=car['name'],quantity='',item=''))
        return rows
    actions={'preset':lambda:preset_plan(e,e.working_path.read_bytes())[0],'atlas':lambda:atlas(e),'health':lambda:health(e),'inventory':stock,'search':lambda:search_index(e)}
    if action=="range-history":
        raw=e.working_path.read_bytes()
        actions[action]=lambda:dict(revision=digest(raw),rangeAwards=range_awards.inspect(raw))
    if action.startswith('search-'):
        actions[action]=lambda:search_index(e,action[7:])
    if action=='world':
        import time_records
        import ambient_interactions
        import tutorial_prompts
        import saved_media
        raw=e.working_path.read_bytes()
        actions[action]=lambda:dict(world=world.read(raw),fog=fog.read(raw),clockReport=time_records.clock_report(raw),
                                    regionVisits=region_visits.fields(featurelib.Save(raw),e._stat_value_path),
                                    ambientInteractions=ambient_interactions.snapshot(featurelib.Save(raw)),
                                    tutorialPrompts=tutorial_prompts.snapshot(featurelib.Save(raw)),
                                    savedMedia=saved_media.snapshot(featurelib.Save(raw)))
    if action not in actions:
        raise EditorError('bad_request')
    revision=digest(e.working_path.read_bytes())
    if getattr(e,'_studio_revision',None)!=revision:
        e._studio_revision=revision
        e._studio_cache={}
    if action not in e._studio_cache:
        e._studio_cache[action]=actions[action]()
    return e._studio_cache[action]

