"""Static progression catalogue cross-referenced with the open save."""
from collections import Counter, defaultdict
from functools import lru_cache
import re
import csv
import json
from pathlib import Path

import challenges as ch
import featurelib as fl
import collectibles2 as coll
import tasks

CATALOG = Path(__file__).with_name("progression_catalog.json")


def generate(research, named_research=None):
    """Produce the compact runtime catalogue from reviewed research tables."""
    def rows(name):
        with (research / (name + ".tsv")).open(encoding="utf-8-sig", newline="") as src:
            return list(csv.DictReader(src, delimiter="\t"))
    unlock_rows = rows("unlock-membership")
    garment_ids = {int(r["Unlock ID"], 16) for r in unlock_rows
                   if r["Existing lookup"].startswith("garment_")}
    branches = rows("branch-matrix")
    return {
        "cheats": [[r[k] for k in ("Tracker ID", "Unlock ID", "Simple threshold",
                                    "Stat base", "Stat qualifier", "Stat scope")]
                   for r in rows("progression-analysis")],
        "definitions": [[r[k] for k in ("Group", "Position", "Definition", "Definition lookup",
                                          "Individual award")]
                        for r in rows("challenge-groups")],
        "unlockNames": {r["Unlock ID"]: r["Existing lookup"] for r in unlock_rows},
        "unlocks": [[r["Unlock ID"], r["Existing lookup"].split("_")[0],
                     bool(r["Main item table"]), bool(r["SP award"]), bool(r["Price table keys"])]
                    for r in unlock_rows],
        "garmentAwards": garment_awards(research, garment_ids),
        "garmentAwardSets": garment_award_sets(research, garment_ids),
        "collections": [[r[k] for k in ("Definition", "Lookup", "Category", "Category lookup",
                                         "Group IDs", "Card inventory ID")]
                        for r in rows("collection-membership")],
        "branches": [[r[k] for k in ("Chapter", "Title", "Owner", "Member", "Member lookup", "Evidence")]
                     for r in branches],
        "replayDescriptions": replay_descriptions(rows("mission-replay"), {r["Member"] for r in branches}),
        "namedUnlocks": named_unlock_catalog(named_research or research),
    }


def named_unlock_detail(family, lookup):
    if family == "cosmetic":
        return "Tattoo" if "_tattoo_" in lookup else "Face makeup" if "_facefull_" in lookup else "Cosmetic"
    if family in ("groom", "groomset"):
        kind = "Facial hair" if "_face_" in lookup else "Hairstyle"
        owner = "Male style" if "_mr1_" in lookup else "Female style" if "_fr1_" in lookup else ""
        return " · ".join(filter(None,(kind,owner)))
    if "_neonlights_front_" in lookup:
        return "Front neon"
    if "_neonlights_back_" in lookup:
        return "Rear neon"
    if "_lplate_motorbike_" in lookup:
        return "Motorcycle plate"
    if "_front_rear_lplate_" in lookup:
        return "Front and rear plates"
    for token,label in (("_livery", "Livery"),("_rim_", "Rims"),("_tyre_", "Tires"),
                        ("_stickers_", "Decal"),("_headlights_", "Headlights"),("_exhaust_", "Exhaust")):
        if token in lookup:
            return label
    return "Vehicle modification"


