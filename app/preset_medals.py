"""Opt-in activity stats only. Never invoke the whole game unlock writer."""
import activities2 as act
import checklist
import featurelib as fl
import range_access
from editor import EditorError


def inspect(text):
    import category_views as cv
    stats = fl.Stats(text)
    duplicates=cv.duplicate_stat_keys(stats)
    ed = act.Edit(stats)
    groups = []
    for key, name in (("racechallenges","Race Challenges"), ("shootingranges","Shooting Ranges")):
        _, _, counter, q, required, _ = act.LINE[key]
        reason = ""
        breakdown = None
        if key == "racechallenges":
            levels = {c:stats.value("highestmedal",c)
                      if range_access.unique(stats,duplicates,"highestmedal",c,act.ST,"u8") else None
                      for c,_ in act.RACE_CHALLENGES}
            picks = [c for c,n in levels.items() if type(n) is int and n < act.GOLD]
        else:
            levels = {(r,t):stats.value("highestmedal",t,r)
                      if range_access.unique(stats,duplicates,"highestmedal",t,r,"u8") else None
                      for _,r,t in act._courses()}
            picks = []
            courses = []
            access = {"locked":0,"unplayed":0,"played":0,"unknown":0}
            skipped = []
            for venue,r,t in act._courses():
                medal = levels[r,t]
                state = range_access.classify(stats,venue,r,t,duplicates)
                label = act.RANGE_LABELS[r[len(venue):-len("range")]]
                course = f"{venue.title()} · {label} · {t.title()}"
                access[state] += 1
                if state!="played":
                    status = "Open with no finishes" if state=="unplayed" else state.title()
                    skipped.append(f"{course} · {status}")
                elif type(medal) is int and medal in (1,2,3):
                    picks.append((r,t))
                    courses.append(course)
                elif type(medal) is not int or medal!=act.GOLD:
                    skipped.append(f"{course} · No verified passing medal")
            breakdown = dict(access=access,skipped=skipped,courses=courses,
                             medals=[act.MEDALS[levels[p]].title() for p in picks])
            if range_access.medal_issues(stats)!={}:
                reason="Medal counters disagree with the saved courses"
        saved = sum(type(n) is int and n==act.GOLD for n in levels.values())
        unknown = sum(type(n) is not int or n not in range(5) for n in levels.values())
        if (not range_access.unique(stats,duplicates,*counter,"int32" if key=="racechallenges" else "u32")
                or not range_access.unique(stats,duplicates,act.TP,q,act.ST,"float")
                or not range_access.unique(stats,duplicates,*checklist.OVERALL,act.ST,"float")
                or unknown
                or ed.get(*counter)!=saved
                or abs(ed.get(act.TP,q)-fl.pct32(saved,required))>.0001
                or abs(stats.value(*checklist.OVERALL)-checklist.overall(stats))>.0001):
            reason="Saved medals and linked totals need review"
        if not reason and not picks:
            reason="Already complete" if saved==len(levels) else "No eligible played courses"
        if breakdown is not None:
            if reason:
                breakdown["courses"]=[]
                breakdown["medals"]=[]
        groups.append(dict(breakdown=breakdown,key=key,name=name,total=len(levels),saved=saved,unknown=unknown,amount=0 if reason else len(picks),
                           reason=reason,picks=picks))
    return groups


def apply(raw, kinds):
    save=fl.Save(raw)
    text=save.text(fl.STATS)
    stats=fl.Stats(text)
    prior=stats.value(*checklist.OVERALL)
    ed=act.Edit(stats)
    groups=[g for g in inspect(text) if g["key"] in kinds and not g["reason"]]
    if len(groups)!=len(kinds):
        raise EditorError("protected","Activity prerequisites changed.")
    effects=[]
    for group in groups:
        key=group["key"]
        if key=="racechallenges":
            act._apply_racechallenges(ed,"full")
        else:
            levels={(r,t):ed.get("highestmedal",t,r) for _,r,t in act._courses()}
            before=act._medal_counts(levels)
            for r,t in group["picks"]:
                ed.put("highestmedal",t,r,act.GOLD,"Shooting range gold")
                levels[r,t]=act.GOLD
            for record,n in act._medal_counts(levels).items():
                if n>before[record]:
                    ed.put(*record,n,"Shooting range medal count")
            act._percent(ed,key,group["saved"]+group["amount"])
        effects.append(f"{group['name']} · {group['saved']} → {group['saved']+group['amount']} gold")
    if abs(checklist.overall(stats)-prior)>.00001:
        checklist.refresh_overall(stats)
    updated=stats.apply()[0]
    final=fl.Stats(updated).value(*checklist.OVERALL)
    checked=inspect(updated)
    if final<prior or any(g["amount"] or g["saved"]!=old["saved"]+old["amount"]
                         for old in groups for g in checked if g["key"]==old["key"]):
        raise EditorError("protected","Activity progress could not be verified.")
    save.set_text(fl.STATS,updated)
    effects.append(f"Game completion · {prior:.2f}% → {final:.2f}%")
    return save.build(),effects

