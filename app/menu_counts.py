"""Progress menu units. Never use a catalog size as a saved completion value."""
from collections import defaultdict

import activities2
import category_views as cv
import collectibles2
import challenges
import featurelib
import hoops
import gangs
import robbery_fields
import range_access
import range_counters
import savedit


def medal_totals(save,tab):
    """Whole activity, independent of the visible venue and search results."""
    stats=featurelib.Stats(save.text(featurelib.STATS))
    repeated=cv.duplicate_stat_keys(stats)
    races=tab=="racing-challenges"
    key="racechallenges" if races else "shootingranges"
    _,_,counter,qualifier,_,_=activities2.LINE[key]
    keys=([(q,activities2.ST) for q,_ in activities2.RACE_CHALLENGES] if races
          else [(tier,course) for _,course,tier in activities2._courses()])
    medals=[stats.value("highestmedal",q,r) for q,r in keys
            if range_access.unique(stats,repeated,"highestmedal",q,r,"u8")]
    known=[m for m in medals if type(m) is int and m in range(5)]
    saved=(stats.value(*counter) if range_access.unique(stats,repeated,*counter,
           "int32" if races else "u32") else None)
    progress=(activities2.TP,qualifier,activities2.ST)
    credit=stats.value(*progress) if range_access.unique(stats,repeated,*progress,"float") else None
    result=dict(total=len(keys),gold=known.count(activities2.GOLD),unknown=len(keys)-len(known),
                counter=saved,credit=credit)
    if not races:
        result["ammo"]=range_cheats(save,known)
    return result


def range_cheats(save,known):
    """Report cumulative best medals, individual tracker and menu flag separately."""
    try:
        if sum(e[0]==challenges.SEC for e in save.ents)!=1:
            return []
        trackers=challenges._cheat_records(save.text(challenges.SEC))
        states,_=challenges._unlock_lists(save)
    except featurelib.FeatureError:
        return []
    rows=[]
    for tier,name,key,tracker in (
        (2,"Max Ammo",0x9dee5781,0x69ea7515),
        (3,"Infinite Ammo",0x3adb11e6,0xab40ebc9),
        (4,"No Reload",0x813bb5b8,0x45114a22)):
        entry=challenges.BY_UNLOCK.get(key)
        if not entry or entry[:3]!=(name,key,tracker) or tracker not in trackers:
            continue
        flag=states[key][2]
        row=dict(name=name,medal=activities2.MEDALS[tier].title(),count=sum(m>=tier for m in known),
                 complete=trackers[tracker]["done"])
        if flag in (0,2):
            row["control"]=cv.pf.toggle("Unlocked","cheat",{"id":f"{key:08x}"},flag==2)
        rows.append(row)
    return rows


TOTALS = {"vehicles": 558, "weapons": 196, "animals": 255, "equipment": 12,
          "contacts": 10, "gangs": 9, "robberies": 11, "challenges": 80, "cheats": 61}
PAGES = {
    "gangs": gangs.TOTALS,
    "vehicles": {"cars": 157, "bikes": 29, "watercraft": 28, "aircraft": 16, "service": 47, "standouts": 281},
    "weapons": {"guns": 53, "melee": 9, "explosives": 4, "variants": 130},
    "collections": {"collectible-cards": 18, "waink-locations": 5, "ahol-street-art": 112,
                    "1010-murals": 5, "exploration": 12, "kenton-treasures": 8, "messages-in-bottles": 6},
    "activities": {"sports": 9, "racing": 6, "racing-challenges": 13, "shooting-ranges": 14,
                   "games": 4, "stunts": 4, "top-fun-drones": 14},
    "cheats": {"player": 10, "combat": 11, "spawn-vehicle": 21, "environment": 3, "screen-filter": 16},
}


STUNTS = {
    "jumps": ("Stunt Jumps", "Jumped"),
    "bridges": ("Under the Bridge", "Flight completed"),
    "knife": ("Knife Flights", "Flight completed"),
    "base": ("BASE Jumps", "Landed"),
}


