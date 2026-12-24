"""Independent robbery counters and location bits. Never infer a flag from a counter."""
import featurelib as fl
import category_views
import gang_fields
import re
import robberies as r
from collections import Counter, defaultdict
from hashlib import sha256
import zlib

PAGES = {
    "convenience": ("Convenience Stores", 72), "liquor": ("Liquor Stores", 14),
    "fastfood": ("Fast Food Joints", 23), "jewelry": ("Jewelry Stores", 20),
    "pawn": ("Pawn Shops", 15), "atm": ("ATMs", None), "payday": ("Payday Loans", 7),
    "fleeca": ("Fleeca Banks", 8), "shorefront": ("ShoreFront Banks", 6),
    "lombank": ("Lombanks", 6), "otherbank": ("Independent Banks", 2),
}
BANK_RECORDS = {
    "otherbank": ("bankdruthers", "Druthers State Bank"),
    "fleeca": ("bankfleecavcia", "Fleeca · VCIA"),
    "lombank": ("banklombankoceanbeachsouth", "Lombank · Ocean Beach South"),
}
BANK_RECORD_PATH = re.compile(
    r"/robbery/([^/]+)/records/([0-9a-f]{8})/(?:([a-zA-Z]+)|slot/([1-4])/(item|taken))"
)
VAULTS = {"fleeca": 4, "shorefront": 1, "lombank": 3}
BITS = {"Hit": r.HIT, "Fully hit": r.FULL, "Register": r.TILLS, "Safe": r.SAFE, "Vault": r.VAULT}
DETAIL_TYPES = (
    ("Vaults", "robbedvaults", "robbedvaultsunique"),
    ("Cash drawers", "robbedtills", "robbedtillsunique"),
    ("Safes", "robbedsafes", "robbedsafesunique"),
    ("Lockboxes", "robbedlockboxes", None),
    ("Cabinets", "robbedcabinets", None),
)
DETAIL_HOME = "convenience"
STORE_DETAILS = {
    "barber": ("Barbers", "barberrobberylocations"),
    "bar": ("Bars", "barrobberylocations"),
    "clothing": ("Clothing stores", "clothingstorerobberylocations"),
    "deli": ("Delis", "delistorerobberylocations"),
    "electronics": ("Electronics stores", "electronicsstorerobberylocations"),
    "gun": ("Gun shops", "ammunationrobberylocations"),
    "tattoo": ("Tattoo shops", "tattoorobberylocations"),
}
COMBINED_DETAILS = {
    "all": ("All robberies", 0),
    "bank-jobs": ("Bank jobs", "bankrobbery"),
    "payday-loans": ("Payday loans", "paydayloanrobbery"),
    "hold-ups": ("Hold-ups", "holdupsrobbery"),
    "smash-and-grabs": ("Smash and grabs", "smashngrabsrobbery"),
}
HISTORY_OWNERS = {
    "total": (fl.STORY, "Total"), "jason": ("charjason", "Jason"),
    "lucia": ("charlucia", "Lucia"), "partner": ("withpartner", "With partner"),
}
HISTORY_SPECS = {
    "shops": ("Shop robberies", "Robberies", "robbed", "shop", "u32"),
    "clean": ("Clean robberies", "Robberies", "robbed", "clean", "u32"),
    "bank-vaults": ("Bank vault robberies", "Robberies", "bankvaultrobbed", 0, "u32"),
    **{f"county-{county}": (f"{county.title()} County", "Robberies by county", "robbed",
                           f"region_{county}_county", "u32")
       for county in ("kelly", "leonard", "lummox", "mariana", "vicedale")},
    "hold-ups": ("Completed hold-ups", "Hold-ups", "holdups", 0, "u32"),
    "attempted-hold-ups": ("Attempted hold-ups", "Hold-ups", "attemptedholdups", 0, "u32"),
    "cash-all": ("All hold-up cash", "Hold-up cash", "holdupcash", 0, "int32"),
    "cash-civilian": ("Civilian hold-up cash", "Hold-up cash", "holdupcash", "civilian", "int32"),
    "cash-criminal": ("Criminal hold-up cash", "Hold-up cash", "holdupcash", "criminal", "int32"),
    "cash-law": ("Law enforcement hold-up cash", "Hold-up cash", "holdupcash", "law", "int32"),
}
PERSONAL_OWNERS = {"jason", "lucia"}


def location_details():
    """Keep repeated names distinct even when a save has no flag for one branch."""
    counts=Counter((tab,name) for _,tab,name,_,_ in r.LOCATIONS)
    seen=Counter()
    details={}
    for key,tab,name,_,tags in r.LOCATIONS:
        seen[tab,name]+=1
        parts=[]
        if counts[tab,name]>1:
            parts.append(f"Record {seen[tab,name]} of {counts[tab,name]}")
        if "large" in tags or "small" in tags:
            parts.append("Large branch" if "large" in tags else "Small branch")
        if "inferred" in tags:
            parts.append("Unverified name")
        details[key]=" · ".join(parts)
    return details


