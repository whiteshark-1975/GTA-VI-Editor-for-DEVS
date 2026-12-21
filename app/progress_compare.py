"""Read-only, identity-based comparisons. Never interpret a missing row as zero."""
import featurelib as fl
import scan_records
import category_views
import progress_fields
import challenge_counters
import challenge_scores
import last_mission
import cheat_extras
import additional_stats
import animal_stat_creation
import menu_counts
import garage_fields
import compendium
import variant_fields
import character_fields
import range_access
import range_counters
import range_awards
import gangs
import gang_fields
import studied_fields
import robbery_fields
import card_world
import card_inventory
import items
import tasks
import sidemissions as side
from collections import Counter
import copy
import math


def collections(save):
    c=scan_records.coll
    tables=c._tables(save.text(c.SEC))
    for kind,keys in (("Cards",c.CARDS),("Ahol",c.AHOL),("1010",c.MURALS_1010)):
        family="I" if kind=="Cards" else "U"
        for n,key in enumerate(keys,1):
            if family=="I":
                label=c.carddata.TEAM_NAMES[c.CARD_TEAM[key]]+" · "+c.CARD_LABEL[key]
            else:
                label=f"Ahol piece {n}" if kind=="Ahol" else f"1010 mural {n}"
            slots=tables[family]["pos"].get(key,[])
            if len(slots)!=1:
                yield (kind,key),label,UNVERIFIED
                continue
            entry=c._entry(tables,family,slots[0])
            stamp,flag=entry[:2]
            if flag==0 and not any(entry):
                status="Not found"
            elif flag in (5,7) and 0<stamp<=253402300799 and (family=="I" or flag==5):
                status=("Sold" if flag==7 else "Found")+" · "+scan_records.utc_text(stamp)+" UTC"
            else:
                yield (kind,key),label,UNVERIFIED
                continue
            if family=="I":
                if entry[2:]!={0:(0,0),5:(1,0),7:(1,1)}[flag]:
                    status+=f" · pickups {entry[2]} · sold {entry[3]}"
            yield (kind,key),label,status
    for row in scan_records.rows(save):
        name=row["label"]+(" (unverified location)" if row["unverified"] else "")
        if not row["values"]:
            yield (row["scanGroup"],row["scanPath"]),name,UNVERIFIED
            continue
        field=row["values"][0]
        yield (row["scanGroup"],field["path"]),name,field["value"]+" UTC" if field["value"] else "Not scanned"


def exploration(save):
    c=scan_records.coll
    tables=c._tables(save.text(c.SEC))
    for title,pool in progress_fields.EXPLORATION.items():
        for n,(name,key) in enumerate(pool.items(),1):
            positions=tables["U"]["pos"].get(key,[])
            if len(positions)!=1:
                continue
            stamp,flag=c._entry(tables,"U",positions[0])
            if (stamp,flag)==(0,0):
                status="Not found"
            elif flag==c.DONE and 0<stamp<=253402300799:
                status="Found · "+scan_records.utc_text(stamp)+" UTC"
            else:
                continue
            yield (title,key),category_views.exploration_label(title,name,n),status


def kenton_pickups(save):
    c=scan_records.coll
    tables=c._tables(save.text(c.SEC))
    for site,items in category_views.KENTON.items():
        for n,(hex_key,name) in enumerate(items.items(),1):
            key=int(hex_key,16)
            positions=tables["U"]["pos"].get(key,[])
            if len(positions)!=1:
                continue
            stamp,flag=c._entry(tables,"U",positions[0])
            if (stamp,flag)==(0,0):
                status="Not found"
            elif flag in (c.DONE,c.RETURNED) and 0<stamp<=253402300799:
                status=("Sold" if flag==c.RETURNED else "Found")+" · "+scan_records.utc_text(stamp)+" UTC"
            else:
                continue
            label=category_views.DIVE_LABELS.get(name,f"Treasure {n}")
            yield ("Kenton treasures",key),site+" · "+label,status
    for n,(key,pieces) in enumerate(category_views.ocio_pickups(tables),1):
        if pieces is not None:
            yield ("Ocio doubloons",key),f"N.S. del Ocio · Pickup {n}",str(pieces)


def art_discovery(save):
    count = scan_records.art_map_count(save)
    if count is None:
        raise ValueError("Unverified street art discovery")
    yield ("Map discovery", "ahol"), "Ahol street art", f"{count} / {len(scan_records.coll.AHOL)}"


def card_owners(data):
    """Only compare complete, unambiguous pocket layouts for both characters."""
    c=scan_records.coll
    _,holders=card_inventory.read(data)
    for key in c.CARDS:
        holder=holders.get(c.CARD_ITEM[key],("",0))
        if holder is None:
            continue
        who,count=holder
        label=c.carddata.TEAM_NAMES[c.CARD_TEAM[key]]+" · "+c.CARD_LABEL[key]
        yield ("Card inventory",key),label,(who,count)


def gym_documents(data):
    import gym_fields,gyms
    documents,count,reason=gym_fields.inspect_save(data)
    valid=reason not in ("Membership inventory unavailable","Membership documents need verification")
    yield ("Gym memberships","count"),"Gyms · Purchase counter",str(count) if count is not None else UNVERIFIED
    for gid,_,name,_,grade in gyms.GYMS:
        label=name+(" (likely match)" if grade=="likely" else "")+" · Membership"
        yield ("Gym memberships",gid),label,("Owned" if gid in documents else "Missing") if valid else UNVERIFIED


def gym_visits(save):
    import gyms
    entries=(*gyms.GYMS,(None,"musclesands","Muscle Sands","",None))
    yield from named_stats(save,"Gym visits",(
        ("gymused",q,"bool",name+(" (likely match)" if grade=="likely" else "")+" · Used")
        for _,q,name,_,grade in entries))


def sports_and_games(save):
    """Reuse the editor's typed field readers, including every qualified golf hole."""
    from types import SimpleNamespace
    from editor import SaveEditor
    cv=category_views
    act=cv.activities2
    fields=cv.StatFields(SimpleNamespace(_save=save,_stat_value_path=SaveEditor._stat_value_path))
    duplicates=cv.duplicate_stat_keys(fields.stats)
    def controls(group,title,entries):
        for v in entries:
            if v["label"]=="Actual in save":
                continue
            label=title+" · "+v["label"]
            if v.get("mode")!="game_stat":
                yield (group,"unavailable",label),label,UNVERIFIED
                continue
            base,q,owner,kind,_=v["expected"]
            n=v["value"]
            if kind=="bool":
                display="Yes" if n else "No"
            elif v.get("unit")=="ms":
                display=duration(n)
            elif v.get("unit")=="percent":
                display=str(n)+"%"
            else:
                display=str(n)
            yield (group,base,q,owner),label,display
    yield from controls("Games","All cabinets",cv.arcade_totals(fields,duplicates))
    for group,entries,reader in (("Games",act.ARCADE,cv.arcade_record),
                                 ("Mini golf",act.MINIGOLF,cv.golf_record),
                                 ("Golf challenges",cv.GOLF_NAMES.items(),cv.challenge_course)):
        for owner,title in entries:
            row=reader(fields,owner,title,duplicates)
            yield from controls(group,title,row["values"]+[v for hole in row.get("holes",[]) for v in hole])
    for row in cv.basketball_rows(fields,duplicates):
        yield from controls(row["editGroup"],row["label"],row["values"])
    def stat(*spec):
        return cv.sport_stat(fields,duplicates,*spec)
    for q in act.POOL_VENUES:
        name=cv.activity_label(cv.POOL_VENUES,act._name(q),"Pool opponent")
        yield from controls("Pool",name,[stat("Opponent flag",act.B_POOL_FLAG,q,"bool"),stat("Wins","gameswon",q,"int32")])
    for q,name in cv.POOL_TABLE_LABELS.items():
        yield from controls("Pool tables",name,[stat("Completed","tablecompleted",q,"bool")])
    yield from controls("Pool totals","Pool",[stat(label,base,"pool","int32") for label,base in cv.POOL_COUNTERS])
    if sum(entry[0] == fl.STATS for entry in save.ents) == 1:
        for group in cv.SPORT_HISTORY:
            for row in cv.sport_history_rows(fields, duplicates, group):
                yield from controls(group, row["label"], row["values"])


def activities(editor,save):
    view=copy.copy(editor)
    view._save=save
    for row in view._stunt_fields("0635cbd9"):
        for v in row["values"]:
            if not v.get("path") or v.get("mode")=="stunt_challenge":
                continue
            val=v["value"] if v.get("mode")=="stunt_run_value" else v["expected"]
            label=v["label"]
            if v.get("mode")=="stunt_jump":
                label="Result"
                val={0:"Incomplete",1:"Completed",3:"Challenge completed" if row["activity"]=="jumps" else "Under par" if row["activity"]=="base" else "Completed (3)"}[val]
            elif type(val) is bool:
                val="Yes" if val else "No"
            elif v.get("mode")=="run_seconds":
                val=f"{val} ms"
            elif v.get("mode")=="run_mph":
                val=f"{val} m/s"
            elif v.get("unit"):
                val=f"{val} {v['unit']}"
            yield ("Stunts",row["atlasId"],label),row["label"]+" · "+label,str(val)


def character_sales(save):
    stats=fl.Stats(save.text(fl.STATS))
    repeated=category_views.duplicate_stat_keys(stats)
    for qualifier,title in (("soldkentontreasures","Kenton"),("soldsportscards","Card sales")):
        amounts=category_views.sale_earnings(stats,repeated,qualifier)
        for owner in ("Jason","Lucia"):
            if owner in amounts:
                yield ("Character earnings",qualifier,owner),title+" · "+owner,amounts[owner]


