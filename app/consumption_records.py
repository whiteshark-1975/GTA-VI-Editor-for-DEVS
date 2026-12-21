"""Character consumption counters. Resolve column identities in the loaded save."""
import category_views as cv
import featurelib as fl
import savedit

OWNERS = (("Lucia",0xb3634b85),("Jason",0x25350e5c),("Shared",fl.STORY))
PROTECTED = fl.h("mission_task_grocery_coffee")
HISTORY_OWNERS = (("Total", fl.h(fl.STORY)), ("Jason", 0x25350e5c), ("Lucia", 0xb3634b85))
USES = fl.h("numused")
HEALTH_TIME = fl.h("timeinhealthstate")
HISTORY_LINKS = frozenset(((USES, "u32"), (savedit.BUFFS, "int32"), (savedit.OVERPOWERS, "int32")))
HISTORY = {
    (USES, fl.h(name)): (group, label, "u32") for name, label, group in (
        ("foodanddrinks", "Food and drinks", "Item use"),
        ("adrenaline", "Adrenaline", "Item use"),
        ("cigarettes", "Cigarettes", "Item use"),
        ("cigars", "Cigars", "Item use"),
        ("coke", "Coke", "Item use"),
        ("vape", "Vape", "Item use"),
        ("weed", "Weed", "Item use"),
        ("zombix", "Zombix", "Item use"),
        # The in-game stats label is Shots fired (savedit.Spec('shots')).
        ("ammo", "Shots fired", "Ammo use"),
    )
}
for _base, _group in ((savedit.BUFFS, "Buffs"), (savedit.OVERPOWERS, "Overpowers")):
    HISTORY[_base, 0] = (_group, "All " + _group.lower(), "int32")
    for _name in ("health", "stamina", "focus"):
        HISTORY[_base, fl.h(_name)] = (_group, _name.title(), "int32")
HISTORY.update({
    (HEALTH_TIME, fl.h(name)): ("Health states", name.title(), "int64")
    for name in ("healthy", "hungry", "tired", "unhealthy")
})


def values(fields, duplicates, q):
    specs = ([("Calories",fl.STORY,"caloriesconsumed","int32")] if q is None else
             [(label,owner,"numconsumed","int32") for label,owner in OWNERS] +
             [("Last consumed · raw",fl.STORY,"lastconsumed","int64")])
    for label,owner,base,kind in specs:
        if not fields.stats.row(base,q or 0,owner):
            continue
        v=cv.game_stat(fields,owner,duplicates,label,base,kind,q or 0)
        if q==PROTECTED:
            item = dict(label=label,type="string",value=str(v["value"]),readOnly=True,
                        hint="Saved story-task consumption count. This record is protected.")
            if v.get("path"):
                item.update(sourcePath=v["path"], statName=base, statQualifier="mission_task_grocery_coffee",
                            gameType=kind)
            yield item
        else:
            if v.get("mode")=="game_stat":
                v["mode"]="consumption_stat"
            yield v


def rows(editor):
    fields=cv.StatFields(editor)
    stats=fields.stats
    duplicates=cv.duplicate_stat_keys(stats)
    names=dict(zip(stats.tables["qual"],savedit.table_names(stats.tables)["qual"]))
    qs={q for b,q,o in stats.where if b in (fl.h("numconsumed"),fl.h("lastconsumed"))}
    result=[]
    unknown=0
    for q in sorted(qs):
        key=names.get(q)
        if key:
            parts=key.removeprefix("fee_").split("_")
            category=parts.pop(0).title() if len(parts)>1 else "Totals"
            label=" ".join(parts).title()
        else:
            unknown+=1
            label=f"Unidentified item {unknown:02d}"
            category="Unidentified"
        if q==PROTECTED:
            category="Mission · protected"
        entries=list(values(fields,duplicates,q))
        if entries:
            result.append(dict(label=label,description=category,values=entries))
    result.sort(key=lambda r:(r["description"]!="Totals",r["description"],r["label"]))
    calories=list(values(fields,duplicates,None))
    if calories:
        result.insert(0,dict(label="Calories consumed",description="Totals",values=calories))
    return result


def _history_values(fields, duplicates, base, qualifier):
    group, label, kind = HISTORY[base, qualifier]
    linked = (base, kind) in HISTORY_LINKS
    owners = HISTORY_OWNERS if linked else HISTORY_OWNERS[1:]
    siblings = [(base, qualifier, owner) for _, owner in owners]
    rows = [fields.stats.row(*key) for key in siblings]
    verified = [r is not None and r["type"] == kind and type(r["value"]) is int
                and 0 <= r["value"] <= savedit.TYPE_RANGE[kind][1] and key not in duplicates
                for key, r in zip(siblings, rows, strict=True)]
    linked_total = (linked and all(verified)
                    and [r["owner"] for r in rows] == [0, 2, 1]
                    and len({r["group"] for r in rows}) == 1
                    and rows[0]["value"] == rows[1]["value"] + rows[2]["value"])
    ambiguous = linked and any(key in duplicates for key in siblings)
    for (name, owner), valid in zip(owners, verified, strict=True):
        if not valid or (ambiguous and name != "Total"):
            continue
        field = cv.game_stat(fields, owner, duplicates, name, base, kind, qualifier)
        field.update(mode="consumption_stat", consumptionHistory=True, historyGroup=group, recordName=label)
        if linked_total and name != "Total":
            field["linkedTotal"] = True
        if base == HEALTH_TIME:
            field.update(value=str(field["value"]), hint="Raw saved time. Its unit has not been verified.")
        yield field


def history_rows(editor):
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = cv.StatFields(editor)
    duplicates = cv.duplicate_stat_keys(fields.stats)
    rows = []
    for (base, qualifier), (group, label, _) in HISTORY.items():
        values = list(_history_values(fields, duplicates, base, qualifier))
        if values:
            rows.append(dict(label=label, description=group, sectionName="Consumption", historyGroup=group,
                             consumptionHistory=True, editGroup=group, tab="consumption", values=values))
    return rows


def control(editor,path):
    fields=cv.StatFields(editor)
    parts=path.split("/")
    if len(parts) not in (6,7) or not parts[-1].isdigit():
        return None
    group=fields.stats.groups.get(parts[3])
    index=int(parts[-1])
    if not group or index>=len(group["qual"]):
        return None
    q=fields.stats.tables["qual"][group["qual"][index]]
    base=fields.stats.tables["base"][group["base"][index]]
    duplicates=cv.duplicate_stat_keys(fields.stats)
    if (base, q) in HISTORY:
        if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
            return None
        return next((v for v in _history_values(fields, duplicates, base, q) if v["path"] == path), None)
    return next((v for key in (q,None) for v in values(fields,duplicates,key)
                 if v.get("path")==path and v.get("mode")=="consumption_stat"),None)