STUNT_KEYS = {"jumps":"stuntjumps", "base":"basejumps", "bridges":"underthebridge", "knife":"knifeflights"}
STUNT_COUNTY_NAMES = {
    "vicedale": "Vice-Dale County", "mariana": "Mariana County", "leonard": "Leonard County",
    "lummox": "Lummox County", "kelly": "Kelly County",
}
STUNT_ALL = (
    ("Discovered", "numfound", "int32"),
    ("Unique completions", "uniquestuntscompleted", "int16"),
    ("Total runs", "stuntscompleted", "u32"),
    ("Attempts", "stuntsattempted", "u32"),
    ("Failures", "stuntsfailed", "u32"),
    ("Par times completed", "partimescompleted", "u32"),
)


def stunt_summary(choice, rows):
    fields = [("Discovered", "Discovered"), ("Completed", STUNTS[choice][1])]
    if choice == "jumps":
        fields.append(("Challenges completed", "Jumped with challenge"))
    if choice == "base":
        fields.append(("Par time beaten", "Par time beaten"))
    labels = []
    for label,flag in fields:
        saved = [value(r,flag) for r in rows]
        unknown = sum(type(v) is not bool for v in saved)
        labels.append(f"{label} {sum(v is True for v in saved)}/{len(rows)}"
                      + (f" ({unknown} unknown)" if unknown else ""))
    return " · ".join(labels)


def stunt_totals(editor, choice, rows):
    """Compare all records in this category before applying search or pagination."""
    qualifier = STUNT_KEYS[choice]
    fields = cv.StatFields(editor)
    stats = fields.stats
    unique = sum(entry[0] == featurelib.STATS for entry in editor._save.ents) == 1
    duplicates = cv.duplicate_stat_keys(stats) if unique else set()
    result = []

    def counter(label, base, q, storage):
        if not unique or not range_access.unique(stats, duplicates, base, q, featurelib.STORY, storage):
            return None
        saved = stats.value(base, q)
        if type(saved) is not int or not 0 <= saved <= savedit.TYPE_RANGE[storage][1]:
            return None
        return dict(fields.get(label + " counter", base, q), gameType=storage)

    for label, key, storage, source in (
        ("Discovered", "numfound", "int32", "Discovered"),
        ("Completed", "uniquestuntscompleted", "int16", STUNTS[choice][1]),
        ("Total runs", "stuntscompleted", "u32", "Times completed"),
    ):
        data = [value(r, source) for r in rows]
        actual = None
        if unique and data and all(type(v) is (int if key == "stuntscompleted" else bool) for v in data):
            actual = str(sum(data))
        result.append(dict(label=label, actual=actual, counter=counter(label, key, qualifier, storage)))
    for label, key in (("Attempts", "stuntsattempted"), ("Failures", "stuntsfailed")):
        field = counter(label, key, qualifier, "u32")
        if field is not None:
            field.update(raceUnsigned=True)
            result.append(dict(label=label, actual=None, historyOnly=True, counter=field))

    if not unique:
        return result

    def history(label, base, q, storage, scope, actual=None, **details):
        field = counter(label, base, q, storage)
        if field is None:
            return
        group = STUNTS[choice][0]
        if scope == "County":
            field["recordName"] = group + " · " + details["countyName"]
        else:
            field["recordName"] = group if scope == "Group" else scope
        result.append(dict(label=label, actual=actual, historyOnly=True, scope=scope, counter=field, **details))

    def flag_count(base, kind, valid, counted):
        flags = []
        for key in savedit.STUNT_KINDS[qualifier]:
            if not range_access.unique(stats, duplicates, base, key, featurelib.STORY, kind):
                return None
            flag = stats.value(base, key)
            if not valid(flag):
                return None
            flags.append(flag)
        return str(sum(flag == counted for flag in flags))

    if choice == "jumps":
        challenges = flag_count("completionstate", "u8", lambda state: type(state) is int and state in (0, 1, 3), 3)
        history("Challenges completed", "stuntjumpchallengescompleted", qualifier, "int16", "Group",
                challenges, metric="Challenges")
    par = flag_count("partimecompleted", "bool", lambda flag: type(flag) is bool, True) if choice == "base" else None
    history("Par times completed", "partimescompleted", qualifier, "u32", "Group", par, metric="Par times")

    if qualifier in savedit.STUNT_COUNTIES:
        prefix, counties = savedit.STUNT_COUNTIES[qualifier]
        for county, capacity in counties.items():
            q = prefix + county + "countylocations"
            details = dict(countyName=STUNT_COUNTY_NAMES[county], capacity=capacity)
            history("Completed", "uniquestuntscompleted", q, "int16", "County", metric="Completed", **details)
            if choice == "jumps":
                history("Challenges", "stuntjumpchallengescompleted", q, "int16", "County", metric="Challenges", **details)

    for label, base, storage in STUNT_ALL:
        history(label, base, "totalstunts", storage, "All stunts")
    scope = "Group" if choice == "jumps" else "All stunts"
    for field in cv.stunt_performance(fields, duplicates, choice):
        field["recordName"] = STUNTS[choice][0] if choice == "jumps" else "All stunts"
        result.append(dict(label=field["label"], counter=field, actual=None, historyOnly=True, scope=scope))
    return result