DETAILS=location_details()
LOCATION_TABS={key:tab for key,tab,*_ in r.LOCATIONS if tab in PAGES}
LOCATION_TABS.update({key:tab for tab,(key,_) in r.MONTAGE.items() if tab in PAGES})
EXTRA_BRANCHES = (
    *((key, name, r.OTHER_TYPES[kind][2]) for key, kind, name, _, _ in r.LOCATIONS
      if kind in r.OTHER_TYPES and kind not in PAGES),
    (0x07D34097, "The Inked Mermaid", "Tattoo shop"),
    (0x68866258, "Game Horde", "Electronics store"),
    (0x1A7DCA3D, "Iron & Oak", "Gun shop"),
    (0x5DBF59AB, "Drip Drops", "Clothing store"),
    (0x8805A4D0, "WHS – Port Gellhorn", "Shoe store"),
    (0x3C48A423, "Hamlet Thrift", "Thrift store"),
    (0x263E0D6A, "Delights Cabaret", "Cabaret"),
)
EXTRA_BRANCH_KEYS = frozenset(key for key, _, _ in EXTRA_BRANCHES)
EXTRA_BRANCH_COUNT_PATHS = frozenset(f"/robbery/{DETAIL_HOME}/{key:08x}/{suffix}"
                                     for key in EXTRA_BRANCH_KEYS for suffix in ("count", "visits"))


def counters(tab):
    total = PAGES[tab][1]
    if tab in VAULTS:
        yield "robbedvaultsunique", "Vaults hit (raw)"
    if tab in r.BANK_TYPES:
        yield "robbedtillsunique", f"Cash drawers / {total}"
        yield "robbedsafesunique", f"Safes / {total}"
    money = ("Cash" if tab in ("convenience", "liquor", "fastfood") else
             "Jewelry" if tab in ("jewelry", "pawn") else "Marked bills")
    yield "robbedcashvalue", money + " stolen"
    if total:
        yield r.FULLYHIT, f"Locations fully hit / {total}"
    yield "robbed", "Total robberies"


def counter_type(base):
    return "int64" if base == "robbedcashvalue" else "u32"


def verified_counter(stats, repeated, base, qualifier):
    if stats is None:
        return None
    row = stats.row(base, qualifier)
    if not row or (fl.h(base), fl.h(qualifier), fl.h("story000")) in repeated:
        return None
    expected = counter_type(base)
    low, high = fl.savedit.TYPE_RANGE[expected]
    if row["type"] != expected or type(row["value"]) is not int or not low <= row["value"] <= high:
        return None
    return row["value"]


def qualifier(tab):
    return "atmrobberylocations" if tab == "atm" else r.ALL_TYPES[tab][0]


def detail_groups(tab):
    yield "category", PAGES[tab][0], qualifier(tab), ""
    if tab == DETAIL_HOME:
        for key, (title, qual) in STORE_DETAILS.items():
            yield key, title, qual, "Additional store types"
        for key, (title, qual) in COMBINED_DETAILS.items():
            yield key, title, qual, "Combined categories"


def detail_counters(tab, group):
    existing = {base for base, _ in counters(tab)} if group == "category" else set()
    for label, total, unique in DETAIL_TYPES:
        yield label, tuple((base, column) for base, column in ((total, "Total robbed"), (unique, "Unique robbed"))
                           if base is not None and base not in existing)
    if group in STORE_DETAILS:
        yield "Robberies", (("robbed", "Total robbed"),)
    if group in STORE_DETAILS or group in COMBINED_DETAILS:
        yield "Stolen value", (("robbedcashvalue", "Total robbed"),)
    if group in STORE_DETAILS or group in COMBINED_DETAILS or (tab == "atm" and group == "category"):
        yield "Fully hit locations", ((r.FULLYHIT, "Saved counter"),)


def detail_target(tab, group, base):
    return f"/robbery/{tab}/details/{group}/{base}"


def _stat_path(root, record):
    group = record["group"]
    nested = "$data/" if isinstance(root[group][fl.savedit.K_VAL], dict) else ""
    return f"/{fl.CODE}/{fl.key(fl.STATS)}/{group}/{fl.savedit.K_VAL}/{nested}{record['row']}"


def _history_stat(stats, duplicates, base, qualifier, owner, kind):
    identity = tuple(fl.h(part) for part in (base, qualifier, owner))
    if identity in duplicates:
        return None
    saved = stats.row(*identity)
    if (saved and saved["type"] == kind and type(saved["value"]) is int
            and 0 <= saved["value"] <= fl.savedit.TYPE_RANGE[kind][1]):
        return saved
    return None


def _history_field(stats, duplicates, root, record, who):
    name, _, base, qualifier, kind = HISTORY_SPECS[record]
    owner, label = HISTORY_OWNERS[who]
    saved = _history_stat(stats, duplicates, base, qualifier, owner, kind)
    if saved is None:
        return None
    identity = [fl.h(part) for part in (base, qualifier, owner)]
    item = dict(label=label, recordName=name, type="integer", value=saved["value"], gameType=kind,
                unit="money" if base == "holdupcash" else "", mode="robbery", section="940e954d",
                path=f"/robbery/history/{record}/{who}", sourcePath=_stat_path(root, saved),
                expected=[*identity, kind, str(saved["value"])], robberyHistory=True, robberyDetail=True)
    if who in PERSONAL_OWNERS:
        try:
            if _history_linked_total(stats, duplicates, base, qualifier, kind, saved):
                item["linkedTotal"] = True
        except fl.FeatureError:
            item.update(readOnly=True, hint="The shared robbery totals are missing, ambiguous or unsupported.")
    return item


def history_rows(save):
    """Verified robbery activity counters, independent of mapped location records."""
    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        return []
    stats = fl.Stats(save.text(fl.STATS))
    duplicates = category_views.duplicate_stat_keys(stats)
    root = fl.payload(stats.txt, fl.STATS)
    rows = []
    for record, (label, group, *_spec) in HISTORY_SPECS.items():
        values = [item for owner in HISTORY_OWNERS
                  if (item := _history_field(stats, duplicates, root, record, owner)) is not None]
        if values:
            rows.append(dict(label=label, description=group, sectionName="Robbery history",
                             robberyHistory=True, values=values))
    return rows