def collection_counts(save):
    yield from named_stats(save,"Collection counters",(
        ("numcollected","collectibles","u32","Collectibles"),
        ("numcollected","collectiblesetscompleted","u32","Kenton sets"),
        ("totalprogressmade","soldkentontreasures","float","Kenton progress"),
        ("lifetimemoneyearned","soldkentontreasures","int64","Kenton earnings"),
        ("totalprogressmade","booksandmagazines","float","Books and magazines progress"),
        ("totalprogressmade","styles","float","Style progress")))


def card_counts(save):
    yield from named_stats(save,"Card counters",(
        ("numcollected","collectiblecards","u32","Cards collected"),
        ("numcollected","sportcardsetscompleted","u32","Card sets"),
        ("totalprogressmade","soldsportscards","float","Card set progress"),
        ("lifetimemoneyearned","soldsportscards","int64","Card sale earnings")))


UNVERIFIED = object()


def named_stats(save,group,specs):
    stats=fl.Stats(save.text(fl.STATS))
    repeated=category_views.duplicate_stat_keys(stats)
    for base,q,kind,label in specs:
        row=stats.row(base,q)
        if not row or row["type"]!=kind or (fl.h(base),fl.h(q),fl.h("story000")) in repeated:
            yield (group,base,q),label,UNVERIFIED
            continue
        n=row["value"]
        display="$"+format(n,",").replace(",",".") if kind=="int64" else str(n)+("%" if kind=="float" else "")
        if kind=="bool":
            display=("Yes" if n else "No") if type(n) is bool else UNVERIFIED
        yield (group,base,q),label,display


def challenge_counts(save):
    for field in challenge_counters.controls(save):
        yield ("Challenge counters", field["challengeCounter"], field["path"]), field["recordName"], str(field["value"])


def animal_counters(save, targets=None):
    for key,label,value,path,mode in animal_stat_creation.comparison(save):
        if targets is not None:
            targets[key]=(path,mode)
        yield ("Animal statistics",*key),label,str(value)


def extra_stats(save, targets=None):
    for field in additional_stats.controls(save):
        key=tuple(field["expected"][:3])
        if targets is not None:
            targets[key]=field["path"]
        value=field["value"]
        if field.get("unit")=="money":
            value="$"+format(int(value),",").replace(",",".")
        elif field.get("unit")=="ms":
            value=duration(int(value))
        elif field.get("unit"):
            value=f"{value} {field['unit']}"
        elif field.get("options"):
            # Compare the exact identifier even when both labels are unresolved.
            value=(value,field["options"][value])
        label=f"{field['additionalGroup']} · {field['recordName']}"
        yield ("Additional Stats",field["additionalArea"],field["additionalTab"],*key),label,value


def last_mission_reference(save):
    field=last_mission.control(save)
    if field:
        yield ("Last mission",),field["label"],(field["value"],field["displayValue"],field["missionTab"])


def saved_challenge_scores(save):
    for fields in challenge_scores.controls(save).values():
        for field in fields:
            value=field["value"]
            if type(value) is bool:
                value="Yes" if value else "No"
            elif field.get("unit")=="money":
                value="$"+format(int(value),",").replace(",",".")
            yield ("Challenge scores",field["challengeTab"],field["path"]),field["recordName"],value


def robbery_counts(save):
    rf=robbery_fields
    for row in rf.history_rows(save):
        for field in row["values"]:
            if field.get("readOnly") or not field.get("path"):
                continue
            value = str(field["value"])
            if field.get("unit") == "money":
                value = "$" + format(int(value), ",").replace(",", ".")
            yield ("Robbery history", field["path"]), " · ".join((row["description"], row["label"], field["label"])), value
    stats=rf.robbery_stats(save)
    repeated=category_views.duplicate_stat_keys(stats) if stats is not None else set()
    root=fl.payload(stats.txt,fl.STATS) if stats is not None else None
    for tab,(name,label) in rf.BANK_RECORDS.items():
        owner=fl.hexid(fl.h(name))
        prefix=f"/robbery/{tab}/records/{owner}"
        record=rf.bank_records(stats,repeated,root,tab)[0]

        def entry(field, suffix):
            value=field["value"]
            if "sourcePath" not in field:
                value=UNVERIFIED
            elif type(value) is bool:
                value="Yes" if value else "No"
            else:
                value=str(value)
            title=field.get("recordName",label)+" · "+field["label"]
            return ("Additional bank records",tab,f"{prefix}/{suffix}"),title,value

        for key,field in zip(gang_fields.SAVED_OPERATION_SCALARS,record["values"],strict=True):
            yield entry(field,key)
        for slot in record["slotRecords"]:
            path=f"slot/{slot['slot']}"
            yield entry(slot["item"],path+"/item")
            yield entry(slot["takenControl"],path+"/taken")

    def amount(base,q):
        value=rf.verified_counter(stats,repeated,base,q)
        if value is None:
            return UNVERIFIED
        return "$"+format(value,",").replace(",",".") if base=="robbedcashvalue" else str(value)
    for tab,(title,_) in rf.PAGES.items():
        q="atmrobberylocations" if tab=="atm" else rf.r.ALL_TYPES[tab][0]
        for base,label in rf.counters(tab):
            yield ("Robbery totals",tab,base),title+" · "+label,amount(base,q)
        for group, group_label, group_qual, _ in rf.detail_groups(tab):
            for label, specs in rf.detail_counters(tab, group):
                for base, column in specs:
                    value=amount(base,group_qual)
                    if value is not UNVERIFIED:
                        yield ("Robbery details",tab,group,base),f"{group_label} · {label} · {column}",value
        if tab in rf.r.MONTAGE:
            key,name=rf.r.MONTAGE[tab]
            yield ("Robbery counts",key),title+" · "+name+" · Story event",amount("robbed",key)
            visits = amount("numvisits",key)
            if visits is not UNVERIFIED:
                yield ("Robbery counts",key,"visits"),title+" · "+name+" · Story event · Visits",visits
    for key,tab,name,_,_ in rf.r.LOCATIONS:
        if tab in rf.PAGES:
            label=" · ".join(filter(None,[rf.PAGES[tab][0],name,rf.DETAILS[key]]))
            yield ("Robbery counts",key),label,amount("robbed",key)
            visits = amount("numvisits",key)
            if visits is not UNVERIFIED:
                yield ("Robbery counts",key,"visits"),label+" · Visits",visits
    for key, name, category in rf.EXTRA_BRANCHES:
        label = f"Extra branches · {name} · {category}"
        count = amount("robbed", key)
        visits = amount("numvisits", key)
        if count is not UNVERIFIED:
            yield ("Robbery counts", key), label + " · Robberies", count
        if visits is not UNVERIFIED:
            yield ("Robbery counts", key, "visits"), label + " · Visits", visits


def robbery_flags(save):
    rf=robbery_fields
    location_data=rf.location_flags(save)
    flags=location_data[2] if location_data is not None else None
    for key,tab,name,_,_ in rf.r.LOCATIONS:
        if tab not in rf.PAGES:
            continue
        label=" · ".join(filter(None,[rf.PAGES[tab][0],name,rf.DETAILS[key]]))
        value=UNVERIFIED if flags is None else "No location flag"
        if flags is not None and key in flags:
            bits=flags[key][2]
            selected=[title for title,mask in rf.BITS.items()
                      if (mask!=rf.r.VAULT or tab in rf.r.BANK_TYPES) and bits&mask]
            value=", ".join(selected) or "No listed flags set"
        yield ("Robbery flags",key),label,value


