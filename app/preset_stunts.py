"""Conservative, completion-only stunt groups. No reward, run or challenge writes."""
import category_views
import checklist
import featurelib as fl
import savedit
from editor import EditorError

LABELS = {"stuntjumps":"Stunt jumps", "basejumps":"BASE jumps",
          "underthebridge":"Under the bridges", "knifeflights":"Knife flights"}
TABS = {"stuntjumps":"jumps", "basejumps":"base", "underthebridge":"bridges", "knifeflights":"knife"}
TYPES = {"found":"bool", "completionstate":"u8", "numtimescompleted":"u32",
         "numfound":"int32", "uniquestuntscompleted":"int16", "stuntscompleted":"u32",
         "totalprogressmade":"float"}


def _verified_values(text):
    """Resolve story stats uniquely. The engine's stunt index keeps the last duplicate."""
    try:
        stats = fl.Stats(text)
        story = fl.h(fl.STORY)
        owners = stats.tables["owner"]
        if not owners or owners[0] != story or owners.count(story) != 1:
            return lambda base, key: None
        repeated = category_views.duplicate_stat_keys(stats)
    except (fl.money.SaveError, ValueError, TypeError, KeyError, IndexError, AttributeError):
        return lambda base, key: None

    def value(base, key):
        row = stats.row(base, key)
        kind = TYPES[base]
        if not row or row["type"] != kind or (fl.h(base), fl.h(key), story) in repeated:
            return None
        saved = row["value"]
        if kind == "bool":
            return saved if type(saved) is bool else None
        if kind == "float":
            return saved if type(saved) in (int, float) and 0 <= saved <= 100 else None
        if type(saved) is not int:
            return None
        if base == "completionstate":
            return saved if saved in (0, 1, 3) else None
        low, high = savedit.TYPE_RANGE[kind]
        return saved if low <= saved <= high else None

    return value


def jump_count(text):
    """Count verified jump completions, independently of discovery and run counters."""
    value = _verified_values(text)
    states = [value("completionstate", k) for k in savedit.STUNT_KINDS["stuntjumps"]]
    return None if None in states else sum(state in (1, 3) for state in states)


def inspect(text):
    val = _verified_values(text)
    groups = []
    unique = repeats = 0
    consistent = True
    for q, name in LABELS.items():
        keys = savedit.STUNT_KINDS[q]
        rows = [(k,val("found",k),val("completionstate",k),val("numtimescompleted",k)) for k in keys]
        done = sum(s in (1,3) for _,_,s,_ in rows)
        unknown = sum(s is None for _,_,s,_ in rows)
        found = None if any(f is None for _,f,_,_ in rows) else sum(f is True for _,f,_,_ in rows)
        played = None if any(n is None for _,_,_,n in rows) else sum(n for _,_,_,n in rows)
        unique += done
        if played is not None:
            repeats += played
        valid = all(f is not None and s is not None and n is not None and ((not s and n==0) or (s and f and n>0))
                    for _,f,s,n in rows)
        differences = []
        if unknown:
            differences.append(dict(tab=TABS[q],text=f"{name} · {unknown} unknown results"))
        for key, label, actual in (("numfound","Discovered",found),
                                   ("uniquestuntscompleted","Completed",None if unknown else done),
                                   ("stuntscompleted","Total runs",played)):
            stored = val(key, q)
            valid &= actual is not None and stored == actual
            if actual is None:
                if key != "uniquestuntscompleted":
                    differences.append(dict(tab=TABS[q],label=label,text=f"{name} · {label} · records unverified"))
            elif stored is None:
                differences.append(dict(tab=TABS[q],label=label,text=f"{name} · {label} · counter unverified"))
            elif stored != actual:
                differences.append(dict(tab=TABS[q],label=label,text=f"{name} · {label} · {actual} in records, {stored} on counter"))
        if q in savedit.STUNT_COUNTIES:
            kind, limits = savedit.STUNT_COUNTIES[q]
            counties = [val("uniquestuntscompleted",kind+c+"countylocations") for c in limits]
            valid &= all(type(v) is int and 0<=v<=limit for v,limit in zip(counties,limits.values())) and sum(counties)==done
        consistent &= valid
        groups.append(dict(name=name,key=q,saved=done,total=len(keys),unknown=unknown,differences=differences,
                           missing=[f"{k:08x}" for k,_,s,_ in rows if s==0]))
    pct = val("totalprogressmade","totalstunts")
    overall = val(*checklist.OVERALL)
    pcts = {ln["key"]:val(checklist.TP,ln["qual"]) for ln in checklist.LINES}
    consistent &= (unique==val("uniquestuntscompleted","totalstunts") and repeats==val("stuntscompleted","totalstunts")
                   and pct is not None and abs(pct-min(100,unique*100/savedit.STUNTS_FOR_100))<.0001
                   and overall is not None and None not in pcts.values()
                   and abs(overall-checklist.overall_of(pcts))<.0001)
    for g in groups:
        g["reason"] = ("Already complete" if g["saved"]==g["total"] else
                       "" if consistent else "Stunt records and linked totals need review")
    return groups