def check_history_batch(save, changes, error):
    """Reject explicit writes that compete with the same linked history total."""
    history = [c for c in changes if c.get("mode") == "robbery" and c["path"].startswith("/robbery/history/")]
    if not history or len(changes) < 2:
        return
    fields = [v for row in history_rows(save) for v in row["values"]]
    by_path = {v["path"]: v for v in fields}
    by_source = {v["sourcePath"]: v for v in fields}
    selected = defaultdict(dict)
    for change in changes:
        raw = change.get("mode") is None
        path = change["path"]
        if raw:
            prefix, _, index = path.rpartition("/")
            try:
                if not index.isdecimal() or int(change["section"], 16) & fl.M32 != fl.STATS:
                    continue
                field = by_source.get(f"{prefix}/{int(index)}")
            except ValueError:
                continue
        else:
            field = by_path.get(path) if change.get("mode") == "robbery" else None
        if not field:
            continue
        record, owner = field["path"].split("/")[-2:]
        previous = selected[record]
        if owner in previous:
            raise error("bad_request", "This robbery history counter has multiple edits. Choose one value.")
        previous[owner] = raw
    for owners in selected.values():
        if "total" in owners and PERSONAL_OWNERS.intersection(owners):
            raise error("bad_request", "Apply an explicit robbery Total separately from character edits to that record.")
        if PERSONAL_OWNERS <= owners.keys() and owners["jason"] != owners["lucia"]:
            raise error("bad_request", "Apply raw robbery history edits separately from linked character counters.")


def _history_linked_total(stats, duplicates, base, qualifier, kind, current):
    owners = tuple(HISTORY_OWNERS[key][0] for key in ("total", "jason", "lucia"))
    identities = [(fl.h(base), fl.h(qualifier), fl.h(owner)) for owner in owners]
    if any(key in duplicates for key in identities):
        raise fl.FeatureError("layout_changed", "The shared robbery totals are ambiguous.")
    if any(stats.row(*key) is None for key in identities):
        return None
    entries = [_history_stat(stats, duplicates, *key, kind) for key in identities]
    if any(entry is None for entry in entries):
        raise fl.FeatureError("layout_changed", "The shared robbery totals have unsupported values or types.")
    total, jason, lucia = entries
    if (total["group"] == jason["group"] == lucia["group"] == current["group"]
            and total["owner"] == 0 and {jason["owner"], lucia["owner"]} == {1, 2}
            and total["value"] == jason["value"] + lucia["value"]):
        return total
    return None


def _update_history(editor, save, path, record, who, value, expected, error):
    if record not in HISTORY_SPECS or who not in HISTORY_OWNERS:
        raise error("not_editable", "Unknown robbery history counter.")
    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        raise error("not_editable", "Missing or ambiguous robbery Stats section.")
    stats = fl.Stats(save.text(fl.STATS))
    duplicates = category_views.duplicate_stat_keys(stats)
    root = fl.payload(stats.txt, fl.STATS)
    item = _history_field(stats, duplicates, root, record, who)
    if item is None or item.get("readOnly"):
        raise error("not_editable", "Missing or ambiguous robbery history counter.")
    if (type(expected) is not list or [type(value) for value in expected] != [int, int, int, str, str]
            or expected != item["expected"]):
        raise error("stale_field", "Reload robbery history before editing this counter.")
    if type(value) not in (str, int):
        raise error("bad_value", "Use a whole number.")
    current = item["value"]
    new = editor._coerce(value, current)
    label, _, base, qualifier, kind = HISTORY_SPECS[record]
    limit = fl.savedit.TYPE_RANGE[kind][1]
    if not 0 <= new <= limit:
        raise error("bad_value", f"Enter a counter from 0 to {limit}.")
    if new == current:
        return {"changed": False, "value": current}
    owner, column = HISTORY_OWNERS[who]
    label = f"{label} · {column}"
    saved = stats.row(base, qualifier, owner)
    scheduled = {(saved["group"], saved["row"]): new}
    verified = {(base, qualifier, owner): new}
    if item.get("linkedTotal"):
        total = stats.row(base, qualifier, fl.STORY)
        new_total = total["value"] + new - current
        if not 0 <= new_total <= limit:
            raise error("bad_value", f"The linked Total must remain from 0 to {limit}.")
        scheduled[(total["group"], total["row"])] = new_total
        verified[(base, qualifier, fl.STORY)] = new_total
    stats.set(base, qualifier, new, label, owner)
    text, log = stats.apply()
    if len(log) != len(scheduled) or {(v["group"], v["row"]): v["to"] for v in log} != scheduled:
        raise error("write_failed", "Robbery history changed unexpected counters.")
    save.set_text(fl.STATS, text)
    built = save.build()
    after = fl.Stats(fl.Save(built).text(fl.STATS))
    if any(after.value(*identity) != amount for identity, amount in verified.items()):
        raise error("write_failed", "Robbery history verification failed.")
    editor._commit(built, "940e954d", path, label, current, new)
    return {"changed": True, "value": new, "history": editor._history[-1]}


def robbery_stats(save):
    """Read Stats only when its physical section is unique."""
    if sum(entry[0] == fl.STATS for entry in save.ents) == 1:
        return fl.Stats(save.text(fl.STATS))
    return None


