"""Direct, independent shooting range counters at verified record identities."""

import activities2 as act
import category_views as cv
import featurelib as fl


MODE = "range_counter"


def stage_results(stage, changes, error):
    """Write a page of course results with one Stats rebuild. Mixed edits use the normal writer."""
    import range_access
    if len(changes) < 2:
        return False
    if any(c.get("section") != "0635cbd9" or c["mode"] not in (None, "range_completed", "range_medal")
           for c in changes):
        return False
    save = fl.Save(stage.working_path.read_bytes())
    stats = fl.Stats(save.text(fl.STATS))
    repeated = cv.duplicate_stat_keys(stats)
    audit = range_access.medal_audit(stats)
    if audit is None:
        return False
    _, levels, before, issues = audit
    blocked = range_access.medal_issues(stats)
    root = cv.StatFields(stage).root
    paths, groups = {}, {}
    types = dict(bestscore="int32", recentscore="int32", shots="u32",
                 hits="u32", accuracy="float", bullseyes="int32")
    for venue, course, tier in act._courses():
        name = act.course_id(course,tier)
        paths["range_medal","/medal/"+name] = ("highestmedal",tier,course)
        finish = ("timescompleted",tier,course)
        if not range_access.unique(stats,repeated,*finish,"u32"):
            return False
        paths["range_completed","/completed/"+name] = finish
        for owner in (venue,course):
            groups.setdefault(owner,[]).append(finish)
        for base, kind in types.items():
            key = (base,tier,course)
            if range_access.unique(stats,repeated,*key,kind):
                group,index = stats.where[tuple(map(fl.h,key))]
                paths[None,stage._stat_value_path(root,group,index)] = key
    if any((c["mode"],c["path"]) not in paths for c in changes):
        return False
    edits = {}
    for c in changes:
        key = paths[c["mode"],c["path"]]
        base,tier,course = key
        old = stats.value(*key)
        if key in edits or isinstance(c["expected"],bool) or c["expected"] != old:
            raise error("stale_field","Reload the shooting range results before editing.")
        value = stage._coerce(c["value"],old)
        if base == "highestmedal":
            if type(c["value"]) is not int or value not in (2,3,4):
                raise error("bad_value","Choose Bronze, Silver or Gold")
            reasons = blocked.get(act.course_id(course,tier),{}).get(value)
            if reasons:
                raise error("stale_field","Totals differ from course records. "+" · ".join(reasons))
            levels[course,tier] = value
        elif base == "timescompleted" and not 0 <= value <= 4294967295:
            raise error("out_of_range","Invalid shooting range result.")
        elif base in types and not 0 <= value <= {"float":100,"int32":2147483647,"u32":4294967295}[types[base]]:
            return False  # Preserve the individual editor's rules for nonstandard raw data.
        edits[key] = value
    for key,count in act._medal_counts(levels).items():
        if before[key] != count:
            if key in issues:
                raise error("stale_field","Totals differ from course records. "+issues[key])
            edits[key] = count
    for owner,members in groups.items():
        old = sum(stats.value(*k)>0 for k in members)
        new = sum(edits.get(k,stats.value(*k))>0 for k in members)
        if old != new:
            key = ("uniquechallengescompleted",0,owner)
            if not range_access.unique(stats,repeated,*key,"u32") or stats.value(*key) != old:
                raise error("stale_field","Completion totals differ from course records.")
            edits[key] = new
    for (base,tier,owner),value in edits.items():
        if not stats.set(base,tier,value,"Range results",owner):
            raise error("not_editable","Missing course record.")
    save.set_text(fl.STATS,stats.apply()[0])
    built = save.build()
    checked = fl.Stats(fl.Save(built).text(fl.STATS))
    for key,value in edits.items():
        actual = checked.value(*key)
        if (fl.f32(actual) != fl.f32(value) if key[0]=="accuracy" else actual != value):
            raise error("write_failed","Range result verification failed.")
    stage._commit(built,"0635cbd9","/range-results","Shooting range results",None,len(changes))
    return True


OVERALL_VENUE = "rodgers"
MEDALS = tuple((act.MEDALS[level].title(), base, "u32") for base, level in act.MEDAL_BASES) + (
    ("Total medals", act.TOTAL_MEDALS, "u32"),
)
COMPLETED = ("Difficulties completed", "uniquechallengescompleted", "u32")
VENUE_ACCESS = (
    ("Difficulties unlocked", "challengesunlocked", "u32"),
    ("Venue unlocked", "unlocked", "bool"),
)
OVERALL_ACCESS = (
    ("Difficulties unlocked", "shootingrangechallengesunlocked", "u32"),
    ("Venues unlocked", "shootingrangelocationsunlocked", "u32"),
    ("Courses unlocked", "shootingrangecoursesunlocked", "u32"),
)