def location_counters(save, gang_targets=None):
    """Keep location flags, gang summaries and stunt summaries independent."""
    stats=fl.Stats(save.text(fl.STATS))
    repeated=category_views.duplicate_stat_keys(stats)
    def checked(base,q,owner,kind):
        key=(fl.h(base),fl.h(q) if q else 0,fl.h(owner))
        row=stats.row(base,q,owner)
        if not row or row["type"]!=kind or key in repeated:
            return UNVERIFIED
        value=row["value"]
        return ("Yes" if value else "No") if kind=="bool" else str(value)
    for kind,(label,_) in menu_counts.STUNTS.items():
        q=menu_counts.STUNT_KEYS[kind]
        for name,base,dtype in menu_counts.STUNT_ALL:
            title="Completed" if base=="uniquestuntscompleted" else name
            yield ("Stunt counters",q,base,kind),label+" · "+title,checked(base,q,"story000",dtype)
        if kind=="jumps":
            base="stuntjumpchallengescompleted"
            yield ("Stunt counters",q,base,kind),label+" · Challenges",checked(base,q,"story000","int16")
        if q in menu_counts.savedit.STUNT_COUNTIES:
            prefix,counties=menu_counts.savedit.STUNT_COUNTIES[q]
            for county,cap in counties.items():
                qualifier=prefix+county+"countylocations"
                for base,title in (("uniquestuntscompleted","Completed"),("stuntjumpchallengescompleted","Challenges")):
                    if kind!="jumps" and title=="Challenges":
                        continue
                    place=menu_counts.STUNT_COUNTY_NAMES[county]
                    yield ("Stunt counters",qualifier,base,kind,cap),label+" · "+place+" · "+title,checked(base,qualifier,"story000","int16")
    for name,base,dtype in menu_counts.STUNT_ALL:
        yield ("Stunt counters","totalstunts",base,"jumps"),"All stunts · "+name,checked(base,"totalstunts","story000",dtype)
    labels=gang_fields.HEADER_LABELS
    group_names={k:name for k,_,name,_ in gangs.GANGS}
    root=fl.payload(stats.txt,fl.STATS)
    unique=sum(e[0]==fl.STATS for e in save.ents)==1
    if gang_targets is not None:
        for tab,q in gang_fields.QUAL.items():
            for key,label in labels.items():
                item=gang_fields.header_field(stats,repeated,root,unique,tab,key,label)
                if item.get("path"):
                    gang_targets[q,gang_fields.GANG_TOTAL_BASES[key]]=(tab,item["path"])
        for key, label in labels.items():
            item = gang_fields.partner_field(stats, repeated, root, unique, key, label)
            if item.get("path"):
                gang_targets[gang_fields.PARTNER_OWNER, key] = (next(iter(gang_fields.QUAL)), item["path"])
    for key, base in gangs.PER_GANG:
        saved = gang_fields.verified_total(stats, repeated, base, gangs.ALL, owner=gang_fields.PARTNER_OWNER)
        value = str(saved["value"]) if saved and saved["owner"] not in (0, 1, 2) else UNVERIFIED
        yield ("Gang partner counters", gang_fields.PARTNER_OWNER, key), gang_fields.PARTNER_LABEL + " · " + labels[key], value
    for q,title in [(gangs.ALL,"All gangs")]+[(q,name) for _,q,name,_ in gangs.GANGS]:
        for key,base in gangs.PER_GANG:
            if key in labels and (q!=gangs.ALL or key=="cleared"):
                yield ("Gang counters",q,base),title+" · "+labels[key],checked(base,q,gangs.STORY,"int32")
    for key, base in gangs.PER_GANG:
        if key in labels and key!="cleared":
            saved=gang_fields.verified_total(stats,repeated,base,gangs.ALL) if unique else None
            yield ("Additional gang records",f"/gang/all/{key}"),"All gangs · "+labels[key],str(saved["value"]) if saved else UNVERIFIED
    owner=int(gang_fields.STILT_ID,16)
    title=gang_fields.STILT_LABEL
    for key,(base,kind,label) in gang_fields.STILT_SCALARS.items():
        saved=gang_fields.verified_total(stats,repeated,base,0,kind,owner=owner) if unique else None
        value=checked(base,0,owner,kind) if saved else UNVERIFIED
        yield ("Additional gang records",f"/gang/{gang_fields.STILT_ID}/{key}"),title+" · "+label,value
    for slot in range(1,len(gang_fields.SLOT_KEYS)+1):
        pair=gang_fields.slot_pair(stats,repeated,owner,slot) if unique else None
        caption=f"{title} · Slot {slot}"
        path=f"/gang/{gang_fields.STILT_ID}/slot/{slot}"
        yield ("Additional gang records",path+"/item"),caption+" · Item key",str(pair[0]["value"]) if pair else UNVERIFIED
        yield ("Additional gang records",path+"/taken"),caption+" · Taken",("Yes" if pair[1]["value"] else "No") if pair else UNVERIFIED
    for name,gang,_,_,_ in gangs.LOCATIONS:
        if not gang:
            continue
        owner=gangs._owner(name)
        if fl.hexid(owner)==gang_fields.STILT_ID:
            continue
        label=gangs._MAP[owner][1] if owner in gangs._MAP else gangs._NOT[owner][0]
        title=group_names[gang]+" · "+label
        for base,key,dtype in (("ganglocationdiscovered","discovered","bool"),("ganglocationcleared","cleared","bool"),
                               ("successfulhits","hits","int32"),("uniqueitemsfound","itemsFound","int32")):
            site_labels={"discovered":"Discovered","cleared":"Cleared","hits":"Hits","itemsFound":"Key loot found"}
            yield ("Hideouts",owner,base),title+" · "+site_labels[key],checked(base,0,owner,dtype)
        for slot in range(1,5):
            pair=gang_fields.slot_pair(stats,repeated,owner,slot)
            identity=("Loot slots",gang,owner,slot)
            caption=f"{title} · Slot {slot}"
            if not pair:
                yield identity,caption,UNVERIFIED
                continue
            item,flag=pair
            yield identity,caption,(item["value"],flag["value"])


def describe_slot(owner,slot,pair):
    key,taken=pair
    name,inferred=gang_fields.loot_name(owner,key,slot) if key else ("Empty",False)
    if inferred:
        name+=" (inferred)"
    if key or taken:
        name+=" · "+("Taken" if taken else "Not taken")
    return name


def shooting(save):
    act=category_views.activities2
    stats=fl.Stats(save.text(fl.STATS))
    repeated=category_views.duplicate_stat_keys(stats)
    courses=act._read_shootingranges(stats)["items"]
    display=range_access.medal_labels(courses)
    def valid(base,q,owner,kind):
        row=stats.row(base,q,owner)
        key=(fl.h(base),fl.h(q) if q else 0,fl.h(owner))
        return row and row["type"]==kind and key not in repeated
    for c in courses:
        owner,tier=c["range"],c["tier"]
        title=" · ".join((c["venue"].title(),c["rangeLabel"],tier.title()))
        for base,label,kind in (("highestmedal","Medal","u8"),("bestscore","Best score","int32"),
                                ("timescompleted","Completions","u32"),("unlocked","Access","bool")):
            key=("Shooting courses",owner,tier,base)
            if not valid(base,tier,owner,kind):
                yield key,title+" · "+label,UNVERIFIED
                continue
            value=stats.value(base,tier,owner)
            if base=="highestmedal":
                if type(value) is not int or value not in range(len(act.MEDALS)):
                    yield key,title+" · "+label,UNVERIFIED
                    continue
                value=act.MEDALS[value].title()
            elif kind=="bool":
                value="Open" if value else "Locked"
            elif base=="bestscore" and (c["venue"]=="griffin" or owner=="rodgersmarketrange"):
                label="Time remaining" if owner=="griffinvillarange" else "Best time"
                value=f"{value} ms"
            yield key,title+" · "+label,str(value)
    # Enumerate counter identities without deriving any saved value from the medals.
    for site, venue in act.VENUES:
        for group, name, q, owner, entries in range_counters.specs(site):
            for entry in entries:
                label, base, kind = entry
                key = (base, q, owner)
                medal = entry in range_counters.MEDALS
                title = display(*key) if medal else f"{name} · {label}"
                value = UNVERIFIED
                if valid(*key, kind):
                    raw = stats.value(*key)
                    if kind == "bool" and type(raw) is bool:
                        value = "Open" if raw else "Locked"
                    elif kind == "u32" and type(raw) is int and 0 <= raw <= 4294967295:
                        value = str(raw)
                yield ("Range medal counters" if medal else "Range access counters", *key), title, value


def arcade_controls(save):
    import arcade_fields as af
    for v in af.survivor_fields(save)+af.world_fields(save)+af.cabinet_scores(save):
        path=v["path"]
        if "expected" in v:
            # Position can differ across files. The cabinet ID identifies the score.
            parts=path.split("/")
            parts[5]=v["expected"][0]
            key="/".join(parts)
            label=v["label"]
        else:
            key=path
            label=v.get("scriptGroup","Dezombifier")+" · "+v["label"]
        value=v["value"]
        if type(value) is bool:
            value="On" if value else "Off"
        elif v.get("unit")=="ms":
            value=duration(value)
        else:
            value=str(value)
        yield ("Arcade save data",key),label,value,path


def arcade_script(save):
    for key,label,value,_ in arcade_controls(save):
        yield key,label,value


def arcade_access(save):
    flags=progress_fields.arcade_access_fields(save)
    for owner,title in category_views.activities2.ARCADE:
        entry=flags.get(owner)
        value=("Unlocked" if entry["value"] else "Locked") if entry else UNVERIFIED
        yield ("Arcade access",owner),title+" · Access",value


def drone_fees(save):
    fees=progress_fields.drone_fee_fields(save)
    for venue in category_views.DRONE_VENUES:
        owner=venue.lower().replace(" ","")
        entry=fees.get(owner)
        value=("Paid" if entry["value"] else "Unpaid") if entry else UNVERIFIED
        yield ("Drone fees",owner),venue+" · Venue fee",value


def drones(save):
    """Keep per-venue best times separate from each of the three named routes."""
    cv=category_views
    stats=fl.Stats(save.text(fl.STATS))
    repeated=cv.duplicate_stat_keys(stats)
    names={s.lower().replace(" ",""):s for s in cv.DRONE_VENUES}
    for owner in cv.activities2.DRONE_VENUES:
        for route in (0,*cv.activities2.DRONE_ROUTES):
            group="Drone routes" if route else "Drone venues"
            prefix=names[owner]+(" · Route "+route[-1].upper() if route else "")
            for label,base,kind in (cv.DRONE_ROUTE if route else cv.DRONE_SITE):
                row=stats.row(base,route,owner)
                value=UNVERIFIED
                if row and row["type"]==kind and (fl.h(base),fl.h(route) if route else 0,fl.h(owner)) not in repeated:
                    n=row["value"]
                    if kind=="bool" and type(n) is bool:
                        value="Yes" if n else "No"
                    elif type(n) is int:
                        if base=="completionstate":
                            value=cv.DRONE_STATES.get(n,UNVERIFIED)
                        elif base=="besttime":
                            value=duration(n)
                        else:
                            value=str(n)
                yield (group,owner,route,base),prefix+" · "+label,value


def duration(value):
    if value<0:
        return f"{value} ms"
    seconds,ms=divmod(value,1000)
    minutes,seconds=divmod(seconds,60)
    return f"{minutes}:{seconds:02d}.{ms:03d} ({value} ms)"