def completion_group_audit(save, info=None):
    """The five exact checklist category sums, independent of mapped location flags."""
    stats=robbery_stats(save)
    if stats is None:return {}
    duplicates=category_views.duplicate_stat_keys(stats)
    root=fl.payload(stats.txt,fl.STATS)
    if info is None:
        try:info=r.read(save.orig)
        except (fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError):info={}
    mapped={row['type']:row for row in info.get('types',[])}
    type_map={q:(kind,label) for kind,(q,_,label) in r.ALL_TYPES.items() if kind!='kiosk'}
    output={}
    for key,(base,quals) in r.LINE_SUMS.items():
        aggregate_base,aggregate_qual=r.LINES[key][2]
        aggregate=verified_counter(stats,duplicates,aggregate_base,aggregate_qual)
        members=[]
        for qual in quals:
            kind,label=type_map[qual];row=mapped.get(kind,{})
            value=verified_counter(stats,duplicates,base,qual)
            if key=='vaults':flags=row.get('vaultsHit');consistent=row.get('vaultConsistent');hint=''
            else:
                flags=row.get('fullyHit');consistent=row.get('consistent');hint=''
                if kind=='convenience' and flags is not None:
                    kiosks=row.get('kiosksFullyHit',0);flags+=kiosks
                    if kiosks:hint=f'{kiosks} kiosk flags included'
                if kind=='fastfood':hint='Story montage credit may lack a location flag'
            members.append(dict(label=label,counter=value,flags=flags,consistent=consistent if value is not None else None,hint=hint))
        total=sum(x['counter'] for x in members) if all(x['counter'] is not None for x in members) else None
        signature=dict(key=key,aggregate=aggregate,members=[x['counter'] for x in members])
        path=_stat_path(root,stats.row(aggregate_base,aggregate_qual)) if aggregate is not None else None
        flags_known=all(x['consistent'] is not None for x in members)
        output[key]=dict(members=members,total=total,aggregate=aggregate,flagsConsistent=all(x['consistent'] for x in members) if flags_known else None,
            control=dict(path=path,expected=signature,value=total) if path and total is not None and total!=aggregate and 0<=total<=fl.M32 else None)
    return output


def plan_completion_sums(save,changes,error):
    picks=[c for c in changes if 'robberySum' in c]
    if not picks:return {}
    audits=completion_group_audit(save);planned={}
    for c in picks:
        signature=c['robberySum'];key=signature.get('key') if isinstance(signature,dict) and isinstance(signature.get('key'),str) else None
        audit=audits.get(key,{});control=audit.get('control')
        if (not control or key in planned or signature!=control['expected'] or c.get('mode') is not None or c['section']!='0635cbd9' or c['path']!=control['path'] or
                type(c['expected']) is not int or c['expected']!=audit['aggregate'] or type(c['value']) not in (int,str) or str(c['value'])!=str(control['value'])):
            raise error('stale_field','Review the robbery category sum again. A saved counter may have changed.')
        planned[key]=signature
        if sum(1 for other in changes if other.get('section')=='0635cbd9' and other['path']==control['path'])!=1:
            raise error('bad_request','Choose one edit for the robbery aggregate.')
    return planned


def verify_completion_sums(save,planned,error):
    if not planned:return
    audits=completion_group_audit(save)
    for key,signature in planned.items():
        audit=audits.get(key,{})
        if [m['counter'] for m in audit.get('members',[])]!=signature['members'] or audit.get('aggregate')!=sum(signature['members']):
            raise error('stale_field','Another edit changed a member of the robbery category sum. Apply those edits separately.')


def location_flags(save):
    """Only trust flags from one well-formed Discovery section."""
    if sum(entry[0] == r.SEC_DISC for entry in save.ents) == 1:
        try:
            return r._flagstate(save.text(r.SEC_DISC))
        except (fl.money.SaveError, ValueError, TypeError, KeyError, IndexError):
            pass
    return None


def review_counts(raw, stats):
    """Keep the verified stats, saved location flags, and story rows independent."""
    flags = None
    try:
        save = fl.Save(raw)
        location_data = location_flags(save)
        if location_data is not None:
            flags = location_data[2]
        if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
            stats = None
    except (fl.money.SaveError, ValueError, TypeError, KeyError, IndexError):
        stats = None

    repeated = category_views.duplicate_stat_keys(stats) if stats is not None else set()
    counts = {}
    for tab, (label, total) in PAGES.items():
        qual = qualifier(tab)
        counts[tab] = dict(tab=tab, label=label, total=total,
                           counter=verified_counter(stats, repeated, r.FULLYHIT, qual) if total is not None else None,
                           robbed=verified_counter(stats, repeated, "robbed", qual), mapped=0,
                           recorded=0 if flags is not None else None, full=0 if flags is not None else None,
                           story=int(tab in r.MONTAGE))
    for key, tab, *_ in r.LOCATIONS:
        if tab not in counts:
            continue
        row = counts[tab]
        row["mapped"] += 1
        if flags is not None and key in flags:
            row["recorded"] += 1
            row["full"] += bool(flags[key][2] & r.FULL)
    return list(counts.values())


def bank_records(stats, duplicates, root, tab):
    if tab not in BANK_RECORDS:
        return []
    name, label = BANK_RECORDS[tab]
    owner = fl.hexid(fl.h(name))
    description = "Independent saved Stats records. Editing them leaves the robbery location flags and totals unchanged."
    return [gang_fields.saved_operation_fields(stats, duplicates, root, owner, label, description,
                                               f"/robbery/{tab}/records/{owner}", "940e954d", "robbery")]


