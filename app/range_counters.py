"""Direct, independent shooting range counters at verified record identities."""

import activities2 as act
import category_views as cv
import featurelib as fl


MODE = "range_counter"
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