def racing(save):
    stats=fl.Stats(save.text(fl.STATS))
    repeated=category_views.duplicate_stat_keys(stats)
    def fields(group,name,key,spec):
        for label,base in spec:
            row=stats.row(base,key)
            if (not row or row["type"]!="u32" or type(row["value"]) is not int
                    or (fl.h(base),fl.h(key),fl.h("story000")) in repeated):
                continue
            value=row["value"]
            display=("$"+format(value,",").replace(",",".")) if base=="cashwon" else str(value)
            yield (group,key,base),name+" · "+label,display

    totals=(("Unique races entered","uniqueracesplayed"),("Unique races won","uniqueraceswon"),
            ("Total races entered","racesplayed"),("Races won","raceswon"),
            ("Cash won","cashwon"),("Races lost","raceslost"),("Races completed","racescompleted"))
    for label, base, qualifier in category_views.RACE_HISTORY:
        row = stats.row(base, qualifier)
        key = (fl.h(base), fl.h(qualifier), fl.h(fl.STORY))
        if (row and row["type"] == "u32" and type(row["value"]) is int and key not in repeated
                and 0 <= row["value"] <= fl.savedit.TYPE_RANGE["u32"][1]):
            yield ("Racing history", qualifier, base), label, str(row["value"])
    for key,(title,_) in menu_counts.RACING.items():
        yield from fields("Race venues",title,key,totals+menu_counts.VENUE_EXTRA)
    for n,key in enumerate(category_views.activities2.RACES,1):
        series,index=category_views.RACE_SERIES.get(fl.hexid(key),("Race",n))
        yield from fields("Individual races",f"{series} {index}",key,category_views.RACE_STATS)


def trial_results(save):
    stats=fl.Stats(save.text(fl.STATS))
    repeated=category_views.duplicate_stat_keys(stats)
    act=category_views.activities2
    for q,description in act.RACE_CHALLENGES:
        key=fl.h(q)
        name=category_views.activity_label(category_views.RACE_TRIALS,act._name(q),description)
        row=stats.row("highestmedal",q)
        medal=UNVERIFIED
        if (row and row["type"]=="u8" and type(row["value"]) is int
                and row["value"] in range(len(act.MEDALS))
                and (fl.h("highestmedal"),key,fl.h("story000")) not in repeated):
            medal=act.MEDALS[row["value"]].title()
        yield ("Race challenges",key,"highestmedal"),name+" · Medal",medal
        label,base,value=category_views.trial_best(stats,repeated,q)
        result=UNVERIFIED
        if value is not None:
            if base=="besttime":
                result=duration(value)
            else:
                result=str(value)
        yield ("Race challenges",key,base),name+" · "+label,result
        if key in category_views.TRIAL_HIGHEST_JUMPS:
            jump = category_views.activity_float_value(stats, repeated, "highestjump", q)
            yield ("Race challenges", key, "highestjump"), name + " · Highest jump", str(jump) if jump is not None else UNVERIFIED


def story_progress(save):
    """Compare completion entries by identity without inferring mission availability."""
    records=tasks.records(save)
    counts=Counter(k for k,_ in records)
    kinds=dict(records)
    titles=tasks._titles()
    labels={k:chapter.replace("-"," ").title()+" · "+titles[k]
            for k,chapter in category_views.STORY_CHAPTER.items()}
    repeated=Counter(labels.values())
    ordinal=Counter()
    for key,label in labels.items():
        ordinal[label]+=1
        suffix=f" (record {ordinal[label]} of {repeated[label]})" if repeated[label]>1 else ""
        state="No completion record" if key not in counts else (
            "Recorded" if counts[key]==1 and type(kinds[key]) is int and kinds[key]==1 else UNVERIFIED)
        yield ("Story records",key),label+suffix,state


def optional_progress(save):
    recs,ambient,discovery=side._docs(save)
    def indexed(rows,identity,field):
        values={}
        for row in rows:
            key=side._id(row[identity])
            if key in side.SMD.TASKS:
                value=row.get(field)
                values[key]=value if key not in values and type(value) is int else UNVERIFIED
        return values
    done=indexed(recs,side.K_ID,side.K_TYPE)
    objectives=indexed(ambient.get(side.K_AO,[]),side.K_AO_ID,side.K_AO_STATE)
    pins=indexed(discovery.get(side.K_FLAGSTATE,[]),side.K_NAME,side.K_STATEFLAGS)
    titles=tasks._titles()
    names={}
    for n,(key,info) in enumerate(side.SMD.TASKS.items(),1):
        kind="objective" if info["objective"] else "mission"
        title=category_views.clean(info["title"] or titles.get(key),f"Unnamed {kind} {n}")
        names[key]=f"Chapter {info['chapter']} · {title}"
    repeated=Counter(names.values())
    ordinal=Counter()
    for key,label in names.items():
        ordinal[label]+=1
        suffix=f" (record {ordinal[label]} of {repeated[label]})" if repeated[label]>1 else ""
        value=UNVERIFIED
        if all(table.get(key) is not UNVERIFIED for table in (done,objectives,pins)):
            state,reason=side._state(key,side.SMD.TASKS[key],done,objectives,pins)
            if reason=="objective_state":
                value=f"Unknown objective state ({objectives[key]})"
            elif state=="not_offered":
                value="No objective record" if side.SMD.TASKS[key]["objective"] else "No offer recorded"
            elif state!="refused":
                value="Done (story and optional)" if done.get(key)==3 else state.replace("_"," ").capitalize()
        yield ("Optional tasks",key),label+suffix,value


def completion_counters(save):
    # Checklist credit is stored independently of individual flags and side counters.
    a=category_views.activities2
    yield from named_stats(save,"Completion counters",(
        ("totalprogressmade",a.ARCADE_ANY,"float","Games · Completion credit"),
        ("totalprogressmade",category_views.hoops.ALL,"float","Basketball · Completion credit"),
        ("totalprogressmade","pool","float","Pool · Completion credit"),
        ("totalprogressmade","golfcoursescompleted","float","Mini golf · Completion credit"),
        ("golfcoursescompleted",0,"int32","Mini golf · Course counter"),
        ("numgoldmedals","racechallenges","int32","Race challenges · Gold medals"),
        ("totalprogressmade","racechallenges","float","Race challenges · Completion credit"),
        ("totalprogressmade","shootingrangegoldmedals","float","Shooting ranges · Completion credit"),
        ("uniqueraceswon",0,"u32","Racing · Unique wins"),
        ("totalprogressmade","uniqueraceswon","float","Racing · Completion credit"),
        ("droneracesfound",0,"u8","Drones · Venues found"),
        ("droneracesroutescompleted",0,"int32","Drones · Routes completed"),
        ("totalprogressmade","droneracesroutescompleted","float","Drones · Completion credit"),
        ("totalprogressmade","bankrobbery","float","Bank jobs · Completion credit"),
        ("totalprogressmade","paydayloanrobbery","float","Payday loans · Completion credit"),
        ("totalprogressmade","smashngrabsrobbery","float","Smash and grabs · Completion credit"),
        ("totalprogressmade","holdupsrobbery","float","Stick ups · Completion credit"),
        ("totalprogressmade","bankvaultrobbed","float","Vaults · Completion credit"),
        ("totalprogressmade",0,"float","Overall game completion")))


def race_rewards(save):
    for mode,(_,_,name,*_) in progress_fields.RACE_REWARDS.items():
        state=progress_fields.reward_state(save,mode)
        # A missing or unfamiliar flag only invalidates its own comparison.
        yield ("Race rewards",mode),name,progress_fields.reward_choices(mode,state).get(state,UNVERIFIED)


def vinyl_flags(save):
    for row in progress_fields.vinyl_rows(save):
        flag=next((v for v in row["values"] if v.get("mode")=="vinyl"),None)
        if flag:
            status="Flag on" if flag["value"] else "Flag off"
            yield ("Vinyl flags",flag["path"]),row["label"],status+" · "+row["values"][0]["value"]


def cheat_unlocks(save):
    # Keep all 62 stored flags, including Super Jump outside the normal menu.
    ch=progress_fields.ch
    records,lists=ch._unlock_lists(save)
    extras={f["cheatExtra"]:f for f in cheat_extras.controls(save,records,lists)}
    for key,(name,_,_,_) in ch.BY_UNLOCK.items():
        if key == cheat_extras.SUPER_JUMP:
            field=extras.get("super-jump")
            value=("Unlocked" if field["value"] else "Locked") if field else UNVERIFIED
        else:
            value={0:"Locked",2:"Unlocked"}.get(records[key][2],UNVERIFIED)
        yield ("Cheat unlocks",key),name,value


def cheat_access(save):
    context=category_views.cheat_context(save)
    chapter=context["chapter"]
    flag=context["access"]
    yield ("Cheat access","chapter"),"Current chapter",str(chapter) if chapter is not None else UNVERIFIED
    yield ("Cheat access","shared"),"Shared access flag",UNVERIFIED if flag is None else ("On" if flag else "Off")


def cheat_trackers(save):
    ch=progress_fields.ch
    records=ch._cheat_records(save.text(ch.SEC))
    for name,_,tracker,_ in ch.BY_UNLOCK.values():
        yield ("Cheat trackers",tracker),name,"Complete" if records[tracker]["done"] else "Incomplete"