def _bank_record_edit(change):
    if change.get("mode") != "robbery" or change.get("section") != "940e954d":
        return None
    match = BANK_RECORD_PATH.fullmatch(change["path"])
    if match is None:
        return None
    tab, ident, scalar, slot, _ = match.groups()
    if tab not in BANK_RECORDS or fl.hexid(fl.h(BANK_RECORDS[tab][0])) != ident:
        return None
    if scalar and scalar not in gang_fields.SAVED_OPERATION_SCALARS:
        return None
    return tab, scalar or slot


def check_bank_records_batch(save, changes, error):
    if len(changes) < 2:
        return
    selected = set()
    for change in changes:
        record = _bank_record_edit(change)
        if record:
            if record in selected:
                raise error("bad_request", "Choose one bank record edit, or one edit for a paired item key and Taken flag.")
            selected.add(record)
    if not selected or not any(c.get("mode") is None for c in changes):
        return
    stats = robbery_stats(save)
    if stats is None:
        return
    duplicates = category_views.duplicate_stat_keys(stats)
    root = fl.payload(stats.txt, fl.STATS)
    sources = set()
    for tab in {tab for tab, _ in selected}:
        record = bank_records(stats, duplicates, root, tab)[0]
        for field in record["values"]:
            if field.get("path") and (tab, field["path"].rsplit("/", 1)[-1]) in selected:
                sources.add(field["sourcePath"])
        for slot in record["slotRecords"]:
            if (tab, str(slot["slot"])) in selected:
                sources.update(control["sourcePath"] for control in (slot["item"], slot["takenControl"])
                               if control.get("sourcePath"))
    for change in changes:
        if change.get("mode") is not None:
            continue
        prefix, _, index = change["path"].rpartition("/")
        if (int(change["section"], 16) & fl.M32 == fl.STATS and index.isdecimal()
                and f"{prefix}/{int(index)}" in sources):
            raise error("bad_request", "Apply the raw bank record separately from its direct edit.")


def _update_bank_record(editor, save, path, value, expected, error):
    section = "940e954d"
    if _bank_record_edit(dict(mode="robbery", section=section, path=path)) is None:
        raise error("not_editable", "This path does not match a verified bank record.")
    tab, ident, key, slot, member = BANK_RECORD_PATH.fullmatch(path).groups()
    name = BANK_RECORDS[tab][1]
    stats = robbery_stats(save)
    if stats is None:
        raise error("not_editable", "The saved bank records are unavailable.")
    if slot is not None:
        return gang_fields.update_saved_slot(editor, save, stats, section, path, ident, int(slot),
                                             name, member == "taken", value, expected, error)

    base, kind, label = gang_fields.SAVED_OPERATION_SCALARS[key]
    owner = int(ident, 16)
    duplicate_keys = category_views.duplicate_stat_keys
    record = gang_fields.verified_total(stats, duplicate_keys(stats), base, 0, kind, owner=owner)
    if not record:
        raise error("not_editable", "The saved bank record is missing or ambiguous.")
    current = record["value"]
    if type(expected) is not type(current) or expected != current:
        raise error("stale_field", "Reload the bank record to confirm its saved value.")
    if kind == "bool":
        if type(value) is not bool:
            raise error("bad_value", "Use the saved flag checkbox.")
        new = value
    else:
        if type(value) not in (str, int) or re.fullmatch(r"[0-9]+", str(value)) is None:
            raise error("bad_value", "Enter a nonnegative whole number.")
        if len(str(value)) > 10 or int(value) > fl.savedit.TYPE_RANGE[kind][1]:
            raise error("out_of_range", "Counter outside the saved integer range.")
        new = int(value)
    if new == current:
        return {"changed": False, "value": new}
    caption = f"{name} · {label}"
    if not stats.set(base, 0, new, caption, owner):
        raise error("not_editable", "The saved bank record is unavailable.")
    text, log = stats.apply()
    if len(log) != 1 or log[0]["what"] != "stat":
        raise error("write_failed", "The bank edit affected another saved record.")
    save.set_text(fl.STATS, text)
    built = save.build()
    verified = robbery_stats(fl.Save(built))
    result = gang_fields.verified_total(verified, duplicate_keys(verified), base, 0, kind, owner=owner) if verified else None
    if not result or result["value"] != new:
        raise error("write_failed", "The edited bank record could not be verified.")
    editor._commit(built, section, path, caption, current, new)
    return {"changed": True, "value": new, "history": editor._history[-1]}


