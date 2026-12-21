"""Verified two-counter Auto Set for Bret's target decks."""
import re

import activities2 as activities
import challenges
import checklist
import featurelib as fl


MODE = "contact_bret"
SECTION = fl.hexid(fl.STATS)
PATH = "/contact-bret/complete-decks"
TARGET = activities.LINE["bret"][4]
STORY = fl.h(fl.STORY)
COUNTERS = ((activities.B_DECKS,fl.h(activities.BRET),STORY),(activities.B_DECKS,0,STORY))
CREDIT = (fl.h("totalprogressmade"),activities.B_DECKS,STORY)
OVERALL = (*map(fl.h,checklist.OVERALL),STORY)
KEYS = (*COUNTERS,CREDIT,OVERALL)
READ_ERRORS = (fl.money.SaveError,fl.FeatureError,ValueError,TypeError,KeyError,IndexError)


def bret_control(save, fields, duplicates):
    if any(sum(e[0]==section for e in save.ents)!=1 for section in (fl.STATS,challenges.SEC)):
        return None
    rows = [fields.stats.row(*key) for key in KEYS]
    for key,row,kind in zip(KEYS,rows,("u32","u32","float","float"),strict=True):
        if not row or key in duplicates or row["type"]!=kind or not 0<=row["value"]<=(fl.M32 if kind=="u32" else 100):
            return None
    values = [row["value"] for row in rows]
    return dict(section=SECTION,mode=MODE,path=PATH,label="Target deck counts",expected=values[:3],target=TARGET,
                value=values[:2],sourcePaths=[fields.path(fields.root,row["group"],row["row"]) for row in rows])


def read(editor):
    import category_views as cv

    fields = cv.StatFields(editor)
    return bret_control(editor._save,fields,cv.duplicate_stat_keys(fields.stats))


def check_batch(editor,changes,error):
    auto = [c for c in changes if c.get("mode")==MODE]
    if not auto:
        return
    field = read(editor)
    if not field or len(auto)!=1:
        raise error("not_editable", "The linked target deck records could not be verified.")
    for edit in changes:
        if edit is auto[0] or str(edit.get("section") or "").lower().removeprefix("0x")!=SECTION:
            continue
        path = re.sub(r"/(?=0+[0-9]+(?:/|$))0+", "/",edit["path"])
        if path in field["sourcePaths"]:
            raise error("bad_request", "Apply manual edits to the target deck counts or linked credit separately.")


def update(editor, section, path, value, expected, error):
    if section!=SECTION or path!=PATH or value is not True:
        raise error("bad_value", "Select the target deck Auto Set action.")
    action = read(editor)
    if not action or action["expected"]!=expected:
        raise error("stale_field", "Reload Bret's saved target deck counters.")
    previous = action["value"]
    desired = [max(TARGET,x) for x in previous]
    if previous==desired:
        return dict(changed=False,value=previous)
    raw = editor.working_path.read_bytes()
    before = fl.Save(raw)
    built, _ = activities.apply(raw,{"lines":["bret"],"level":"counter","unverified_ok":True})
    after = fl.Save(built)
    old_stats,new_stats = (fl.Stats(save.text(fl.STATS)) for save in (before,after))
    values = dict(zip(KEYS,(*desired,fl.pct32(desired[1],TARGET),checklist.overall(new_stats)),strict=True))
    for key,new in values.items():
        old = old_stats.row(*key)
        final = new_stats.row(*key)
        if not final or not fl.savedit._same(old["type"],final["value"],new):
            raise error("write_failed", "The linked target deck counters could not be verified.")
    fields = {(old_stats.row(*key)["group"],old_stats.row(*key)["row"]) for key in KEYS}
    if (new_stats.tables!=old_stats.tables or any(new_stats.groups[key]!={**group,"value":[
            new_stats.groups[key]["value"][i] if (key,i) in fields else entry for i,entry in enumerate(group["value"])]}
            for key,group in old_stats.groups.items())):
        raise error("write_failed", "The target deck update affected an unrelated statistic.")
    moved = {k:(old,new) for k,old,new in zip(COUNTERS,previous,desired,strict=True) if old!=new}
    mirror,_ = activities.mirror_trackers(before.text(challenges.SEC),moved)
    if after.text(challenges.SEC)!=mirror or any(a!=b for entry,a,b in zip(before.ents,before.secs,after.secs,strict=True)
                                               if entry[0] not in (fl.STATS,challenges.SEC)):
        raise error("write_failed", "The target deck update affected unrelated records.")
    editor._commit(built,section,path,"Bret Vogel · Target deck counts",previous,desired)
    return dict(changed=True,value=desired,history=editor._history[-1])