def cheat_menu_targets(save):
    """Point to verified menu controls, including read-only tracker navigation."""
    ch = progress_fields.ch
    targets = {}
    for field in cheat_extras.controls(save):
        key = ("Cheat unlocks", cheat_extras.SUPER_JUMP) if field["cheatExtra"] == "super-jump" else ("Cheat access", "shared")
        targets[key] = dict(area="cheats", tab="player", target=field["path"], control=cheat_extras.MODE)
    if sum(entry[0] == ch.SEC for entry in save.ents) != 1:
        return targets
    rows = ch.read_cheats(save.orig)["cheats"]
    unlock_counts = Counter(row["id"] for row in rows)
    tracker_counts = Counter(row["tracker"] for row in rows)
    for row in rows:
        if row["name"] == "Super Jump" or unlock_counts[row["id"]] != 1:
            continue
        target = dict(area="cheats", tab=category_views.cheat_group(row), target=f"/cheat/{row['id']}")
        targets["Cheat unlocks", int(row["id"], 16)] = dict(target, control="cheat")
        if tracker_counts[row["tracker"]] == 1:
            targets["Cheat trackers", int(row["tracker"], 16)] = dict(
                target, control="cheat_tracker", navigationOnly=True)
    return targets


def garage_index(snapshot):
    """A garage position survives a replacement even if the car GUID changes."""
    if snapshot.get("problem"):
        raise ValueError("Unreadable garage")
    locations,slots,cars={},{},{}
    for car in snapshot["cars"]:
        sid=car["spot"]
        if not sid:
            continue
        cars.setdefault(sid,[]).append(car)
    for place in snapshot["locations"]:
        pid=place["propertyId"]
        if pid in locations:
            raise ValueError("Duplicate property")
        locations[pid]=place
        for space in place["spaces"]:
            sid=space["id"]
            if sid in slots:
                raise ValueError("Duplicate garage position")
            label=place["label"]+(" · Outdoor " if space["outdoor"] else " · Slot ")+str(space["number"])
            linked=cars.pop(sid,[])
            if len(linked)>1 or (linked and space["free"]):
                status=f"Conflicting slot · {len(linked)} linked"
            elif linked:
                status=None
            else:
                status="Empty" if space["free"] else "Reserved · no linked vehicle"
            slots[sid]=(pid,label,None if status else linked[0],status)
    if any(c["where"]!="exclusive" for vehicles in cars.values() for c in vehicles):
        raise ValueError("Unmatched vehicle position")
    return locations,slots


def garage_changes(before,after,issues=None):
    old,left=garage_index(before)
    new,right=garage_index(after)
    def selected_parts(snapshot):
        controls={}
        for path,spec in snapshot["controls"].items():
            guid,_,part=path.partition("/")
            if not (part.startswith(("mod/","color/")) or part in ("tireSet","protection")):
                continue
            options=spec.get("options")
            if not isinstance(options,dict):
                continue
            value=spec["value"]
            selection=garage_fields.readable(options.get(value),"Unidentified option")
            controls.setdefault(guid,{})[part]=(spec["label"],value,selection)
        return controls
    before_parts,after_parts=map(selected_parts,(before,after))
    unique=Counter(c.get("guid") for c in after["cars"])
    def diff(group,label,a,b,car=None,field=None):
        if a!=b:
            row=dict(group=group,label=label,before=a,after=b)
            if car and car.get("guid") and unique[car["guid"]]==1:
                path=car["guid"]+"/"+field if field else None
                row["target"]=path if path in after["controls"] else car["guid"]
            yield row
    def occupancy(slot):
        if slot is None:
            return "No slot record"
        car=slot[2]
        if car is None:
            return slot[3]
        return " · ".join(filter(None,["Exclusive" if car["where"]=="exclusive" else None,car["name"],car["variant"]]))

    def unparked(snapshot):
        return Counter(("Personal storage" if c["where"]=="storage" else "Exclusive vehicles",
                        " · ".join(filter(None,[(c["owner"] or "Unknown owner").title(),c["name"],c["variant"]])))
                       for c in snapshot["cars"] if c["where"] in ("storage","exclusive"))
    first,second=unparked(before),unparked(after)
    for key in sorted(first.keys()|second.keys()):
        yield from diff(*key,str(first[key]),str(second[key]))
    def details(label,first_car,last_car,*,named=False):
        vehicle_label=label if named else label+" · "+first_car["name"]
        if first_car["model"]==last_car["model"]:
            prior=before_parts.get(first_car["guid"],{})
            current=after_parts.get(last_car["guid"],{})
            for key in sorted(prior.keys()&current.keys()):
                title,previous,first_name=prior[key]
                other,target,last_name=current[key]
                if title!=other or previous==target:
                    continue
                if first_name==last_name:
                    last_name+=" (different option)"
                yield from diff("Vehicle parts",vehicle_label+" · "+title,first_name,last_name,last_car,key)
        for field,title in (("owner","Owner"),("tracker","Tracker type"),("active","Active vehicle"),("plate","Custom plate"),
                            ("registrationItem","Registration item"),("finish","Paint finish"),
                            ("presetName","Preset"),("parts","Installed part types")):
            def describe(car):
                value=car[field]
                if type(value) is bool:
                    return "Yes" if value else "No"
                if field=="parts":
                    return ", ".join(sorted(value)) or "None listed"
                if field=="plate":
                    if value=="        ":
                        return "Blank plate"
                    return "None recorded" if not value else value.replace(" ","·")
                return str(value) if value else ("None" if field=="tracker" else "Unknown")
            yield from diff("Garage details",label+" · "+title,describe(first_car),describe(last_car),last_car,field)
    def unique_by_slot(snapshot):
        groups={}
        totals=Counter(c["spot"] for c in snapshot["cars"])
        counts=Counter(c.get("guid") for c in snapshot["cars"])
        for c in snapshot["cars"]:
            if c.get("spot") and c.get("guid") and counts[c["guid"]]==1:
                groups.setdefault(c["spot"],{})[c["guid"]]=c
        return groups,totals
    (left_cars,left_counts),(right_cars,right_counts)=map(unique_by_slot,(before,after))
    for pid in old.keys() & new.keys():
        if old[pid]["label"]!=new[pid]["label"]:
            continue
        yield from diff("Garages",old[pid]["label"],*("Owned" if p[pid]["owned"] else "Unowned" for p in (old,new)))
    for sid in sorted(left.keys()|right.keys()):
        a,b=left.get(sid),right.get(sid)
        pid,label,_,_=a or b
        conflict=any(s and s[3] and s[3].startswith("Conflicting") for s in (a,b))
        if pid not in old or pid not in new or (a and b and a[:2]!=b[:2]):
            if issues is not None and conflict:
                issues.append(label+" · conflicting links with no comparable garage position.")
            continue
        # A change in the number of links does not identify a surviving car as the cause.
        yield from diff("Garage slots",label,occupancy(a),occupancy(b),b[2] if b and not conflict else None)
        if conflict:
            prior,current=left_cars.get(sid,{}),right_cars.get(sid,{})
            matched=sorted(guid for guid in prior.keys() & current.keys()
                           if prior[guid].get("model") and prior[guid]["model"]==current[guid].get("model"))
            if issues is not None:
                n=len(matched)
                warning=f"{label} · conflicting links. {n} matched by identity and model."
                if left_counts[sid]!=n or right_counts[sid]!=n:
                    warning+=f" Unmatched here · {left_counts[sid]-n} before, {right_counts[sid]-n} after. No ownership change inferred."
                issues.append(warning)
            models=Counter(prior[g]["model"] for g in matched)
            for guid in matched:
                x,y=prior[guid],current[guid]
                vehicle=label+" · "+x["name"]
                if models[x["model"]]>1:
                    vehicle+=" · Match "+str(matched.index(guid)+1)
                yield from details(vehicle,x,y,named=True)
            continue
        if not a or not b or not a[2] or not b[2]:
            continue
        yield from details(label,a[2],b[2])


def character_values(data):
    """Compare stored numeric controls. Action codes do not describe saved state."""
    for row in character_fields.rows(data, include_wallet=False):
        for field in row["values"]:
            path=field.get("path")
            key=path.rsplit("/",1)[1] if path else field.get("unavailableKey")
            if not key or key in ("armour","repair","vest"):
                continue
            label=field["label"]+" · "+row["label"]
            if not path:
                reading = "No vest" if key == "vestArmour" and field.get("vestAbsent") else UNVERIFIED
                yield ("Character",f"/character/{field['label'].lower()}/{key}"),label,reading
                continue
            value=field["value"]
            if type(value) is int or (type(value) is float and math.isfinite(value)):
                value=str(int(value)) if int(value)==value else str(value)
                if path.endswith("/profile") and not field["minimum"]<=field["value"]<=field["maximum"]:
                    value+=" (outside editable range)"
                if key in character_fields.growth.CAPACITY:
                    primary,mirror,points,rank=field["expected"]
                    if not primary==mirror==points==rank:
                        value+=f" · Mirror {mirror} · Points {points} · Rank {rank}"
                    else:
                        value+=" · All four agree"
            else:
                value=UNVERIFIED
            yield ("Character",path),label,value


def training_values(data):
    for (who,key),label,fields in character_fields.training_records(data):
        for field,value in fields.items():
            if field!="Level":
                yield ("Training details",who,key,field),label+" · "+field,str(value)


def wallet_values(data):
    for owner,amount,limit,_,_ in character_fields.wallets(data):
        if limit is not None:
            yield ("Wallet",owner),owner.title()+" · Cash on hand",amount
    for row in character_fields.account_rows(data):
        for field in row["values"]:
            if field.get("path") and not field.get("readOnly"):
                yield ("Wallet", "shared", field["accountKind"]), row["label"], int(field["value"])
    for row in character_fields.wallet_counter_rows(data):
        for field in row["values"]:
            if field.get("path") and not field.get("readOnly"):
                yield ("Wallet counters", field["path"]), field["label"]+" · "+row["label"], int(field["value"])