def fields(save, tab):
    """Build the UI and the write allowlist from the same save."""
    title, total = PAGES[tab]
    stats = robbery_stats(save)
    repeated = category_views.duplicate_stat_keys(stats) if stats is not None else set()
    def amount(base, key):
        return verified_counter(stats, repeated, base, key)
    qual = qualifier(tab)
    location_data = location_flags(save)
    flags = location_data[2] if location_data is not None else None
    targets = {}

    def cell(key, label, value, target, unit=""):
        path = f"/robbery/{tab}/{key}"
        if value is None:
            return dict(label=label, value="—", type="string", readOnly=True)
        targets[path] = (target, value, label)
        field = dict(label=label, value=value, type="boolean" if type(value) is bool else "integer",
                     mode="robbery", section="940e954d", path=path, unit=unit)
        if type(value) is int:
            field["gameType"] = counter_type(target[0])
        return field

    menu = [dict(label="Counters", description=title, values=[
        cell(str(base), label, amount(base, qual), (base, qual), "money" if base == "robbedcashvalue" else "")
        for base, label in counters(tab)])]
    details = []
    root = fl.payload(stats.txt, fl.STATS) if stats is not None else None
    menu[0]["bankRecords"] = bank_records(stats, repeated, root, tab)
    if stats is not None:
        for group, group_name, group_qual, scope in detail_groups(tab):
            detail_rows = []
            for name, specs in detail_counters(tab, group):
                values = []
                for base, column in specs:
                    value = amount(base, group_qual)
                    if value is None:
                        continue
                    item = cell(f"details/{group}/{base}", column, value, (base, group_qual),
                                "money" if base == "robbedcashvalue" else "")
                    source = stats.row(base, group_qual)
                    storage = source["group"]
                    nested = "$data/" if isinstance(root[storage][fl.savedit.K_VAL], dict) else ""
                    item["sourcePath"] = f"/{fl.CODE}/{fl.key(fl.STATS)}/{storage}/{fl.savedit.K_VAL}/{nested}{source['row']}"
                    item["robberyDetail"] = True
                    values.append(item)
                if values:
                    detail_rows.append(dict(label=name, description=group_name, sectionName=title, values=values,
                                            robberyDetail=True))
            if detail_rows:
                details.append(dict(id=group, label=group_name, scope=scope, rows=detail_rows))
    menu[0]["robberyDetails"] = details
    def branch_counts(h):
        values = [cell(f"{h:08x}/count", "Robberies", amount("robbed", h), ("robbed", h))]
        visits = amount("numvisits", h)
        if visits is not None:
            visit=cell(f"{h:08x}/visits", "Visits", visits, ("numvisits", h))
            visit["sourcePath"]=gang_fields.source_path(root,stats.row("numvisits",h))
            values.append(visit)
        return values

    if tab == DETAIL_HOME:
        extra = []
        for key, label, category in EXTRA_BRANCHES:
            entry = flags.get(key) if flags is not None else None
            values = [dict(label=name, value=bool(entry[2] & mask) if entry else "Unknown",
                           type="boolean" if entry else "string", readOnly=True) for name, mask in BITS.items()]
            for base, suffix, name in (("robbed", "count", "Robberies"), ("numvisits", "visits", "Visits")):
                count = amount(base, key)
                if count is not None:
                    counter = cell(f"{key:08x}/{suffix}", name, count, (base, key))
                    counter["sourcePath"] = gang_fields.source_path(root, stats.row(base, key))
                    values.append(counter)
            extra.append(dict(label=label, description=category, sectionName="Extra branches", values=values,
                              hasLocationFlag=entry is not None, robberyKey=f"{tab}/{key:08x}"))
        menu[0]["extraBranches"] = extra

    rows = []
    full = missing = 0
    for h, kind, name, _, tags in r.LOCATIONS:
        if kind != tab:
            continue
        entry = flags.get(h) if flags is not None else None
        bits = entry[2] if entry else 0
        full += bool(bits & r.FULL)
        desc = DETAILS[h]
        if flags is None:
            desc = " · ".join(filter(None, [desc, "Location flag unavailable"]))
        elif not entry:
            missing += 1
            desc = " · ".join(filter(None, [desc, "No location flag"]))
        values = []
        for label, mask in BITS.items():
            if mask == r.VAULT and tab not in r.BANK_TYPES:
                continue
            # The game dropped synthetic fast-food entries on reload. Only patch existing ones.
            value = bool(bits & mask) if flags is not None and (entry or tab in r.TYPES) else None
            values.append(cell(f"{h:08x}/{mask}", label, value, (None, h, mask)))
        values.extend(branch_counts(h))
        rows.append(dict(label=name, description=desc, sectionName=title, values=values,
                         inferred="inferred" in tags, hasLocationFlag=bool(entry), robberyKey=f"{tab}/{h:08x}"))
    mapped = len(rows)
    story = int(tab in r.MONTAGE)
    if story:
        h, name = r.MONTAGE[tab]
        rows.append(dict(label=name, description="Story event", sectionName=title, values=branch_counts(h),
                         hasLocationFlag=False, robberyKey=f"{tab}/{h:08x}"))
    summary = ""
    if total:
        counter = amount(r.FULLYHIT, qual)
        menu[0]["locationCoverage"] = dict(
            counter=counter, target=total, mapped=mapped, story=story,
            unmapped=max(0, total-mapped-story), vaultTarget=VAULTS.get(tab),
            flagged=full if flags is not None else None,
            missing=missing if flags is not None else None)
        summary = (f"Fully hit counter · {counter if counter is not None else '—'} / {total}"
                   f" · {mapped} locations mapped")
        summary += " · Location flags unavailable" if flags is None else f" · {full} fully hit flags"
        if total > mapped + story:
            summary += f" · {total - mapped - story} unmapped"
        if missing:
            summary += f" · {missing} without a saved location flag"
        if story:
            summary += " · 1 story location (counters only)"
    if tab in VAULTS:
        summary += f" · In-game vault target {VAULTS[tab]}"
    return rows, menu, summary, targets


def check_extra_branch_batch(save, changes, error):
    selected = {c["path"] for c in changes if c.get("mode") == "robbery"
                and c.get("section") == "940e954d" and c["path"] in EXTRA_BRANCH_COUNT_PATHS}
    aliases = [c["path"] for c in changes if str(c.get("section", "")).lower().removeprefix("0x") == "0635cbd9"]
    if not selected or not aliases:
        return

    def parts(path):
        return tuple((part.lstrip("0") or "0") if part.isascii() and part.isdecimal() else part
                     for part in path.split("/"))

    rows = fields(save, DETAIL_HOME)[1][0]["extraBranches"]
    sources = [parts(field["sourcePath"]) for row in rows for field in row["values"]
               if field.get("path") in selected]
    for path in aliases:
        other = parts(path)
        if any(other == source[:len(other)] or source == other[:len(source)] for source in sources):
            raise error("bad_request", "Choose one edit for this saved branch counter.")