# Progress order, followed by each map filter's race capacity. Trials are separate.
RACING = {
    "vcgroup": ("Hit 'n' Run VC", (("Salton", 3), ("La Perle", 2), ("Ocean Beach", 2), ("Gloriana Key", 2))),
    "lcgroup": ("Animal Crackers", (("Big Pine", 2), ("Ranchers", 2), ("Redshaw's", 2), ("Grayson", 2))),
    "gellhornracewaygroup": ("Gellhorn International Raceway",
                             (("Keep It PG", 5), ("Supercar", 3), ("Superbike", 3))),
    "hamletboonespeedwaygroup": ("Boone Speedway", (("Elimination", 2),)),
    "ambrosiagroup": ("Ambrosia Raceway Park", (("Demolition", 2),)),
    "thrillbillymudclubgroup": ("Thrillbilly Mud Club", (("Dirt Track", 6), ("Oval Track", 2))),
}


def race_evidence(line):
    """Keep record wins, venue credit and the global counter independent."""
    grouped = defaultdict(list)
    for g in line["groups"]:
        grouped[g["id"]].append(g)
    groups = {key:matches[0] for key,matches in grouped.items() if len(matches)==1}
    venues = []
    for key,(title,parts) in RACING.items():
        capacity = sum(n for _,n in parts)
        saved = groups.get(key,{}).get("uniqueWon")
        known = type(saved) is int and saved >= 0
        venues.append(dict(label=title, capacity=capacity, counter=saved if known else None,
                           credit=min(saved,capacity) if known else None))
    records = line["items"]
    expected = {featurelib.hexid(k) for k in activities2.RACES}
    complete = len(records)==len(expected) and {r["id"] for r in records}==expected
    def saved_sum(rows, key, valid):
        if valid and all(type(r.get(key)) is int and r[key]>=0 for r in rows):
            return sum(r[key] for r in rows)
    totals=[]
    for key,label in (("played","Entries"),("won","Wins")):
        individual=saved_sum(records,key,complete)
        venue=saved_sum(groups.values(),key,groups.keys()==RACING.keys() and len(line["groups"])==len(RACING))
        totals.append(dict(label=label,individual=individual,venue=venue))
    return dict(venues=venues, total=len(expected),
                totals=totals,
                wins=sum(r["won"]>0 for r in records) if totals[1]["individual"] is not None else None,
                capacity=sum(v["capacity"] for v in venues),
                credit=sum(v["credit"] for v in venues) if all(v["credit"] is not None for v in venues) else None)


def race_totals(save,rows,menu):
    stats=featurelib.Stats(save.text(featurelib.STATS))
    repeated=cv.duplicate_stat_keys(stats)
    wins=[value(r,"Won") for r in rows]
    counted=(sum(x>0 for x in wins) if len(wins)==len(activities2.RACES)
             and all(type(x) is int for x in wins) else None)
    venue=[value(r,"Unique races won") for r in menu]
    capacities=[sum(n for _,n in parts) for _,parts in RACING.values()]
    credit=(sum(min(n,limit) for n,limit in zip(venue,capacities,strict=True))
            if len(venue)==len(capacities) and all(type(x) is int for x in venue) else None)
    _,_,counter,q,_,_=activities2.LINE["races"]
    progress=(activities2.TP,q,activities2.ST)
    return dict(records=counted,total=len(activities2.RACES),venues=credit,capacity=sum(capacities),
                counter=stats.value(*counter) if range_access.unique(stats,repeated,*counter,"u32") else None,
                credit=stats.value(*progress) if range_access.unique(stats,repeated,*progress,"float") else None)