def base_weapons(data):
    guns=variant_fields.guns
    _,invs=guns._inventories(fl.Save(data).text(guns.SEC))
    entries,=[g["entries"] for g in compendium.read(data)["types"] if g["group"]=="weapons"]
    for who,index in guns.NTH.items():
        counts=variant_fields.base_counts(invs[index],who)
        for entry in entries:
            name=entry["name"] or ""
            label=variant_fields.base_name(entry)
            if not name.startswith("weaponspec_") or not label:
                continue
            key=int(entry["id"],16)
            n=counts[key]
            detail=variant_fields.base_detail(name)
            title=" · ".join(filter(None,[who.title(),label,detail]))
            yield ("Base weapons",who,key,variant_fields.weapon_tab(name)),title,f"{n} entries" if n!=1 else "1 entry"


def weapon_variants(data):
    weapons,=[g["entries"] for g in compendium.read(data)["types"] if g["group"]=="weapons"]
    fields=variant_fields.fields(data)
    for row in weapons:
        if not (row["name"] or "").startswith("weaponkit_") or not row["label"]:
            continue
        key=int(row["id"],16)
        if key not in variant_fields.CATALOG:
            continue
        for owner in ("lucia","jason"):
            field=fields.get(f"/variant_owner/{owner}/{key:08x}")
            owned=variant_fields.ownership(field)
            label=owner.title()+" · "+row["label"]
            if owned is not None:
                copies=len(field.get("copyParents",[]))
                state=f"Owned × {copies}" if copies>1 else ("Owned" if owned else "Not owned")
                yield ("Weapon variants",owner,key),label,state


def range_history(save):
    rr=range_awards.rr
    _,inventories=rr.guns._inventories(save.text(rr.money.SEC_INV))
    history=range_awards.award_history(inventories)
    for award,title,_,_ in rr.REWARDS:
        for owner in ("lucia","jason"):
            label=owner.title()+" · "+(title or "Unnamed tattoo pair")
            value="Recorded" if owner in history[award] else "Not recorded"
            yield ("Range award history",owner,award),label,value


def range_flags(save):
    rr=range_awards.rr
    states={key:state for _,keys,values in rr._blocks(save).values()
            for key,state in zip(keys,values,strict=True)}
    for award,title,_,keys in rr.REWARDS:
        known=[states[k] for k in keys if k in states]
        enabled=sum(v & rr.FLAGS == rr.FLAGS for v in known)
        status=f"{enabled} of {len(keys)} enabled"
        if len(known)<len(keys):
            status+=f" · {len(keys)-len(known)} missing"
        yield ("Range award flags",award),title or "Unnamed tattoo pair",status


def history_changes(editor,left,right,before,after,issues):
    import mission_totals
    """Pair typed counters by identity. Only the working copy supplies UI paths."""
    import animal_history
    import bottle_records
    import combat_history, consumption_records, driving_records, favorite_records, money_history, shop_records, travel_history, wanted_history, weapon_records
    def weapons(view,raw):
        fields=category_views.StatFields(view)
        duplicates=category_views.duplicate_stat_keys(fields.stats)
        entries,=[g["entries"] for g in compendium.read(raw)["types"] if g["group"]=="weapons"]
        for entry in entries:
            name=entry["name"] or ""
            if not name.startswith("weaponspec_"):
                continue
            label=variant_fields.base_name(entry)
            tab=variant_fields.weapon_tab(name)
            if not label or tab not in ("guns","melee","explosives"):
                continue
            q=int(entry["id"],16)
            if q in weapon_records.EXTRA:
                continue
            controls=list(weapon_records.extra(fields,duplicates,q))
            for title,base,kind in (("Kills","kills","int32"),("Held time","heldduration","int64"),
                                    ("Shots","shots","int32"),("Hits","hitspeds","int32")):
                if not fields.stats.row(base,q,fl.STORY):
                    continue
                v=category_views.game_stat(fields,fl.STORY,duplicates,title,base,kind,q)
                # Inline weapon fields use the editor's standard numeric controls.
                v["mode"]=""
                if base=="heldduration":
                    v["unit"]="ms"
                controls.append(v)
            yield dict(label=label,description=variant_fields.base_detail(name),tab=tab,
                       values=controls)
        yield from weapon_records.extra_rows(view)

    def gear(view,raw):
        fields=category_views.StatFields(view)
        return weapon_records.gear_rows(fields,category_views.duplicate_stat_keys(fields.stats))

    def gym(view,raw):
        if sum(entry[0] == fl.STATS for entry in view._save.ents) != 1:
            return []
        fields=category_views.StatFields(view)
        repeated=category_views.duplicate_stat_keys(fields.stats)
        return (category_views.gym_activity_rows(fields,repeated) + category_views.gym_exercise_rows(fields,repeated)
                + category_views.gym_exercise_rows(fields,repeated,times=True))

    def money(view,raw):
        for row in money_history.rows(view):
            yield dict(row, values=[field for field in row["values"] if not field.get("readOnly")])

    def travel(view,raw):
        # Purchase counts also appear in Travel. Compare them once, in Money history.
        for row in travel_history.rows(view):
            yield dict(row, values=[v for v in row["values"] if not v.get("purchaseCount")])

    def stunt_performance(view,raw):
        fields = category_views.StatFields(view)
        duplicates = category_views.duplicate_stat_keys(fields.stats)
        for choice in category_views.STUNT_PERFORMANCE:
            for field in category_views.stunt_performance(fields, duplicates, choice):
                label = menu_counts.STUNTS[choice][0] if choice == "jumps" else "All stunts"
                yield dict(label=label, values=[field])

    def equipment(view,raw):
        for row in category_views.equipment_rows(view)+category_views.equipment_usage_rows(view):
            for value in row["values"]:
                if value.get("equipmentUsage"):
                    yield dict(label=row["label"],values=[value])

    def consumption(view,raw):
        yield from consumption_records.rows(view)
        yield from consumption_records.history_rows(view)

    def studied(view,raw):
        for item in studied_fields.all_fields(view):
            yield dict(label=item["studiedDomain"].title(),values=[item],tab=item["studiedTab"])

    def story_replays(view, raw):
        for tab in (*category_views.STORY_ORDER, "unassigned"):
            for record in category_views.story_rows(view, raw, tab):
                for item in record["values"]:
                    if item.get("storyResult"):
                        yield dict(label=item["recordName"], values=[item], tab=tab)

    def index(save,raw,reader):
        view=copy.copy(editor)
        view._save=save
        records={}
        skipped=False
        for row in reader(view,raw):
            for v in row["values"]+row.get("weaponHistory",[]):
                if not v.get("expected") or not v.get("path") or v.get("readOnly"):
                    if row.get("description")!="Mission · protected":
                        skipped=True
                    continue
                base,q,owner,kind,_=v["expected"]
                if v.get("mode") == "shop_stat" and q in robbery_fields.EXTRA_BRANCH_KEYS:
                    continue  # These aliases are indexed with the Robbery counts.
                key=(base,q,owner,kind)
                if key in records:
                    records[key]=None
                    skipped=True
                    continue
                label=" · ".join(filter(None,[row["label"],row.get("description"),v["label"]]))
                n=v["value"]
                if kind=="bool":
                    value="Yes" if n else "No"
                elif v.get("unit")=="ms":
                    value=duration(int(n))
                elif ((v.get("mode")=="money_stat" and not v.get("purchaseCount"))
                      or (v.get("animalHistory") and v.get("unit") == "money")):
                    value="$"+format(int(n),",").replace(",",".")
                elif v.get("animalHistory") and v.get("unit") == "kg":
                    value=f"{n} kg"
                elif (v.get("mode") == "travel_stat" or v.get("activityPerformance")) and v.get("unit") == "m":
                    value=f"{n} m"
                else:
                    value=str(n)+("%" if v.get("unit")=="percent" else "")
                location = dict(area=v["studiedDomain"], choice=v.get("studiedChoice")) if v.get("studiedDomain") else {}
                if v.get("weaponExtra"):
                    location.update(area=v["weaponExtraArea"], weaponExtra=True, recordName=v["recordName"])
                if v.get("consumptionHistory"):
                    location.update(area="stats", consumptionHistory=True, recordName=v["recordName"])
                if v.get("storyResult"):
                    location.update(area="story-recap", storyTitle=v["storyTitle"], storyResult=v["storyResult"])
                if v.get("mode") == favorite_records.MODE:
                    location.update(area="stats", favoriteCategory=v["favoriteCategory"],
                                    favoriteOwner=v["favoriteOwner"], favoriteField=v["favoriteField"],
                                    recordName=v["recordName"], favoriteName=row["favoriteName"])
                records[key]=(label,value,v["path"],v["mode"],row.get("tab"),location)
        return records,skipped

    for group,reader in (("Discovery counters",studied),
                         ("Consumption",consumption),
                         ("Shops & venues",lambda view,_:shop_records.rows(view)),
                         ("Money history",money),
                         ("Travel",travel),
                         ("Equipment usage",equipment),
                         ("Combat",lambda view,_:combat_history.rows(view)),
                         ("Mission totals",lambda view,_:mission_totals.rows(view)),
                         ("Wanted history",lambda view,_:wanted_history.rows(view)),
                         ("Favorites",lambda view,_:favorite_records.rows(view)),
                         ("Driving history",lambda view,_:driving_records.rows(view)),
                         ("Resprays",lambda view,_:driving_records.respray_rows(view)),
                         ("Driving stunts",lambda view,_:driving_records.stunt_rows(view)),
                         ("Weapon-slot cosmetics",lambda view,_:weapon_records.cosmetic_rows(view)),
                         ("Animal history",lambda view,_:animal_history.rows(view, include_references=False)),
                         ("Story replay results",story_replays),
                         ("Stunt performance",stunt_performance),
                         ("Messages in Bottles",lambda view,_:bottle_records.comparison_rows(view)),
                         ("Contact totals",lambda view,_:category_views.contact_totals(view)),
                         ("Gym workouts",gym),("Sports gear",gear),("Weapon history",weapons)):
        try:
            old,missing=index(left,before,reader)
            new,incomplete=index(right,after,reader)
            if missing or incomplete or old.keys()!=new.keys():
                issues.append(group+" · unmatched or ambiguous fields excluded")
            for key,record in new.items():
                previous=old.get(key)
                if not record or not previous or record[1]==previous[1]:
                    continue
                label,value,path,mode,tab,location=record
                change=dict(group=group,label=label,before=previous[1],after=value,target=path,control=mode,**location)
                if mode==favorite_records.MODE:
                    change["previousFavorite"]=previous[-1]["favoriteName"]
                if tab:
                    change["tab"]=tab
                if group == "Driving stunts":
                    change.update(area="vehicles", tab="driving-history")
                elif group == "Weapon-slot cosmetics":
                    change.update(area="weapons", tab="guns")
                elif group == "Animal history":
                    change.update(area="animals", tab="other")
                elif group == "Story replay results" and change["storyResult"] == "bits":
                    mask = int(change["before"]) ^ int(change["after"])
                    change["role"] = f"bit-{(mask & -mask).bit_length() - 1}"
                elif group == "Messages in Bottles":
                    change.update(area="collections", tab=bottle_records.TAB)
                elif group == "Contact totals":
                    change.update(area="contacts")
                elif group == "Stunt performance":
                    change.update(area="activities", tab="stunts", choice="jumps" if key[1] else "base")
                yield change
        except (ValueError,TypeError,KeyError,IndexError,OverflowError,OSError,AttributeError,fl.FeatureError):
            issues.append(group+" · named comparison unavailable")