def update(editor, section, path, value, expected, error):
    parts = path.split("/")
    if section == "940e954d" and len(parts) == 5 and parts[:3] == ["", "robbery", "history"]:
        save = fl.Save(editor.working_path.read_bytes())
        return _update_history(editor, save, path, parts[3], parts[4], value, expected, error)
    if section == "940e954d" and len(parts) >= 4 and parts[:2] == ["", "robbery"] and parts[3] == "records":
        return _update_bank_record(editor, fl.Save(editor.working_path.read_bytes()), path, value, expected, error)
    if section != "940e954d" or len(parts) < 4 or parts[2] not in PAGES:
        raise error("bad_value", "Invalid robbery field")
    tab = parts[2]
    save = fl.Save(editor.working_path.read_bytes())
    rows, menu, _, targets = fields(save, tab)
    if path not in targets:
        raise error("not_editable", "Missing robbery record")
    target, current, label = targets[path]
    detail_rows = [row for group in menu[0]["robberyDetails"] for row in group["rows"]]
    row = next(row for row in rows + menu + detail_rows + menu[0].get("extraBranches", [])
               if any(v.get("path") == path for v in row["values"]))
    owner = f'{row["description"]} · {row["label"]}' if row.get("robberyDetail") else row["label"]
    label = f"{PAGES[tab][0]} · {owner} · {label}"
    if type(current) is bool:
        if type(value) is not bool or type(expected) is not bool:
            raise error("bad_value", "Use the location checkbox")
    else:
        if type(value) not in (str, int) or type(expected) not in (str, int):
            raise error("bad_value", "Use a whole number")
        value = editor._coerce(value, current)
        expected = editor._coerce(expected, current)
        low, high = fl.savedit.TYPE_RANGE[counter_type(target[0])]
        if not low <= value <= high:
            raise error("bad_value", f"Enter a counter from {low} to {high}")
    if current != expected:
        raise error("stale_field", "Reload the robbery table before editing")
    if current == value:
        return {"changed": False, "value": value}
    if target[0] is None:
        _, h, mask = target
        text = save.text(r.SEC_DISC)
        _, end, flags = r._flagstate(text)
        if h in flags:
            a, z, bits = flags[h]
            replacement = str(bits | mask if value else bits & ~mask).encode()
        else:
            a = z = end - 1
            replacement = (b"," if flags else b"") + r._entry(h, mask)
        save.set_text(r.SEC_DISC, text[:a] + replacement + text[z:])
    else:
        stats = fl.Stats(save.text(fl.STATS))
        if not stats.set(*target, value, label):
            raise error("not_editable", "Missing robbery counter")
        save.set_text(fl.STATS, stats.apply()[0])
    built = save.build()
    if fields(fl.Save(built), tab)[3][path][1] != value:
        raise error("write_failed", "Robbery verification failed")
    editor._commit(built, section, path, label, current, value)
    return {"changed": True, "value": value, "history": editor._history[-1]}


def stage_location_bulk(editor, edits, error):
    """Apply verified branch flags and rising counts in one save rebuild."""
    if not edits:
        return
    original = editor.working_path.read_bytes()
    save = fl.Save(original)
    locations = location_flags(save)
    flags = locations[2] if locations is not None else {}
    stats = robbery_stats(save)
    targets, flag_values, stat_values, before, after = {}, {}, {}, {}, {}
    touched_bits = set()
    create_allowed = {owner for owner, tab, _, _, tags in r.LOCATIONS if tab in r.TYPES and "inferred" not in tags}
    for edit in edits:
        path, value, expected = (edit[key] for key in ("path", "value", "expected"))
        match = re.fullmatch(r"/robbery/([^/]+)/[0-9a-f]{8}/(count|visits|\d+)", path)
        if edit["section"] != "940e954d" or not match or match[1] not in PAGES or path in before:
            raise error("bad_value", "Choose a verified robbery location field once.")
        tab = match[1]
        if tab not in targets:
            targets[tab] = fields(save, tab)[3]
        if path not in targets[tab]:
            raise error("not_editable", "The saved robbery location field is unavailable.")
        target, current, label = targets[tab][path]
        if type(expected) != type(current) or expected != current:
            raise error("stale_field", "Reload the robbery locations before applying.")
        if target[0] is None:
            _, owner, mask = target
            if type(value) is not bool or (owner, mask) in touched_bits:
                raise error("bad_value", "Choose one Boolean value for each saved location flag.")
            if owner not in flags and (edit.get("robberyCreate") is not True or owner not in create_allowed or not value):
                raise error("not_editable", "Confirm creating a verified location record before setting its flags.")
            touched_bits.add((owner, mask))
            bits = flag_values.get(owner, flags.get(owner, (0, 0, 0))[2])
            flag_values[owner] = bits | mask if value else bits & ~mask
        else:
            if type(value) is not int or not current <= value <= 4294967295:
                raise error("bad_value", "Use a branch count from the saved value to 4,294,967,295.")
            if not stats or target in stat_values or not stats.set(*target, value, label):
                raise error("not_editable", "Choose one edit for each saved branch count.")
            stat_values[target] = value
        before[path], after[path] = current, value
    if flag_values:
        text = save.text(r.SEC_DISC)
        additions = [r._entry(owner, bits) for owner, bits in flag_values.items() if owner not in flags]
        if additions:
            end = locations[1] - 1
            text = text[:end] + (b"," if flags else b"") + b",".join(additions) + text[end:]
        spans = sorted((flags[owner][:2], bits) for owner, bits in flag_values.items() if owner in flags)
        for (start, end), bits in reversed(spans):
            text = text[:start] + str(bits).encode("ascii") + text[end:]
        save.set_text(r.SEC_DISC, text)
    if stat_values:
        save.set_text(fl.STATS, stats.apply()[0])
    if before == after:
        return
    built = save.build()
    checked = fl.Save(built)
    current_flags = location_flags(checked)[2] if flag_values else {}
    current_stats = robbery_stats(checked) if stat_values else None
    if (checked.secs != save.secs or any(current_flags[owner][2] != bits for owner, bits in flag_values.items())
            or any(current_stats.value(*target) != value for target, value in stat_values.items())):
        raise error("write_failed", "The robbery location batch could not be verified.")
    editor._commit(built, "940e954d", "/robbery/locations", "Robbery locations", before, after)


