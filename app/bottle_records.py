"""Saved message-in-a-bottle flags and their independent stored counter."""
import featurelib as fl


TAB = "messages-in-bottles"
TITLE = "Messages in Bottles"
BOTTLES = tuple((f"Message {n}", f"messageinabottle{n:02d}", "found", "bool", "Found") for n in range(1, 7))
COUNT = ("Stored count", 0, "nummessagesinabottlefound", "u8", "Messages found")


def _field(fields, duplicates, spec):
    from category_views import game_stat

    record, qualifier, base, kind, label = spec
    if fields is None:
        return dict(label=label, type="string", value="Unverified", readOnly=True)
    item = game_stat(fields, fl.STORY, duplicates, label, base, kind, qualifier)
    value = item["value"]
    valid = type(value) is bool if kind == "bool" else type(value) is int and 0 <= value <= 255
    if not valid:
        return dict(label=label, type="string", value="Unverified", readOnly=True)
    result = dict(item, bottleRecord=True, recordName=record, sourcePath=item["path"])
    if kind == "u8":
        result.update(minimum=0, maximum=255)
    return result


def page(editor):
    """Report the six records separately from the Total counter."""
    from category_views import StatFields, duplicate_stat_keys

    fields = None
    duplicates = set()
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) == 1:
        try:
            fields = StatFields(editor)
            duplicates = duplicate_stat_keys(fields.stats)
        except (fl.money.SaveError, ValueError, TypeError, KeyError, IndexError):
            fields = None
    rows = [dict(label=spec[0], description="", sectionName=TITLE,
                 values=[_field(fields, duplicates, spec)]) for spec in BOTTLES]
    menu = [dict(label=COUNT[0], description="", sectionName=TITLE, values=[_field(fields, duplicates, COUNT)])]
    states = [row["values"][0]["value"] for row in rows]
    found = states.count(True)
    unknown = sum(type(value) is not bool for value in states)
    summary = f"Found flags · {found} of {len(BOTTLES)}"
    if unknown:
        summary += f" · {unknown} unverified"
    return rows, menu, summary


def control(fields, duplicates, path):
    parts = path.split("/")
    if len(parts) not in (6, 7) or not parts[-1].isdigit():
        return None
    group = fields.stats.groups.get(parts[3])
    index = int(parts[-1])
    if not group or index >= len(group["value"]):
        return None
    tables = fields.stats.tables
    base, qualifier, owner = (tables[key][group[key][index]] for key in ("base", "qual", "owner"))
    if owner != fl.h(fl.STORY):
        return None
    for spec in (*BOTTLES, COUNT):
        if (fl.h(spec[2]), fl.h(spec[1])) == (base, qualifier):
            item = _field(fields, duplicates, spec)
            return item if item.get("path") == path else None
    return None


def comparison_rows(editor):
    rows, menu, _ = page(editor)
    return rows + menu