def compare(editor,before,after):
    left,right=fl.Save(before),fl.Save(after)
    rows=[]
    issues=[]
    if before==after:
        return dict(rows=rows,issues=issues)
    cheat_targets=None
    for section,name,read in (
            (tasks.SEC_COMPLETION,"Story records",story_progress),
            (fl.STATS,"Last mission",last_mission_reference),
            (fl.STATS,"Additional Stats",extra_stats),
            (fl.STATS,"Animal statistics",animal_counters),
            ((tasks.SEC_COMPLETION,tasks.SEC_AMBIENT,side.SEC_DISCOVERY),"Optional tasks",optional_progress),
            (scan_records.coll.SEC,"Collections",collections),
            (scan_records.coll.SEC,"Kenton treasures",kenton_pickups),
            (scan_records.coll.SEC,"Exploration",exploration),
            (fl.STATS,"Collection counters",collection_counts),
            (fl.STATS,"Character earnings",character_sales),
            (scan_records.coll.discovery.SEC,"Street art map",art_discovery),
            (items.SEC,"Card inventory",card_owners),
            (card_world.SECTION,"Card world records",card_world.comparison),
            (fl.STATS,"Activities",lambda s:activities(editor,s)),
            (fl.STATS,"Sports and games",sports_and_games),
            (fl.STATS,"Gym visits",gym_visits),
            ((fl.STATS,fl.INVENTORY),"Gym memberships",gym_documents),
            (fl.STATS,"Card counters",card_counts),
            (fl.STATS,"Robbery counters",robbery_counts),
            ((fl.STATS, challenge_counters.ch.SEC),"Challenge counters",challenge_counts),
            (challenge_counters.ch.SEC,"Challenge scores",saved_challenge_scores),
            (robbery_fields.r.SEC_DISC,"Robbery flags",robbery_flags),
            (fl.STATS,"Gang and stunt totals",location_counters),
            (fl.STATS,"Racing",racing),
            (fl.STATS,"Drones",drones),
            ((0x6df5d2cf,0x7f587594),"Drone fees",drone_fees),
            ((0x6df5d2cf,0x7f587594),"Arcade access",arcade_access),
            (0x8f773abc,"Arcade save data",arcade_script),
            (fl.STATS,"Race challenges",trial_results),
            (fl.STATS,"Completion counters",completion_counters),
            (fl.STATS,"Shooting ranges",shooting),
            (range_awards.rr.money.SEC_INV,"Range award history",range_history),
            (None,"Range award flags",range_flags),
            (variant_fields.guns.SEC,"Base weapons",base_weapons),
            (variant_fields.guns.SEC,"Weapon variants",weapon_variants),
            (None,"Character",character_values),
            (None,"Training details",training_values),
            (None,"Wallet",wallet_values),
            (None,"Race rewards",race_rewards),
            (None,"Vinyl flags",vinyl_flags),
            (None,"Cheat access",cheat_access),
            (progress_fields.ch.SEC,"Cheat trackers",cheat_trackers),
            (None,"Cheat unlocks",cheat_unlocks)):
        try:
            sections=section if isinstance(section,tuple) else (() if section is None else (section,))
            if any(sum(e[0]==sec for e in s.ents)!=1 for sec in sections for s in (left,right)):
                issues.append(name+" · missing or duplicate section")
                continue
            if sections and all(left.text(sec)==right.text(sec) for sec in sections):
                continue
            sets=[]
            unavailable={}
            gang_targets={}
            extra_targets={}
            animal_targets={}
            for s,raw in ((left,before),(right,after)):
                records={}
                source=raw if read in (base_weapons,weapon_variants,wallet_values,card_owners,character_values,training_values,gym_documents) else s
                if read is location_counters and s is right:
                    counters=location_counters(s,gang_targets)
                elif read is extra_stats and s is right:
                    counters=extra_stats(s,extra_targets)
                elif read is animal_counters and s is right:
                    counters=animal_counters(s,animal_targets)
                else:
                    counters=read(source)
                for key,label,value in counters:
                    if key in records:
                        raise ValueError("Duplicate comparison key")
                    if value is UNVERIFIED:
                        unavailable[key]=label
                    records[key]=(label,value)
                sets.append(records)
            old,new=sets
            if read is arcade_script:
                arcade_paths={k:p for k,_,_,p in arcade_controls(right)}
            if read is optional_progress:
                for key,(title,state) in old.items():
                    if key in unavailable or key not in new:
                        continue
                    other=new[key][1]
                    if state.startswith("Unknown objective") or other.startswith("Unknown objective"):
                        issues.append(f"{title} · {state} → {other} · Objective meaning unverified")
            if read is gym_documents:
                import gym_fields
                _,_,membership_issue=gym_fields.inspect_save(after)
            if read is arcade_access:
                access=progress_fields.arcade_access_fields(right)
            if read is drone_fees:
                fees=progress_fields.drone_fee_fields(right)
            if read in (trial_results,shooting,racing,drones,completion_counters,sports_and_games,gym_visits,location_counters):
                # Resolve click targets only against the working copy's own stat table.
                view=copy.copy(editor)
                view._save=right
                trial_fields=category_views.StatFields(view)
                if read is racing:
                    race_items=category_views.activities2._read_races(trial_fields.stats)["items"]
                    groups=category_views.catalog("race-groups-map")["groups"]
                    race_paths={v["path"]:r["editGroup"] for r in category_views.race_records(race_items,groups,trial_fields)
                                for v in r["values"] if v.get("path")}
                if read is shooting:
                    import activities2 as act
                    venues={r:v for v,r,t in act._courses()}
                    medals_verified=range_access.medal_audit(trial_fields.stats) is not None
                    range_targets={tuple(f["expected"][:3]):f for f in range_counters._controls(view)}
            if unavailable:
                first=next(iter(unavailable.values()))
                extra=f" and {len(unavailable)-1} more" if len(unavailable)>1 else ""
                issues.append(f"{name} · unverified fields excluded · {first}{extra}")
            if read is wallet_values and not old and not new:
                # Both saves may legitimately lack a wallet item.
                continue
            if read is weapon_variants and any(
                    sum(k[0]=="Weapon variants" for k in records)<2*len(variant_fields.CATALOG)
                    for records in sets):
                issues.append("Weapon variants · unverified ownership excluded")
            elif read is not saved_challenge_scores and (not old or not new or old.keys()!=new.keys()
                  or (read is card_owners and len(old)!=len(scan_records.coll.CARDS))
                  or (read is kenton_pickups and len(old)!=45)
                  or (read is character_sales and len(old)!=4)
                  or (read is exploration and len(old)!=sum(map(len,progress_fields.EXPLORATION.values())))):
                issues.append(name+" · unmatched records excluded")
            for key,(label,value) in old.items():
                if key in unavailable:
                    continue
                if read is arcade_script and key in new:
                    label=new[key][0]
                if key in new and new[key][0]==label and value!=new[key][1]:
                    change=dict(group=key[0],label=label,before=value,after=new[key][1])
                    if read in (cheat_unlocks,cheat_trackers,cheat_access):
                        if cheat_targets is None:
                            cheat_targets=cheat_menu_targets(right)
                        change.update(cheat_targets.get(key, {}))
                    if read is arcade_script:
                        change.update(target=arcade_paths[key],control="arcade_script")
                    if read is race_rewards:
                        mode=key[1]
                        change.update(target=f"/{mode}/{progress_fields.RACE_REWARDS[mode][0]:08x}",control=mode)
                    if read is gym_visits:
                        change.update(target=trial_fields.get("",key[1],key[2])["path"],control="gymused")
                    if read is gym_documents and not membership_issue and key[1]!="count" and new[key][1]=="Missing":
                        change.update(target=gym_fields.PREFIX+key[1],control="gym_membership")
                    if read is sports_and_games:
                        change.update(target=trial_fields.get("",*key[1:])["path"],control="game_stat")
                    if read is arcade_access:
                        change.update(target=access[key[1]]["path"],control="arcade_access")
                    if read is drone_fees:
                        change.update(target=fees[key[1]]["path"],control="drone_fee")
                    if read is completion_counters and key[1] in ("droneracesfound","droneracesroutescompleted"):
                        change.update(target=trial_fields.get("",key[1],0)["path"],control=key[1])
                    if read is drones:
                        _,owner,route,base=key
                        change.update(target=trial_fields.get("",base,route,owner)["path"],control=base)
                    if read is racing:
                        path=trial_fields.get("",key[2],key[1])["path"]
                        if key[0] == "Racing history":
                            change.update(area="activities", tab="racing", target=path, control="game_stat")
                        if key[0]=="Race venues" or path in race_paths:
                            change.update(target=path,control=key[2],editGroup=race_paths.get(path))
                    if read is trial_results:
                        field=trial_fields.get("",key[2],key[1])
                        change.update(target=field["path"],control=key[2])
                        if key[2] == "highestjump":
                            change.update(area="activities", tab="racing-challenges", control="game_stat")
                    if read is shooting and key[0] in ("Range medal counters","Range access counters"):
                        _,base,q,owner=key
                        field=range_targets.get((fl.h(base),fl.h(q) if q else 0,fl.h(owner)))
                        if field:
                            change.update(target=field["path"],control=range_counters.MODE,venue=field["rangeCounterVenue"])
                    if read is shooting and key[0]=="Shooting courses":
                        _,owner,tier,base=key
                        if base!="highestmedal" or medals_verified:
                            prefix={"highestmedal":"medal","timescompleted":"completed"}.get(base)
                            target=f"/{prefix}/{owner}/{tier}" if prefix else trial_fields.get("",base,tier,owner)["path"]
                            change.update(target=target,control=base,venue=venues[owner],tier=tier,
                                          course=act.RANGE_LABELS[owner[len(venues[owner]):-len("range")]])
                    if key[0] in ("Ahol","1010"):
                        change["target"]=f"/collection/{key[1]:08x}"
                    if key[0] in ("Gang counters", "Gang partner counters") and key[1:] in gang_targets:
                        tab, target = gang_targets[key[1:]]
                        change.update(tab=tab, target=target)
                    if key[0]=="Additional gang records":
                        target=key[1]
                        change.update(area="gangs",tab=gang_fields.STILT_TAB,target=target,control="gang")
                        slot=gang_fields.SLOT_ITEM_PATH.fullmatch(target)
                        if slot:
                            owner,number=slot.groups()
                            for direction in ("before","after"):
                                item=int(change[direction])
                                change[direction]=gang_fields.loot_name(int(owner,16),item,int(number))[0] if item else "Empty"
                            if change["before"]==change["after"]:
                                change["after"]+=" (different item key)"
                    if key[0]=="Stunt counters":
                        change.update(choice=key[3],target=trial_fields.get("",key[2],key[1])["path"])
                        if len(key)==5:
                            change["countyCapacity"]=key[4]
                    if key[0]=="Loot slots":
                        _,tab,owner,slot=key
                        ident=fl.hexid(owner)
                        change["before"]=describe_slot(owner,slot,change["before"])
                        change["after"]=describe_slot(owner,slot,change["after"])
                        if change["before"]==change["after"]:
                            change["after"]+=" (different item key)"
                        if ident!=gang_fields.BONUS or any(
                                loc["id"]==ident and gang_fields.visible(loc) for loc in gangs.read(after)["locations"]):
                            change.update(tab=tab,target=f"/gang/{ident}/slot/{slot}/item")
                    if key[0]=="Animal statistics":
                        tab,ident,base=key[1:]
                        target,mode=animal_targets[tab,ident,base]
                        change.update(area="animals",tab=tab,target=target,control=mode,animalStatId=ident,animalStatBase=base)
                    if key[0]=="Additional Stats":
                        _,area,tab,*identity=key
                        change.update(area=area,tab=tab,target=extra_targets[tuple(identity)],control=additional_stats.MODE)
                        if isinstance(change["before"],tuple):
                            _,before_label=change["before"]
                            _,after_label=change["after"]
                            change.update(before=before_label,after=after_label)
                            if before_label==after_label:
                                change["after"]+=" (reference changed)"
                    if key[0]=="Last mission":
                        _, before_label, _=change["before"]
                        _, after_label, tab=change["after"]
                        change.update(area="story-recap",tab=tab,target=last_mission.PATH,control=last_mission.MODE,
                                      before=before_label,after=after_label)
                        if before_label==after_label:
                            change["after"]+=" (reference changed)"
                    if key[0]=="Challenge scores":
                        change.update(area="challenges",tab=key[1],target=key[2],control=challenge_scores.MODE)
                    if key[0]=="Challenge counters":
                        change.update(tab="combat" if key[1]=="overall" else key[1],target=key[2],control=challenge_counters.MODE)
                    if key[0]=="Additional bank records":
                        _,tab,target=key
                        change.update(area="robberies",tab=tab,target=target,control="robbery")
                        _,owner,_,slot,member=robbery_fields.BANK_RECORD_PATH.fullmatch(target).groups()
                        if member=="item":
                            for direction in ("before","after"):
                                item=int(change[direction])
                                change[direction]=gang_fields.loot_name(int(owner,16),item,int(slot))[0] if item else "Empty"
                            if change["before"]==change["after"]:
                                change["after"]+=" (different item key)"
                    if key[0]=="Robbery totals":
                        change.update(tab=key[1],target=f"/robbery/{key[1]}/{key[2]}")
                    if key[0]=="Robbery history":
                        change.update(tab=robbery_fields.DETAIL_HOME,target=key[1])
                    if key[0]=="Robbery details":
                        change.update(tab=key[1],target=robbery_fields.detail_target(*key[1:]))
                    if key[0]=="Robbery counts":
                        extra = key[1] in robbery_fields.EXTRA_BRANCH_KEYS
                        tab = robbery_fields.DETAIL_HOME if extra else robbery_fields.LOCATION_TABS[key[1]]
                        suffix = "visits" if key[2:] == ("visits",) else "count"
                        change.update(tab=tab,target=f"/robbery/{tab}/{key[1]:08x}/{suffix}")
                        if extra:
                            change.update(area="robberies", control="robbery")
                    if key[0] in ("Cards","Card inventory"):
                        change["target"]=f"/card/{key[1]:08x}"
                    if key[0]=="Card inventory":
                        change["role"]=change["after"][0] or "found"
                        if change["role"]=="both":
                            change["role"]="lucia" if change["before"][0]=="jason" else "jason"
                        for k in ("before","after"):
                            who,count=change[k]
                            change[k]=("Jason × 1 + Lucia × 1" if who=="both" else
                                       f"{who.title()} × {count}" if who else "Neither character")
                    if key[0]=="Weapon variants":
                        change["target"]=f"/variant_owner/{key[1]}/{key[2]:08x}"
                    if key[0]=="Base weapons":
                        change["target"]=f"/base_weapon/{key[1]}/{key[2]:08x}"
                        change["tab"]=key[3]
                    if key[0] in ("Vinyl flags","Character"):
                        change["target"]=key[1]
                    if key[0] in ("Wallet","Wallet counters"):
                        change["target"]=key[1] if key[0]=="Wallet counters" else f"/character/{key[1]}/{key[2] if len(key)==3 else 'cash'}"
                        delta=change["after"]-value
                        for k in ("before","after"):
                            change[k]="$"+format(change[k],",").replace(",",".")
                        change["delta"]=("+" if delta>0 else "−")+"$"+format(abs(delta),",").replace(",",".")
                    rows.append(change)
        except (ValueError,TypeError,KeyError,IndexError,OverflowError,OSError,AttributeError,fl.FeatureError):
            issues.append(name+" · named comparison unavailable")
    g=garage_fields.garage
    try:
        if any(left.text(sec)!=right.text(sec) for sec in (g.SEC_INV,g.SEC_VEH,g.SEC_TRACK)):
            changes=list(garage_changes(garage_fields.snapshot(before),garage_fields.snapshot(after),issues))
            rows.extend(sorted(changes,key=lambda row:(row["label"],row["group"])))
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,OSError,fl.FeatureError):
        issues.append("Garage slots · named comparison unavailable")
    import gun_setups
    try:
        if all(sum(e[0]==fl.INVENTORY for e in s.ents)==1 for s in (left,right)) and left.text(fl.INVENTORY)!=right.text(fl.INVENTORY):
            rows.extend(gun_setups.comparison(before,after,issues))
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,OSError,fl.FeatureError,gun_setups.gg.money.SaveError):
        issues.append("Gun setup · named comparison unavailable")
    if all(sum(e[0]==fl.STATS for e in s.ents)==1 for s in (left,right)) and left.text(fl.STATS)!=right.text(fl.STATS):
        rows.extend(history_changes(editor,left,right,before,after,issues))
    return dict(rows=rows,issues=issues)