def _standalone_edit(event):
    if event.get("section") == "batch":
        review, children = event.get("review", {}), event.get("to")
        if (review.get("standaloneRobbery") is not True or review.get("preset") != [] or review.get("rewards") != []
                or not isinstance(children, list) or len(children) != 1):
            return None
        event = children[0]
    if (event.get("section") == "940e954d" and type(event.get("from")) is int
            and type(event.get("to")) is int):
        return event


def _replayed_counter(before, after, target, edit):
    replay = fl.Save(before.orig)
    stats = fl.Stats(replay.text(fl.STATS))
    if not stats.set(*target, edit["to"], edit["label"]):
        return False
    text, log = stats.apply()
    if len(log) != 1:
        return False
    replay.set_text(fl.STATS, text)
    return replay.build() == after.orig


def _revert_metadata(editor, before, after, rows):
    """Prove a single counter edit against the active session's committed checkpoints."""
    paths = {row["target"]: row["tab"] for row in rows
             if row.get("group") in ("Robbery totals", "Robbery counts") and row.get("tab") in PAGES}
    if not paths or getattr(editor, "_staging", False) or after != editor._save.orig:
        return {}
    history, checkpoints = tuple(editor._history), tuple(editor._undo_stack)
    if not history or len(history) != len(checkpoints) or zlib.decompress(checkpoints[0]) != before:
        return {}

    standalone = defaultdict(list)
    for i, event in enumerate(history):
        edit = _standalone_edit(event)
        if edit and edit["path"] in paths:
            standalone[edit["path"]].append((i, edit))
    if not standalone:
        return {}

    left, right = fl.Save(before), fl.Save(after)
    metadata, candidates = {}, {}
    montage = {location for location, _ in r.MONTAGE.values()}
    for tab in {paths[path] for path in standalone}:
        _, _, _, original = fields(left, tab)
        locations, menu, _, current = fields(right, tab)
        for owner in locations + menu + menu[0].get("extraBranches", []):
            for item in owner["values"]:
                path = item.get("path")
                if path not in standalone or item["type"] != "integer" or path not in original:
                    continue
                target, now, _ = current[path]
                old_target, prior, _ = original[path]
                if (target != old_target or type(prior) is not int or target[1] in montage or prior == now):
                    continue
                edits = standalone[path]
                if len(edits) > 1:
                    metadata[path] = dict(revertBlocked="This field was edited more than once.")
                    continue
                i, edit = edits[0]
                if (edit["from"], edit["to"]) == (prior, now):
                    candidates[path] = (target, item, prior, i, edit)

    previous = left
    previous_text = left.text(fl.STATS)
    stats = fl.Stats(previous_text)
    repeated = category_views.duplicate_stat_keys(stats)
    for i, event in enumerate(history):
        if not candidates:
            break
        checkpoint = fl.Save(zlib.decompress(checkpoints[i + 1])) if i + 1 < len(checkpoints) else right
        if sum(entry[0] == fl.STATS for entry in checkpoint.ents) != 1:
            return metadata
        text = checkpoint.text(fl.STATS)
        if event.get("section") == "batch" and not _standalone_edit(event):
            children = event.get("to")
            if (text != previous_text or not isinstance(children, list)
                    or any(child.get("section") in ("0635cbd9", "batch") or child.get("path") in candidates
                           for child in children)):
                return metadata
        if text != previous_text:
            stats = fl.Stats(text)
            repeated = category_views.duplicate_stat_keys(stats)
        for path, (target, item, prior, index, edit) in list(candidates.items()):
            wanted = prior if i < index else item["value"]
            if verified_counter(stats, repeated, *target) != wanted:
                del candidates[path]
            elif i == index and (
                    (event.get("section") == "batch" and event.get("from") != sha256(previous.orig).hexdigest())
                    or not _replayed_counter(previous, checkpoint, target, edit)):
                del candidates[path]
        previous, previous_text = checkpoint, text

    metadata.update({path: dict(revert=dict(item=item, value=str(prior)))
                     for path, (_, item, prior, _, _) in candidates.items()})
    return metadata


def with_revert_metadata(editor, before, after, progress):
    try:
        metadata = _revert_metadata(editor, before, after, progress["rows"])
    except (zlib.error, fl.money.SaveError, ValueError, TypeError, KeyError, IndexError, AttributeError):
        return progress
    if not metadata:
        return progress
    return dict(progress, rows=[dict(row, **metadata[row["target"]]) if row.get("target") in metadata else row
                                for row in progress["rows"]])
