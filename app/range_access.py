"""Classify saved shooting access independently of editable totals."""


def medal_labels(courses):
    import activities2 as act
    labels={act.ST:"Overall","griffin":"Griffin","rodgers":"Rodgers"}
    labels.update({c["range"]:c["rangeLabel"] for c in courses})
    names={base:act.MEDALS[n].title() for base,n in act.MEDAL_BASES}
    names[act.TOTAL_MEDALS]="Total medals"
    def label(base,q,owner):
        return labels[owner]+(" · "+q.title() if q else "")+" · "+names[base]
    return label


def medal_audit(stats):
    """Keep the saved discrepancies independent of possible medal edits."""
    import activities2 as act
    import category_views as cv
    import featurelib as fl
    duplicates=cv.duplicate_stat_keys(stats)
    def valid(base,q,owner,kind):
        key=(fl.h(base),fl.h(q) if q else 0,fl.h(owner))
        record=stats.row(base,q,owner)
        return record and record["type"]==kind and key not in duplicates

    courses=act._read_shootingranges(stats)["items"]
    levels={}
    display=medal_labels(courses)
    for c in courses:
        owner,tier,m=c["range"],c["tier"],c["medal"]
        if type(m) is not int or m not in range(5) or not valid("highestmedal",tier,owner,"u8"):
            return None
        levels[owner,tier]=m
    expected=act._medal_counts(levels)
    issues={}
    for key,n in expected.items():
        base,q,owner=key
        value=stats.value(*key) if valid(*key,"u32") else None
        if type(value) is int and value==n:
            continue
        label=display(*key)
        issues[key]=f"{label} · saved {value if value is not None else 'unknown'}, counted {n}"
    return courses, levels, expected, issues


def medal_issues(stats):
    """Only block target medals that would write a disputed linked counter."""
    import activities2 as act
    result = medal_audit(stats)
    if result is None:
        return None
    courses, levels, expected, issues = result
    blocked={}
    if issues:
        for c in courses:
            for target in (2,3,4):
                if target==c["medal"]:
                    continue
                updated=act._medal_counts({**levels,(c["range"],c["tier"]):target})
                reasons=[text for key,text in issues.items() if updated[key]!=expected[key]]
                if reasons:
                    blocked.setdefault(c["id"],{})[target]=reasons
    return blocked


def unique(stats,duplicates,base,q,owner,kind):
    import featurelib as fl
    row=stats.row(base,q,owner)
    return bool(row and row["type"]==kind and (fl.h(base),fl.h(q),fl.h(owner)) not in duplicates)


def classify(stats, venue, course, tier, duplicates=None):
    if duplicates is None:
        import category_views as cv
        duplicates=cv.duplicate_stat_keys(stats)
    if not all(unique(stats,duplicates,"unlocked",q,owner,"bool")
               for q,owner in ((0,venue),(0,course),(tier,course))):
        return "unknown"
    site = stats.value("unlocked", 0, venue)
    parent = stats.value("unlocked", 0, course)
    flag = stats.value("unlocked", tier, course)
    if not all(type(v) is bool for v in (site, parent, flag)):
        return "unknown"
    if (parent and not site) or (flag and not parent):
        return "unknown"
    if not flag:
        return "locked"
    if not unique(stats,duplicates,"timescompleted",tier,course,"u32"):
        return "unknown"
    count = stats.value("timescompleted", tier, course)
    if type(count) is not int or count < 0:
        return "unknown"
    return "played" if count else "unplayed"


def conflicts(save, changes):
    """Review only explicitly edited results against the final staged flags."""
    import activities2 as act
    import featurelib
    targets = {c["path"].split("/", 2)[-1] for c in changes
               if c.get("mode") in ("range_medal", "range_completed") and int(c["value"]) > 0}
    if not targets:
        return []
    stats = featurelib.Stats(save.text(featurelib.STATS))
    warnings = []
    for venue, course, tier in act._courses():
        if f"{course}/{tier}" not in targets:
            continue
        state = classify(stats, venue, course, tier)
        if state == "played":
            continue
        label = act.RANGE_LABELS[course[len(venue):-len("range")]]
        reason = {"unplayed": "no finishes", "locked": "locked",
                  "unknown": "missing or conflicting access or finish records"}[state]
        warnings.append(f"{venue.title()} · {label} · {tier.title()} · {reason}")
    return warnings