VENUE_EXTRA = (("First place reached","firstplacereached"),("Unique races completed","uniqueracescompleted"))


def race_menu(groups, editor):
    import race_results
    results=race_results.inspect(editor._save)
    pools={p["venue"]:p for p in results["pools"]}
    fields=cv.StatFields(editor)
    repeated=cv.duplicate_stat_keys(fields.stats)
    def stat(label,base,key,unit=None):
        if range_access.unique(fields.stats,repeated,base,key,activities2.ST,"u32"):
            return fields.get(label,base,key,unit=unit)
    saved = {g["id"]: g for g in groups}
    result = []
    for key, (title, filters) in RACING.items():
        group = saved.get(key, {})
        capacity = sum(n for _, n in filters)
        description = f"{capacity} races · " + " · ".join(f"{name} ({n})" for name, n in filters)
        values = []
        for field, label in (("uniquePlayed", "Unique races entered"), ("uniqueWon", "Unique races won"),
                             ("played", "Total races entered"), ("won", "Races won"),
                             ("cash", "Cash won"), ("lost", "Races lost")):
            amount = group.get(field)
            base = {"uniquePlayed": "uniqueracesplayed", "uniqueWon": "uniqueraceswon",
                    "played": "racesplayed", "won": "raceswon", "cash": "cashwon", "lost": "raceslost"}[field]
            entry=stat(label, base, key, unit="money" if field == "cash" else None)
            if entry and field in ("uniquePlayed", "uniqueWon") and amount is not None and amount>capacity:
                description += f" · Saved {label.lower()} counter {amount}"
            values.append(entry or {"label": label, "type": "string", "readOnly": True, "value": "Unknown"})
        result.append({"label": title, "description": description, "sectionName": "Racing", "values": values,
                       "results":pools.get(key),
                       "additionalResults":results["additionalPools"] if key=="gellhornracewaygroup" else [],
                       "vcBest":results["vcBest"] if key=="vcgroup" else None,
                       "completedCounter":stat("Races completed","racescompleted",key),
                       "extraCounters":[stat(label,base,key) or {"label":label,"readOnly":True}
                                        for label,base in VENUE_EXTRA]})
    return result


def tab_size(domain, tab, animal_pages):
    if domain == "robberies":
        return robbery_fields.PAGES[tab][1]
    if domain == "animals":
        return len(animal_pages[tab])
    if domain == "challenges":
        return 10
    return PAGES.get(domain, {}).get(tab)


def value(record, key="Actual in save"):
    return next((v["value"] for v in record["values"] if v["label"] == key), None)


def play_totals(save,rows,tab):
    """Read checklist counters independently of the records on the active page."""
    stats=featurelib.Stats(save.text(featurelib.STATS))
    repeated=cv.duplicate_stat_keys(stats)
    def read(base,q,owner,kind):
        if range_access.unique(stats,repeated,base,q,owner,kind):
            return stats.value(base,q,owner)
    def count(group,label,size):
        flags=[value(row,label) for row in rows if row.get("editGroup")==group]
        if len(flags)==size and all(type(x) is bool for x in flags):
            return sum(flags)
    def item(group,label,size,counter,credit,threshold,extra=None):
        return dict(count=count(group,label,size),size=size,counter=counter,
                    credit=read(activities2.TP,credit,activities2.ST,"float"),
                    threshold=threshold,extra=extra)
    a=activities2
    if tab=="games":
        _,_,key,q,total,_=a.LINE["videogames"]
        available=count(None,"Unlocked",4)
        return {"Games":item(None,"Started",4,read(*key,"u8"),q,total,
                             dict(completed=count(None,"Completed",4),access=available))}
    result={}
    for line,group,label,size in (("pool","Pool","Opponent flag",7),("minigolf","Mini golf","Completed",2)):
        _,_,key,q,total,_=a.LINE[line]
        result[group]=item(group,label,size,read(*key,"int32"),q,total)
    result["Basketball"]=item("Basketball","Scored",100,read("hoopscored",hoops.ALL,a.ST,"u32"),hoops.ALL,90)
    return result