def specs(site):
    venue = dict(act.VENUES)[site]
    courses = [(course, tiers) for v, course, tiers in act.RANGES if v == site]
    for course, _ in courses:
        yield "Courses", act.RANGE_LABELS[course], 0, f"{site}{course}range", (*MEDALS, COMPLETED)
    for tier in dict.fromkeys(tier for _, tiers in courses for tier in tiers):
        yield "Difficulty totals", tier.title(), tier, site, MEDALS
    yield "Venue totals", venue, 0, site, (*MEDALS, COMPLETED)
    yield "Venue access", venue, 0, site, VENUE_ACCESS
    if site == OVERALL_VENUE:
        yield "Overall totals", "Both venues", 0, act.ST, MEDALS
        yield "Overall access", "Both venues", 0, act.ST, OVERALL_ACCESS


def rows(save, fields, duplicates, site):
    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        return []
    result = []
    for group, name, qualifier, owner, entries in specs(site):
        values = []
        for label, base, kind in entries:
            field = cv.game_stat(fields, owner, duplicates, label, base, kind, qualifier)
            value = field["value"]
            if (kind == "bool" and type(value) is bool) or (type(value) is int and 0 <= value <= 4294967295):
                values.append(dict(field, mode=MODE, rangeCounterVenue=site,
                                   recordName=f"{name} · {group}"))
        if values:
            result.append(dict(label=name, description=group, sectionName="Shooting Ranges",
                               rangeCounter=True, values=values))
    return result


def _controls(editor):
    fields = cv.StatFields(editor)
    duplicates = cv.duplicate_stat_keys(fields.stats)
    return [field for site, _ in act.VENUES for row in rows(editor._save, fields, duplicates, site)
            for field in row["values"]]


def control(editor, path):
    matches = [field for field in _controls(editor) if field["path"] == path]
    return matches[0] if len(matches) == 1 else None


def check_batch(editor, changes, error):
    if len(changes) < 2 or not any(c["mode"] in (MODE, "range_medal", "range_completed") for c in changes):
        return
    edits = []
    for edit in changes:
        if edit["mode"] not in (MODE, None):
            continue
        try:
            section = int(edit["section"], 16) & fl.M32
        except ValueError:
            continue
        if section == fl.STATS:
            edits.append(edit)
    if not edits:
        return
    paths = {field["path"]: tuple(field["expected"][:3]) for field in _controls(editor)}
    direct = set()
    for edit in edits:
        prefix, _, index = edit["path"].rpartition("/")
        if not index.isdecimal():
            continue
        # Raw addresses can use a zero-padded array index.
        try:
            path = f"{prefix}/{int(index)}"
        except ValueError:
            continue
        identity = paths.get(path)
        if identity is None:
            continue
        if identity in direct:
            raise error("bad_request", "This shooting range counter has multiple edits. Choose one value.")
        direct.add(identity)
    if not direct:
        return
    courses = {act.course_id(course, tier): (site, course, tier) for site, course, tier in act._courses()}
    for change in changes:
        kind = change["mode"]
        if kind not in ("range_medal", "range_completed") or type(change["expected"]) is not int:
            continue
        prefix = "/medal/" if kind == "range_medal" else "/completed/"
        course_key = change["path"].removeprefix(prefix)
        if course_key not in courses:
            continue
        site, course, tier = courses[course_key]
        old, new = change["expected"], change["value"]
        if kind == "range_completed":
            new = editor._coerce(new, old)
            if (old > 0) == (new > 0):
                continue
            affected = ((COMPLETED[1], 0, owner) for owner in (course, site))
        else:
            if type(new) is not int or new not in (2, 3, 4) or old not in range(5) or old == new:
                continue
            blank = {(r, t): 0 for _, r, t in act._courses()}
            before = act._medal_counts(blank | {(course, tier): old})
            after = act._medal_counts(blank | {(course, tier): new})
            affected = (key for key, amount in after.items() if amount != before[key])
        if any(tuple(fl.h(piece) for piece in key) in direct for key in affected):
            raise error("bad_request", "Apply the saved shooting range counter separately from the linked result that changes it.")