def apply(raw, kinds):
    save = fl.Save(raw)
    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        raise EditorError("protected","Stunt stats unavailable. Preview again.")
    text = save.text(fl.STATS)
    groups = [g for g in inspect(text) if g["key"] in kinds and not g["reason"]]
    if len(groups)!=len(kinds):
        raise EditorError("protected","Stunt choices changed. Preview again.")
    picks = [k for g in groups for k in g["missing"]]
    edits = savedit.stunt_edits(text,[],picks=picks)
    ref = savedit._stunt_index(text)
    permitted = {}
    def allow(base, key, new):
        record = ref(base,key)
        if record and record["value"] != new:
            permitted[record["group"],record["row"]] = new
    for g in groups:
        q = g["key"]
        for key in g["missing"]:
            for base,target in (("found",True),("completionstate",1),("numtimescompleted",1)):
                allow(base,int(key,16),target)
        allow("numfound",q,g["total"])
        allow("uniquestuntscompleted",q,g["total"])
        allow("stuntscompleted",q,ref("stuntscompleted",q)["value"]+len(g["missing"]))
        if q in savedit.STUNT_COUNTIES:
            kind, limits = savedit.STUNT_COUNTIES[q]
            for county,n in limits.items():
                allow("uniquestuntscompleted",kind+county+"countylocations",n)
    for base in ("uniquestuntscompleted","stuntscompleted"):
        allow(base,"totalstunts",ref(base,"totalstunts")["value"]+len(picks))
    count=ref("uniquestuntscompleted","totalstunts")["value"]+len(picks)
    percent=round(min(100,count*100/savedit.STUNTS_FOR_100),6)
    if abs(ref("totalprogressmade","totalstunts")["value"]-percent)>.00001:
        allow("totalprogressmade","totalstunts",percent)
    if {(r["group"],r["row"]):r["newValue"] for r in edits}!=permitted:
        raise EditorError("protected","Unexpected stunt counter change.")
    updated,log = savedit._apply_stats(text,edits)
    if len(log)!=len(permitted):
        raise EditorError("protected","Unexpected additional stats.")
    stats=fl.Stats(updated)
    prior=stats.value(*checklist.OVERALL)
    if abs(checklist.overall(stats)-prior)>.00001:
        checklist.refresh_overall(stats)
        updated=stats.apply()[0]
    final=fl.Stats(updated).value(*checklist.OVERALL)
    if final<prior or any(g["saved"]!=g["total"] for g in inspect(updated) if g["key"] in kinds):
        raise EditorError("protected","Stunt count verification failed.")
    save.set_text(fl.STATS,updated)
    return save.build(),[f"{g['name']} · {g['saved']} → {g['total']}" for g in groups]+[
        f"Unique stunts · {count-len(picks)} → {count}",f"Game completion · {prior:.2f}% → {final:.2f}%"]