def drone_progress(save,stats,repeated=None):
    """Report each independent source without inferring access or paying fees."""
    a=activities2
    data={}
    if repeated is None:
        repeated=cv.duplicate_stat_keys(stats)
    def read(base,q,owner,kind):
        if range_access.unique(stats,repeated,base,q,owner,kind):
            return stats.value(base,q,owner)
    venues=a.DRONE_VENUES
    found=[read("found",0,v,"bool") for v in venues]
    flags=[[read("completionstate",r,v,"u8") for r in a.DRONE_ROUTES] for v in venues]
    states=[x for group in flags for x in group]
    data["credit"]=read(a.TP,a.LINE["drones"][3],a.ST,"float")
    data["counter"]=read("droneracesroutescompleted",0,a.ST,"int32")
    if all(type(x) is int and x in cv.DRONE_STATES for x in states):
        data.update(flown=sum(x!=0 for x in states),par=states.count(3),total=len(states))
    if all(type(x) is bool for x in found):
        data.update(found=sum(found),venues=len(found))
    counters=[read(base,0,a.ST,kind) for _,base,kind in cv.DRONE_GLOBAL]
    completed=[read("routescompleted",0,v,"u8") for v in venues]
    if "found" in data and "flown" in data and None not in counters+completed:
        data["consistent"]=(counters==[data["found"],data["flown"]] and
                            completed==[sum(x!=0 for x in group) for group in flags])
    pools=a._read_records(save,(a.DRONE_RECORDS,)) if sum(e[0]==a.POOLS for e in save.ents)==1 else None
    if pools:
        pool=pools[0]
        data.update(present=pool["present"],results=pool["won"],known=pool["known"])
    import progress_fields
    fees=progress_fields.drone_fee_fields(save)
    data.update(paid=sum(v["value"] for v in fees.values()),listed=len(fees),missing=len(venues)-len(fees))
    return data


def drone_totals(editor,menu,flown):
    fields=cv.StatFields(editor)
    flags=[record["droneFound"] for record in menu]
    found=sum(flags) if len(flags)==14 and all(type(v) is bool for v in flags) else None
    repeated=cv.duplicate_stat_keys(fields.stats)
    counters=list(cv.drone_stats(fields,repeated,"story000"))
    differences=[]
    for field,n in zip(counters,(found,flown)):
        if n is not None and type(field["value"]) is int and n!=field["value"]:
            differences.append(f"{field['label']} · saved {field['value']}, counted {n}")
    mismatched=[record["label"] for record in menu if record["droneMismatch"]]
    if mismatched:
        differences.append("Review venue counters · "+", ".join(mismatched))
    actual=f"{found} venues · {flown} routes" if None not in (found,flown) else None
    result=cv.attach(cv.row("Top Fun Drones","All venues",actual),*counters)
    result["evidence"]=drone_progress(editor._save,fields.stats,repeated)
    result["differences"]=differences
    return result