def named_unlock_catalog(research):
    """Use only named exact targets in unlock-only three-flag award definitions."""
    def rows(name):
        with (research/(name+".tsv")).open(encoding="utf-8-sig",newline="") as handle:
            return list(csv.DictReader(handle,delimiter="\t"))
    labels = defaultdict(set)
    for row in rows("item-labels"):
        if row["Display text"]:
            labels[(row["Item ID"],row["Lookup"])].add(row["Display text"])
    awards = defaultdict(list)
    for row in rows("award-targets"):
        awards[row["Award ID"]].append(row)
    selected = {}
    for targets in awards.values():
        if not all(row["Relation"] == "Unlock rule" and not row["Other b9549da8"] and
                   all(row[flag] == "On" for flag in ("Unlocked","Visible","Purchasable")) for row in targets):
            continue
        for row in targets:
            ident,lookup = row["Target ID"],row["Target lookup"]
            family = lookup.split("_")[0]
            if ident == "85b1037c" or family not in ("cosmetic","vehiclemod","groom","groomset") or fl.h(lookup)!=int(ident,16):
                continue
            names=labels[(ident,lookup)]
            if len(names)==1:
                selected[ident] = [family,next(iter(names)),named_unlock_detail(family,lookup)]
    groups=defaultdict(list)
    for ident,(family,label,detail) in selected.items():
        groups[(family,label,detail)].append(ident)
    for ids in groups.values():
        if len(ids)>1:
            for index,ident in enumerate(sorted(ids),1):
                selected[ident][2]+=f" · Record {index} of {len(ids)}"
    return dict(sorted(selected.items()))


def replay_descriptions(rows, members):
    """Only exact, unambiguous replay IDs shared by the branch matrix."""
    counts = Counter(row["ID"] for row in rows)
    return {row["ID"]: row["English matches"] for row in rows
            if row["ID"] in members and counts[row["ID"]] == 1 and row["English matches"]
            and fl.h(row["Mission"].lower()) == int(row["ID"],16)}


def direct_awards(research):
    import sqlite3
    db = (research / "metadata/research.sqlite").resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(db, uri=True) as conn:
        rows = conn.execute("select body from records where source like 'catalog_awards_sp-%' "
                            "and section='/94f14fc3/awards'")
        for body, in rows:
            row = json.loads(body)
            award, item = row["Key"], row["Item"]
            if item["e9806307"] != award:
                raise ValueError("Award ID mismatch")
            yield award,item["f64f10f4"].get("c53812ff", [])


def garment_awards(research, garment_ids):
    """Direct item grants in SP awards, distinguished from unlock-only grants."""
    grants = defaultdict(set)
    for award, items in direct_awards(research):
        for grant in items:
            ident = grant.get("e9806307")
            if ident in garment_ids:
                if grant["_struct"] != "f1e8ea76" or grant["bf743bf6"] != 1:
                    raise ValueError("Unexpected garment grant layout")
                grants[fl.hexid(ident)].add(fl.hexid(award))
    if not grants:
        raise ValueError("No direct garment award grants were found")
    return {ident: sorted(awards) for ident, awards in sorted(grants.items())}


def garment_award_sets(research, garment_ids):
    """Collapse exact, all-garment direct rewards sharing the same piece IDs."""
    sets = defaultdict(set)
    for award, grants in direct_awards(research):
        if not grants or any(grant.get("e9806307") not in garment_ids or
                             grant.get("_struct") != "f1e8ea76" or grant.get("bf743bf6") != 1 for grant in grants):
            continue
        pieces = tuple(sorted({fl.hexid(grant["e9806307"]) for grant in grants}))
        if len(pieces)>1:
            sets[pieces].add(fl.hexid(award))
    return [dict(items=list(pieces),awards=sorted(awards)) for pieces,awards in sorted(sets.items())]