def progress(editor, domain, tab, choice, rows):
    """Return a separate, read-only overview when one menu card spans many records."""
    row = cv.row
    if domain == "challenges":
        stat = cv.StatFields(editor).get
        sid = next(sid for sid, key, _ in challenges.CATEGORIES if key == tab)
        return [cv.attach(row("Category", "Completed challenges", sum(value(r) == "Yes" for r in rows)),
                          stat("Counter", challenges.B_COUNTER, sid))]
    if domain == "activities":
        if tab == "stunts" and not choice:
            result = []
            for kind, (title, flag) in STUNTS.items():
                group = [r for r in rows if r["activity"] == kind]
                result.append(row(title, "Completed", sum(value(r, flag) is True for r in group),
                                  Total=len(group)))
            return result
        if tab == "racing":
            line = next(x for x in activities2.read(editor.working_path.read_bytes())["lines"] if x["key"] == "races")
            return race_menu(line["groups"], editor)
        if tab == "top-fun-drones":
            import progress_fields
            fees=progress_fields.drone_fee_fields(editor._save)
            routes = defaultdict(dict)
            labels = {}
            for record in rows:
                owner=record["droneOwner"]
                labels[owner]=record["label"]
                routes[owner][record["droneRouteId"]]=record["values"][1]["value"]
            fields=cv.StatFields(editor)
            duplicates=cv.duplicate_stat_keys(fields.stats)
            result = []
            for owner, grouped in routes.items():
                states=[grouped.get(tier) for tier in activities2.DRONE_ROUTES]
                known=all(type(x) is int and x in cv.DRONE_STATES for x in states)
                flown=sum(x in (1,3) for x in states)
                record=row(labels[owner],"Routes flown",f"{flown}/{len(states)}" if known else None,
                           **{"Par beaten":states.count(3) if known else "Unknown"})
                found,counter,best=cv.drone_stats(fields,duplicates,owner)
                record["droneMismatch"]=known and counter["type"]=="integer" and counter["value"]!=flown
                record["droneFound"]=found["value"]
                cv.attach(record,found,counter,fees.get(owner,dict(label="Fee paid",type="string",value="Unknown",readOnly=True)),best)
                result.append(record)
            return result
        if tab == "shooting-ranges":
            import range_awards
            import race_results
            milestones = race_results.range_tier_results(editor._save)
            matches = race_results.range_match_controls(editor._save, milestones)
            wraps = range_awards.course_wraps(editor._save)
            stat_fields = cv.StatFields(editor)
            stats = stat_fields.stats
            blocked = range_access.medal_issues(stats)
            duplicates = cv.duplicate_stat_keys(stats)
            verified = blocked is not None
            root = stat_fields.root

            def field(label, base, tier, owner, unit=None):
                key = (featurelib.h(base), featurelib.h(tier) if tier else 0, featurelib.h(owner))
                if key not in stats.where or key in duplicates:
                    return {"label": label, "value": "Unknown", "type": "string", "readOnly": True}
                group, index = stats.where[key]
                amount = stats.value(base, tier, owner)
                return {"label": label, "section": "0635cbd9", "value": amount,
                        "type": "number" if isinstance(amount, float) else "integer",
                        "path": editor._stat_value_path(root, group, index), "unit": unit}

            def access_field(label, base, tier, owner):
                result = field(label,base,tier,owner)
                expected = bool if base=="unlocked" else int
                if type(result["value"]) is not expected:
                    return dict(label=label,value="Unknown",type="string",readOnly=True)
                result.update(type="boolean" if expected is bool else "integer",rangeAccess=True)
                return result

            groups = defaultdict(dict)
            for record in rows:
                venue, difficulty = record["venue"].title(), record["difficulty"].title()
                owner, tier = record["course"].split("/")
                record["milestones"] = milestones.get((featurelib.hexid(featurelib.h(owner)), featurelib.hexid(featurelib.h(tier))))
                record["milestoneMatch"] = matches.get((featurelib.hexid(featurelib.h(owner)), featurelib.hexid(featurelib.h(tier))))
                record["accessState"] = range_access.classify(stats, record["venue"], owner, tier,duplicates)
                if not range_access.unique(stats,duplicates,"highestmedal",tier,owner,"u8"):
                    record["medal"]=None
                    record["values"][0].update(value="Unknown",tone=None)
                timed = record["venue"] == "griffin" or owner == "rodgersmarketrange"
                if timed:
                    record["description"] += " · " + ("Time remaining" if owner == "griffinvillarange" else "Elapsed time")
                completed = field("Times completed", "timescompleted", tier, owner)
                if not completed.get("readOnly"):
                    completed.update(mode="range_completed", path="/completed/" + record["course"])
                record["values"][1:] = [
                    field("Best time" if timed else "Best score", "bestscore", tier, owner, "ms" if timed else None),
                    field("Recent time" if timed else "Recent score", "recentscore", tier, owner, "ms" if timed else None), completed,
                    field("Times cancelled", "timescancelled", tier, owner),
                    field("Shots", "shots", tier, owner), field("Hits", "hits", tier, owner),
                    field("Accuracy", "accuracy", tier, owner, "%"),
                    field("Bullseyes", "bullseyes", tier, owner)]
                groups[venue, record["label"]][difficulty] = record
            result = []
            for venue in ("Rodgers", "Griffin"):
                if choice and venue.lower() != choice:
                    continue
                courses = [(name, records) for (site, name), records in groups.items() if site == venue]
                medals = [r["medal"] for _, records in courses for r in records.values()]
                valid = [m for m in medals if type(m) is int and m in range(5)]
                total = sum(activities2._medals_won(m) for m in valid)
                medal_text = f"{total} / {len(medals) * 3}"
                if len(valid) != len(medals):
                    medal_text += f" · {len(medals)-len(valid)} unknown"
                site = venue.lower()
                access = {}
                for name, records in courses:
                    owner = next(iter(records.values()))["course"].split("/")[0]
                    tiers = [access_field(level,"unlocked",record["difficulty"],owner)
                             for level,record in records.items()]
                    known = all(type(t["value"]) is bool for t in tiers)
                    actual = f"{sum(t['value'] for t in tiers)} / {len(tiers)}" if known else None
                    access[name] = cv.attach(row(name,venue+" · Difficulties unlocked",actual),
                        access_field("Range unlocked","unlocked",0,owner),*tiers,
                        access_field("Difficulty counter","challengesunlocked",0,owner))
                flags = [value(r,"Range unlocked") for r in access.values()]
                unlocked = sum(flags) if len(flags)==6 and all(type(f) is bool for f in flags) else None
                saved = access_field("Range counter","shootingrangecoursesunlocked",0,site)
                note = f"{venue} · Location stats"
                result.append({"label": dict(activities2.VENUES)[site], "description": note,
                               "rangeCounters": range_counters.rows(editor._save, stat_fields, duplicates, site),
                               "accessMismatch": unlocked is not None and type(saved["value"]) is int and saved["value"]!=unlocked,
                               "sectionName": venue, "values": [
                                   field("Time at range", "totalplayingtimems", 0, site, "ms"),
                                   field("Shots fired", "shots", 0, site),
                                   {"label": "Ranges unlocked", "value": f"{unlocked} / 6" if unlocked is not None else "Unknown",
                                    "type": "string", "readOnly": True, "tone":"good" if unlocked is not None else None},
                                   saved,
                                   {"label": "Medals", "value": medal_text,
                                    "type": "string", "readOnly": True}]})
                for name, records in courses:
                    slots = []
                    for level, record in records.items():
                        slot = {"label": f"Difficulty {len(slots) + 1}", "level": level,
                                "courseName": name, "value": record["medal"], "type": "integer",
                                "mode": "range_medal", "section": "0635cbd9",
                                "path": "/medal/" + record["course"]}
                        if blocked and record["course"] in blocked:
                            slot["blockedMedals"]=blocked[record["course"]]
                        if type(record["medal"]) is not int or record["medal"] not in range(5):
                            slot.update(readOnly=True, mode=None, value="Missing medal" if record["medal"] is None
                                        else "Unrecognized medal value", type="string")
                        elif not verified:
                            slot.update(readOnly=True, mode=None, value=activities2.MEDALS[record["medal"]].title(),
                                        type="string", hint="A missing or unknown medal prevents checking the shared totals.")
                        if len(slots) == 3:
                            record["values"].append({**slot, "label": "Master trophy"})
                        else:
                            slots.append(slot)
                    measure = "Time remaining" if name == "Villa Range" else (
                        "Best time" if site == "griffin" or name == "Market Range" else "Best score")
                    result.append({"label": name, "description": venue + " · " + measure,
                                   "sectionName": venue, "values": slots, "wrap":wraps.get(name),
                                   "access":access[name]})
            return result
        if tab == "sports":
            flags = {}
            for record in rows:
                for field in record["values"]:
                    if field.get("mode")=="game_stat" and field.get("gameType")=="bool":
                        key = tuple(field["expected"][:3])
                        flags[key] = field["value"] if key not in flags else None
            def flag(base, qualifier, owner="story000"):
                return flags.get((featurelib.h(base),featurelib.h(qualifier) if qualifier else 0,featurelib.h(owner)))
            def flag_count(base, qualifiers, expected):
                group = [flag(base,q) for q in qualifiers]
                return sum(group) if len(group)==expected and all(type(v) is bool for v in group) else None
            tables = flag_count("tablecompleted",cv.POOL_TABLE_LABELS,17)
            fish = editor._animal_fields("fishing")
            caught = [value(r, "Caught") for r in fish]
            return [
                row("Fishing", "Species caught", sum(x > 0 for x in caught) if all(x is not None for x in caught) else None,
                    Total=len(fish)),
                row("Hunting", "Bret's target decks",
                    next(x["counter"] for x in activities2.read(editor.working_path.read_bytes())["lines"]
                         if x["key"] == "bret"), Total=15),
                *[row(name, "Course completed",flag("coursecompleted",0,owner))
                  for owner,name in reversed(activities2.MINIGOLF)],
                *[row(name,"Full challenge completed",flag("fullchallengecompleted",0,owner))
                  for owner,name in cv.GOLF_NAMES.items()],
                row("Basketball", "Hoops scored",flag_count("hoopscored",map(hoops.hoop_name,range(100)),100), Total=100),
                row("Pool", "Opponent flags · Tables completed " + (f"{tables}/17" if tables is not None else "unknown"),
                    flag_count(activities2.B_POOL_FLAG,activities2.POOL_VENUES,7), Total=7),
            ]
    if domain == "collections" and tab == "exploration":
        counts = {r["label"]: value(r) for r in rows if r["description"] == "Identified records"}
        tables = collectibles2._tables(editor._save.text(collectibles2.SEC))
        wyman = collectibles2._found(tables, "U", collectibles2.WYMAN.values())
        stats = featurelib.Stats(editor._save.text(featurelib.STATS))
        underwater = stats.value("totalprogressmade", "photoopsexconsunderwaterdiscoveries")
        repeated = cv.duplicate_stat_keys(stats)
        def credit(qualifier):
            return stats.value("totalprogressmade", qualifier) if range_access.unique(stats,repeated,"totalprogressmade",qualifier,"story000","float") else None
        mixes = collectibles2._found(tables,"U",collectibles2.MUSIC_MIX_LOCATIONS.values())
        return [
            row("Underwater Discoveries", "Checklist complete" if underwater == 100 else "Partial mapping",
                33 if underwater == 100 else None, Total=33),
            row("Magazines, Books & Comics", "Identified only", counts["Magazines, Books & Comics"], Total=27),
            row("Book Swaps", "Found", counts["Book Swaps"], Total=7),
            row("Meditation Spots", "Completed", sum(value(r) == "Yes" for r in rows
                if r["description"] == "Meditation completed"), Total=18),
            row("Cocaine Flamingos", "World records destroyed", counts["Cocaine Flamingos"], Total=125, **{"Checklist target":100,"Saved checklist %":credit("destructiblepinkflamingos")}),
            row("Music mix locations", "Location discoveries", mixes[0] if not any(mixes[1:]) else None, Total=7),
            row("Unique Playlists", "Saved checklist percentage", None if credit("musicmixsets") is None else f"{credit('musicmixsets'):g}%", **{"Checklist target":2}),
            row("Styles", "Identified only", counts["Luxury Watches"] + counts["Magazine Styles"], Total=79),
            row("Wyman's Cars", "Found", wyman[0] if not any(wyman[1:]) else None, Total=5),
        ]
    if domain == "collections" and tab == "kenton-treasures":
        def treasure_summary(site, size, totals):
            found, sold = totals
            return row(site, "Treasures found", None if found is None else f"{found} / {size}",
                       Sold=None if sold is None else f"{sold} / {size}")
        return [treasure_summary("All sites", len(rows), cv.kenton_totals(rows)),
                *[treasure_summary(*site) for site in cv.kenton_sites(rows)]]
    if domain == "collections" and tab == "waink-locations":
        summary = []
        for name in ("Landmarks", "Curiosities", "Sculptures", "Peewees Billboards", "No Flusher Tags"):
            group = [r for r in rows if r["scanGroup"] == name]
            count = sum(bool(r["values"][0]["value"]) for r in group if r["values"])
            actual = f"{count} / {len(group)}" if all(r["values"] for r in group) else None
            summary.append(row(name, "Scanned", actual, Named=sum(not r["unverified"] for r in group)))
        return summary
    return []