@lru_cache(maxsize=1)
def catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def story_source_types():
    """Source record types keyed by exact typed-record ID."""
    path = Path(__file__).with_name("story-source-types.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


STORY_TYPE_LABELS = {
    "activity": "Activity", "activitylaunchhub": "Activity launch hub", "aftermath": "Aftermath",
    "ambientactivity": "Ambient activity", "arcadegame": "Arcade game", "charactermission": "Character mission",
    "compoundsandfronts": "Compounds and fronts", "contactinteraction": "Contact interaction",
    "contactmission": "Contact mission", "contacttip": "Contact tip", "discoverable": "Discoverable",
    "flowtask": "Flow task", "hangout": "Hangout", "interactiveevent": "Interactive event",
    "noninteractiveevent": "Noninteractive event", "partnerconversation": "Partner conversation",
    "permanentinteractiveevent": "Permanent interactive event", "puzzle": "Puzzle", "region": "Region",
    "secret": "Secret", "shop": "Shop", "spawnscene": "Spawn scene", "storyhub": "Story hub",
    "storymission": "Story mission", "switchopportunity": "Switch opportunity", "switchscene": "Switch scene",
}


def story_source_kind(key):
    if isinstance(key, int):
        key = fl.hexid(key)
    return STORY_TYPE_LABELS.get(story_source_types().get(key))


def build_observed_unlock_states(rows, names):
    """Keep exact item observations, rejecting inconsistent repeated IDs."""
    result = {}
    rejected = set()
    for row in rows:
        observations = row.get("Unlock state observations", "")
        if not observations:
            continue
        key = row["ID"].lower()
        name = row["Lookup"].casefold()
        counts = {}
        for token in observations.split(" | "):
            match = re.fullmatch(r"(absent|[0-9]+) \(([1-9][0-9]*)\)", token)
            if not match:
                break
            value, count = match.groups()
            if value != "absent":
                value = int(value)
                if not 0 <= value <= 255:
                    break
            if value in counts:
                break
            counts[value] = int(count)
        else:
            if (names.get(key, "").casefold() == name and name and
                    fl.hexid(fl.h(name)) == key and sum(counts.values()) == 43):
                entry = dict(lookup=name, absent=counts.pop("absent", 0), values=sorted([v, n] for v, n in counts.items()))
                if key not in result or result[key] == entry:
                    result[key] = entry
                    continue
        rejected.add(key)
    return {key: entry for key, entry in result.items() if key not in rejected and entry["values"]}


@lru_cache(maxsize=1)
def observed_unlock_states():
    """Recheck exact catalogue labels before exposing optional suggestions."""
    source = Path(__file__).with_name("observed-unlock-states.json")
    if not source.is_file():
        return {}
    rows = json.loads(source.read_text(encoding="utf-8"))
    names = catalog()["unlockNames"]
    return {key: row["values"] for key, row in rows.items()
            if names.get(key, "").casefold() == row["lookup"] and fl.hexid(fl.h(row["lookup"])) == key}


@lru_cache(maxsize=1)
def story_counts():
    return Counter(row[1] for row in catalog()["branches"])


def _unlock_states(save, paths=None):
    """Parse exact paired save arrays and exclude duplicated identifiers."""
    _, lists = ch._unlock_lists(save)
    found = defaultdict(list)
    for index, (_, states) in lists.items():
        text = save.secs[index]
        mem = {k: a for k, a, _ in fl.members(text, fl.walk(text, fl.CODE, fl.key(save.ents[index][0]))[0])}
        _, ids = ch._typed(text, mem[ch.K_UNLOCK_IDS], "int_array")
        section = fl.hexid(save.ents[index][0])
        unique = sum(e[0] == save.ents[index][0] for e in save.ents) == 1
        for pos, (key, state) in enumerate(zip(ids, states, strict=True)):
            if paths is not None and unique:
                paths[fl.hexid(int(key) & fl.M32)] = (section, f"/{fl.CODE}/{fl.key(save.ents[index][0])}/{ch.K_UNLOCK_STATES}/$data/{pos}")
            if ch._BYTE.fullmatch(state) and int(state) <= 255:
                found[int(key) & fl.M32].append(int(state))
            else:
                found[int(key) & fl.M32].append(None)
    return {f"{key:08x}": values[0] for key, values in found.items()
            if len(values) == 1 and values[0] is not None}


def named_unlock_fields(save,states=None,paths=None,include_clothing=False,include_weapons=False,include_linked=False,include_advanced=False):
    import rangerewards

    if states is None or paths is None:
        paths = {}
        states = _unlock_states(save,paths)
    names=catalog().get("namedUnlocks",{})
    if include_clothing:
        import clothing_shop
        names=names|clothing_shop.named_catalogue()
    if include_weapons:
        import weapon_shop_offers
        names=names|weapon_shop_offers.named_catalogue()
    masks={}
    if include_linked:
        import linked_shop_offers
        names=names|linked_shop_offers.NEW
        masks=linked_shop_offers.MASKS
    if include_advanced:
        import advanced_reward_flags
        names=names|advanced_reward_flags.NEW
        masks=masks|advanced_reward_flags.MASKS
    return [dict(key=key,family=family,label=label,detail=detail,section=paths[key][0],path=paths[key][1],
                 value=states[key],target=states[key]|masks.get(key,rangerewards.FLAGS))
            for key,(family,label,detail) in names.items()
            if key in states and key in paths]


def apply_named_unlocks(stage, original, changes, error):
    """Validate requested saved records, then set only the three known availability bits."""
    if not changes:
        return
    before = named_unlock_fields(fl.Save(original),include_clothing=True,include_weapons=True,include_linked=True,include_advanced=True)
    offered = {(row["section"],row["path"]):row for row in before}
    save = fl.Save(stage.working_path.read_bytes())
    current = {row["key"]:row for row in named_unlock_fields(save,include_clothing=True,include_weapons=True,include_linked=True,include_advanced=True)}
    requested = {}
    by_section = defaultdict(list)
    for change in changes:
        row = offered.get((change["section"],change["path"]))
        if row is None or type(change["expected"]) is not int or row["value"]!=change["expected"]:
            raise error("stale_field","Review this saved shop unlock again.")
        if type(change["value"]) is not int or change["value"]!=row["target"] or row["target"]==row["value"]:
            raise error("bad_value","Select a missing shop unlock to set its availability flags.")
        key = row["key"]
        if key in requested:
            raise error("bad_request","Select each shop unlock only once.")
        now = current.get(key)
        if not now or now["value"]!=row["value"]:
            raise error("bad_request","Another edit changed this saved shop unlock. Review the selection separately.")
        requested[key] = row["target"]
        by_section[now["section"]].append(now)
    expected = _unlock_states(save)|requested
    for section, rows in by_section.items():
        index=save.index(int(section,16))
        text=save.secs[index]
        members=rows[0]["path"].split("/")[1:-1]
        start,_=fl.walk(text,*members)
        spans=fl.elements(text,start)
        replacements=[]
        for row in rows:
            left,right=spans[int(row["path"].rsplit("/",1)[-1])]
            if int(text[left:right])!=row["value"]:
                raise error("stale_field","The saved shop unlock could not be verified.")
            replacements.append((left,right,str(requested[row["key"]]).encode("ascii")))
        for left,right,value in sorted(replacements,reverse=True):
            text=fl.splice(text,left,right,value)
        save.set_text(int(section,16),text)
    built=save.build()
    parsed=fl.Save(built)
    if parsed.secs!=save.secs or _unlock_states(parsed)!=expected:
        raise error("write_failed","The saved shop unlocks could not be verified.")
    stage._commit(built,"catalog_unlock","/named-unlocks","Shop availability unlocks",
                  {key:current[key]["value"] for key in requested},requested)


def _counter_keys(stats):
    counts = Counter()
    tables = stats.tables
    for group in stats.groups.values():
        for b, q, o in zip(group["base"], group["qual"], group["owner"], strict=True):
            counts[(tables["base"][b], tables["qual"][q], tables["owner"][o])] += 1
    return counts


_ACTION_LABELS = (
    "Jason headshots", "Jason incapacitations", "Jason cycling", "Jason swimming",
    "Jason paddling", "Jason running", "Lucia headshots", "Lucia incapacitations",
    "Lucia cycling", "Lucia swimming", "Lucia paddling", "Lucia running",
    "Pedestrians robbed", "Early weapon unlocks", "Late weapon unlocks", "Vehicles stolen",
)


def _browser_integer(value):
    return str(value) if type(value) is int and abs(value) >= 2**53 else value


def profile_name(key, index):
    m = re.fullmatch(r"([a-z]+)achievement([0-9]+)", key)
    if not m:
        return f"Profile award {index}"
    group = {"openworld": "Open world", "excon": "ExCon"}.get(m[1], m[1].capitalize())
    return f"{group} award {m[2]}"


def complete_profile(data, changes, error):
    """Apply selected local profile flags together using the engine layout guard."""
    save = fl.Save(data)
    if sum(e[0] == ch.SEC for e in save.ents) != 1:
        raise error("not_editable", "Expected one challenge section.")
    allowed = {r[2] for r in catalog()["definitions"] if r[0] == "348d4be2"}
    status = {r["id"]: r["done"] for r in ch.read_awards(data)["awards"]}
    if set(status) != allowed:
        raise error("not_editable", "This profile award layout differs from the catalogue.")
    picks = []
    for c in changes:
        if c.get("mode") != "profile_award":
            if not c.get("mode") and c["section"].lower() == "3000010d":
                raise error("bad_request", "Apply raw challenge edits separately from profile awards.")
            continue
        key = c["path"].removeprefix("/profile_award/")
        if (c["section"] != "3000010d" or key not in allowed or c["path"] != "/profile_award/" + key
                or key in picks or c["value"] is not True):
            raise error("bad_request", "Select each incomplete profile award once.")
        if c["expected"] is not False or status[key] is not False:
            raise error("stale_field", "Review profile awards again.")
        picks.append(key)
    built, _ = ch.apply_awards(data, {"awards": picks})
    actual = {r["id"]: r["done"] for r in ch.read_awards(built)["awards"]}
    if actual != status | dict.fromkeys(picks, True):
        raise error("write_failed", "Profile award changes did not match the selection.")
    return built


def action_fields(text):
    """Expose one existing typed score per recognised incomplete action."""
    import challenge_scores as cs
    known = {int(r[2],16): _ACTION_LABELS[int(r[1])-1] for r in catalog()["definitions"]
             if r[0] == "e7c89bfd"}
    records = [r for r in ch._records(text) if r["set"] == 0xe7c89bfd]
    counts = Counter(r["id"] for r in records)
    for r in records:
        if r["done"] or r["id"] not in known or counts[r["id"]] != 1:
            continue
        scores = ch._scores(text, *r["param"])
        params = list(cs._params(text, r))
        if len(params) != 1 or len(scores) != 1:
            continue
        (a,z), typ, suffix = params[0]
        if suffix or (a,z) != scores[0][:2] or typ not in (cs.INTEGER_SCORE, cs.FLOAT_SCORE):
            continue
        token = text[a:z].decode("ascii")
        kind = "float" if typ == cs.FLOAT_SCORE else "int32"
        if not cs._literal(token, kind):
            continue
        ident = fl.hexid(r["id"])
        field = dict(mode="action_score", label=known[r["id"]] + " · Stored score",
                     section=fl.hexid(ch.SEC), path="/action_score/" + ident,
                     value=token, expected=[token, *scores[0][2]], gameType=kind)
        yield ident, (field,a,z)


def update_actions(data, changes, error):
    import challenge_scores as cs
    save = fl.Save(data)
    if sum(e[0] == ch.SEC for e in save.ents) != 1:
        raise error("not_editable", "Expected one challenge section.")
    text = save.text(ch.SEC)
    fields = dict(action_fields(text))
    edits = {}
    for c in changes:
        if c.get("mode") != "action_score":
            if not c.get("mode") and c["section"].lower() == fl.hexid(ch.SEC):
                raise error("bad_request", "Apply raw challenge edits separately.")
            continue
        key = c["path"].removeprefix("/action_score/")
        if key not in fields or key in edits:
            raise error("not_editable", "Select an existing action score once.")
        f,a,z = fields[key]
        if c["section"] != f["section"] or c["path"] != f["path"] or c["expected"] != f["expected"]:
            raise error("stale_field", "Review the action score again.")
        edits[key] = (a,z,cs._token(c["value"], f["gameType"], error))
    for a,z,token in sorted(edits.values(), reverse=True):
        text = fl.splice(text, a, z, token.encode("ascii"))
    save.set_text(ch.SEC,text)
    built = save.build()
    result = fl.Save(built)
    final = dict(action_fields(result.text(ch.SEC)))
    if result.secs != save.secs or any(k not in final or final[k][0]["value"] != v[2] for k,v in edits.items()):
        raise error("write_failed", "Action score verification failed.")
    return built


def collection_groups(save, definitions):
    """Catalogue entries and the existing, verified collection edit routes."""
    import category_views as cv
    import collection_bulk
    import progress_fields as pf
    import scan_records
    import watch_rewards

    tables = coll._tables(save.text(coll.SEC))
    scan_rows = {int(row["scanPath"][-8:], 16): row for row in scan_records.rows(save)}
    watches = watch_rewards.status(save)
    now = coll._save_time(save)
    groups = {}
    definition_counts = Counter(row[0] for row in definitions)
    for key, lookup, category, label, group_ids, inv in definitions:
        if category == "6f99fad6":
            label = "Meteorite fragments"
        info = groups.setdefault(category, dict(name=label or "Unlabelled collection", total=0,
                                                present=0, found=0, cards=[], records=[]))
        info["total"] += 1
        ident = int(key, 16)
        card = bool(inv and coll.CARD_ITEM.get(ident) == int(inv, 16))
        if card:
            info["cards"].append(key)
            info["name"] = "Cards · " + coll.carddata.TEAM_NAMES[coll.CARD_TEAM[ident]]
        positions = [(family, pos) for family in ("U", "I")
                     for pos in tables[family]["pos"].get(ident, [])]
        entry = coll._entry(tables, *positions[0]) if len(positions) == 1 else None
        if entry is not None:
            info["present"] += 1
            info["found"] += entry[1] in (coll.DONE, coll.RETURNED)
        if card:
            continue

        name = cv.collection_time_record_name(ident)
        if name == "Collection record":
            # Use explicit catalogue ordinals where they exist, otherwise
            # provide a stable entry number without guessing a display name.
            ordinal = re.fullmatch(r"(?:basketballhoop|exconphotooplocation)(\d+)", lookup)
            if ordinal:
                name = ("Basketball hoop " if lookup.startswith("basketball") else "Photo location ") + str(int(ordinal[1]))
            else:
                name = f"Catalogue entry {info['total']}"
        tab = ("ahol-street-art" if ident in coll.AHOL else
               "1010-murals" if ident in coll.MURALS_1010 else
               "kenton-treasures" if ident in coll.KENTON_ALL else "exploration")
        status = "Unknown"
        reason = "No verified collection edit for this record"
        values = []
        if len(positions) != 1 or definition_counts[key] != 1:
            reason = "Missing save record" if not positions else "Ambiguous record identity"
        elif entry[1] in (coll.DONE, coll.RETURNED):
            status = "Found" if entry[1] == coll.DONE else "Returned / sold"
            reason = "Existing collection history kept"
        elif entry[1] != 0 or any(entry):
            reason = "Unsupported saved state"
        else:
            status = "Not found"
            if not 0 < now <= pf._MAX_UTC:
                reason = "Save time unavailable"
            elif ident in scan_rows:
                scan = scan_rows[ident]
                reason = scan["bulkScanReason"] or ("No verified scan edit" if not scan["values"] else "")
                values = scan["values"] if not reason else []
            elif ident in collection_bulk.WRITABLE:
                control = pf.record_control(tables, ident)
                watch = collection_bulk.WATCHES.get(ident)
                if watch and watches[watch][1] is False:
                    reason = "Recover the watch at its gang hideout first"
                elif control and control["value"] == 0:
                    if watch:
                        control["linkedLoot"] = True
                    reason, values = "", [control]
            elif ident in coll.MAGSTYLES.values():
                reason = "Use Magazine Styles in Collections for linked group edits"
        if ident in scan_rows:
            name, tab = scan_rows[ident]["label"], "waink-locations"
        route = None
        if label == "basketballcollectible":
            route = dict(area="activities", tab="sports", label="Open Sports")
            reason = "Basketball uses dedicated discovery and scoring stats"
        elif ident in scan_rows:
            route = dict(area="collections", tab="waink-locations", label="Open WAiNK")
        elif ident in coll.MAGSTYLES.values():
            route = dict(area="collections", tab="exploration", label="Open Magazine Styles")
        elif ident in coll.DOUBLOONS_OCIO:
            route = dict(area="collections", tab="kenton-treasures", label="Open Kenton Treasures")
            reason = "Use the dedicated doubloon quantity control"
        elif ident in collection_bulk.WATCHES and watches[collection_bulk.WATCHES[ident]][1] is False and status == "Not found":
            route = dict(area="gangs", tab=None, label="Open Gangs")
        elif ident in coll.WYMAN.values():
            route = dict(area="collections", tab="exploration", label="Open Exploration")
            reason = "Wyman vehicles use restoration controls"
        info["records"].append(dict(label=name, status=status, reason=reason, tab=tab, values=values,
                                    route=route,
                                    collectionTime=dict(mode=pf.COLLECTION_TIME_MODE, section=pf.COLLECTION_TIME_SECTION,
                                                        path="/collection_time/" + key)))
    return sorted(groups.values(), key=lambda row: (-row["total"], row["name"]))


def read(data, stat_path=None):
    """Report metadata matches, actual save values and existing editable cheat paths."""
    meta = catalog()
    save = fl.Save(data)
    text = save.text(ch.SEC)
    records = defaultdict(list)
    for row in ch._records(text):
        records[(row["set"], row["id"])].append(row)
    paths = {}
    states = _unlock_states(save, paths)
    saved_unlocks = []
    stats = fl.Stats(save.text(fl.STATS))
    root = json.loads(save.text(fl.STATS))[fl.CODE][fl.key(fl.STATS)] if stat_path else None
    counts = _counter_keys(stats)
    cheats = []
    actual = {r["tracker"]: r for r in ch.read_cheats(data)["cheats"]}
    import cheat_extras
    import category_views
    import progress_fields
    extra_controls = {f["cheatExtra"]: f for f in cheat_extras.controls(save)} if actual else {}
    found, _ = ch._unlock_lists(save) if actual else ({}, {})
    for tracker, unlock, threshold, base, qualifier, scope in meta["cheats"]:
        row = actual.get(tracker)
        if not row or row["id"] != unlock:
            continue
        limit = int(threshold) if threshold else None
        is_jump = int(unlock, 16) == cheat_extras.SUPER_JUMP
        if is_jump:
            # The drawbridge requirement and this stat triple were verified
            # independently in the extra-cheat view.
            limit = 50
            base, qualifier, scope = (fl.hexid(fl.h(k)) for k in ("drawbridgejump", 0, fl.STORY))
        score, counter, field = None, None, None
        saved = records.get((ch.CHEAT_SET, int(tracker, 16)), [])
        if limit is not None and base and qualifier and scope and len(saved) == 1:
            source = tuple(int(k, 16) for k in (base, qualifier, scope))
            scores = ch._scores(text, *saved[0]["param"])
            if len(scores) == 1 and scores[0][2] == source:
                token = text[scores[0][0]:scores[0][1]]
                if token.isdigit():
                    score = int(token)
            if counts[source] == 1:
                value = stats.value(*source)
                if type(value) is int and value >= 0:
                    counter = value
                    stat = stats.row(*source)
                    if stat_path and stat["type"] in ("int32", "u32", "int64") and limit is not None:
                        field = dict(section="0635cbd9", path=stat_path(root, stat["group"], stat["row"]),
                                     label=row["name"] + " · Gameplay counter", value=str(value), type="integer",
                                     maximum={"int32":"2147483647", "u32":"4294967295",
                                              "int64":"9223372036854775807"}[stat["type"]])
        # A matched save parameter is required for threshold eligibility.
        eligible = limit is not None and score is not None and score >= limit
        tab = category_views.cheat_group(row)
        if is_jump:
            control = extra_controls.get("super-jump")
        else:
            control = progress_fields.toggle("Unlocked", "cheat", row, row["unlocked"])
            index, pos, _ = found[int(unlock, 16)]
            section = save.ents[index][0]
            physical = f"/{fl.CODE}/{fl.key(section)}"
            control.update(unlockSection=fl.hexid(section),
                           sourcePath=f"{physical}/{ch.K_UNLOCK_STATES}/$data/{pos}",
                           sourceIdPath=f"{physical}/{ch.K_UNLOCK_IDS}/$data/{pos}")
        cheats.append(dict(name=row["name"], id=unlock, threshold=limit, counterField=field,
                           savedScore=_browser_integer(score), counter=_browser_integer(counter), trackerDone=row["trackerDone"],
                           unlocked=row["unlocked"], eligible=eligible,
                           controlPath="/cheat/" + unlock if not is_jump else None,
                           extraControl=extra_controls.get("super-jump") if is_jump else None,
                           control=control, tab=tab,
                           condition=row["condition"]))
    action_controls = dict(action_fields(text))
    awards = []
    for group, position, key, lookup, award in meta["definitions"]:
        if group not in ("348d4be2", "e7c89bfd"):
            continue
        index = int(position)
        saved = records.get((int(group, 16), int(key, 16)), [])
        if len(saved) != 1:
            done = None
            scores = []
        else:
            done = saved[0]["done"]
            scores = [text[a:z].decode("ascii") for a, z, _ in ch._scores(text, *saved[0]["param"])]
        action = group == "e7c89bfd"
        awards.append(dict(id=key, kind="action" if action else "profile",
                           name=_ACTION_LABELS[index-1] if action else profile_name(lookup, index),
                           done=done, scores=scores, rewardLinked=bool(award),
                           field=action_controls[key][0] if action and key in action_controls else None))
    unlock_groups = {}
    for key, group, item, award, price in meta["unlocks"]:
        info = unlock_groups.setdefault(group, dict(name=group, total=0, present=0, bit2=0,
                                                     itemCount=0, awardCount=0, priceCount=0))
        info["total"] += 1
        info["itemCount"] += item
        info["awardCount"] += award
        info["priceCount"] += price
        if key in states:
            info["present"] += 1
            if key in paths:
                section, path = paths[key]
                saved_unlocks.append(dict(name=meta["unlockNames"][key], family=group, section=section,
                                          path=path, value=states[key], award=award, price=price))
                if key in observed_unlock_states():
                    saved_unlocks[-1]["observations"] = observed_unlock_states()[key]
            info["bit2"] += bool(states[key] & ch.UNLOCKED)
    completion_counts = None
    kinds = {}
    if sum(entry[0] == tasks.SEC_COMPLETION for entry in save.ents) == 1:
        try:
            observed = list(tasks.records(save))
            completion_counts = Counter(key for key, _ in observed)
            kinds = {fl.hexid(k): tasks.TYPES.get(kind, "unknown") for k,kind in observed if completion_counts[k] == 1}
        except (ValueError, KeyError, IndexError, fl.FeatureError):
            pass

    def completed(member):
        if completion_counts is None:
            return None
        count = completion_counts[int(member, 16)]
        return bool(count) if count <= 1 else None

    branches = [dict(chapter=chapter, title=title, owner=owner, member=member,
                     name=lookup, evidence=evidence, completed=completed(member), kind=kinds.get(member),
                     replayDescription=meta.get("replayDescriptions", {}).get(member), sourceKind=story_source_kind(member))
                for chapter, title, owner, member, lookup, evidence in meta["branches"]]
    import linked_shop_offers
    import advanced_reward_flags
    return dict(cheats=cheats, awards=awards, savedUnlocks=saved_unlocks,
                linkedShopOffers=linked_shop_offers.snapshot(save),
                advancedRewardFlags=advanced_reward_flags.snapshot(save),
                namedUnlocks=named_unlock_fields(save,states,paths),
                unlockGroups=sorted(unlock_groups.values(), key=lambda r: (-r["total"], r["name"])),
                collectionGroups=collection_groups(save, meta["collections"]),
                branches=branches,
                summary=dict(definitions=len(meta["definitions"]), unlocks=len(meta["unlocks"]),
                             collections=len(meta["collections"]), branches=len(branches),
                             thresholdCount=sum(bool(r[2]) for r in meta["cheats"])))


if __name__ == "__main__":
    CATALOG.write_text(json.dumps(generate(CATALOG.parent.parent / "opensix" / "research",
                                           CATALOG.parent/"work/github-dataset/research"),
                                  ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
