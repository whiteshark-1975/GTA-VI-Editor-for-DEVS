"""Saved challenge completion counters and their verified tracker mirrors."""
from collections import Counter, defaultdict
import math
import re

import challenges as ch
import featurelib as fl


MODE = "challenge_counter"
SECTION = fl.hexid(fl.STATS)
SPECS = {key: (sid, label) for sid, key, label in ch.CATEGORIES}
SPECS["overall"] = (0, "All categories")
MAX_COUNT = fl.savedit.TYPE_RANGE["int32"][1]
CREDIT = (fl.h("totalprogressmade"), ch.B_COUNTER)
LOCK_REASON = "The challenge was saved as completed and its earlier progress is unavailable. Use Undo for an editor change."


def _stat_context(save):
    from category_views import duplicate_stat_keys

    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        raise fl.FeatureError("layout_changed")
    stats = fl.Stats(save.text(fl.STATS))
    return stats, duplicate_stat_keys(stats)


def _counter(stats, repeated, q):
    row = stats.row(ch.B_COUNTER, q)
    if (row and (ch.B_COUNTER, q, ch.STORY) not in repeated and row["type"] == "int32"
            and type(row["value"]) is int and 0 <= row["value"] <= MAX_COUNT):
        return row
    return None


def _credit(stats, repeated):
    row = stats.row(*CREDIT)
    if (row and (*CREDIT, ch.STORY) not in repeated and row["type"] == "float"
            and type(row["value"]) in (int, float) and math.isfinite(row["value"])):
        return row
    return None


def _record_context(save):
    if sum(entry[0] == ch.SEC for entry in save.ents) != 1:
        raise fl.FeatureError("layout_changed")
    text = save.text(ch.SEC)
    records = ch._records(text)
    slots = Counter((r["set"], r["index"]) for r in records if r["set"] in ch.CATEGORY_OF)
    if slots != {(sid, index): 1 for sid in ch.CATEGORY_OF for index in range(10)} or len(
            {r["id"] for r in records}) != len(records):
        raise fl.FeatureError("layout_changed")
    return text, records


def _source_path(root, row):
    slot = root[row["group"]][fl.savedit.K_VAL]
    nested = "$data/" if isinstance(slot, dict) else ""
    return f"/{fl.CODE}/{fl.key(fl.STATS)}/{row['group']}/{fl.savedit.K_VAL}/{nested}{row['row']}"


READ_ERRORS = (fl.money.SaveError, ValueError, KeyError, IndexError, TypeError)


def controls(save, tab=None):
    """One category and the overall counter, or all nine with no tab."""
    try:
        stats, repeated = _stat_context(save)
        _record_context(save)
        root = fl.payload(stats.txt, fl.STATS)
    except READ_ERRORS:
        return []
    fields = []
    for key, (q, title) in SPECS.items():
        if tab is not None and key not in (tab, "overall"):
            continue
        row = _counter(stats, repeated, q)
        if row is None or (q == 0 and _credit(stats, repeated) is None):
            continue
        fields.append(dict(mode=MODE, section=SECTION, path=f"/challenge-counter/{key}",
                           label=title, recordName=f"{title} · Saved completions", challengeCounter=key,
                           sourcePath=_source_path(root, row), type="integer", gameType="int32",
                           value=row["value"], expected=row["value"], linkedCredit=q == 0))
    return fields


def verify_completion(save, ident):
    """Keep the original completion writer on a unique record and typed counters."""
    _, records = _record_context(save)
    pick = next((r for r in records if fl.hexid(r["id"]) == ident and r["set"] in ch.CATEGORY_OF), None)
    if pick is None:
        raise fl.FeatureError("unknown_challenge")
    stats, repeated = _stat_context(save)
    rows = (_counter(stats, repeated, 0), _counter(stats, repeated, pick["set"]))
    if _credit(stats, repeated) is None or any(row is None or row["value"] == MAX_COUNT for row in rows):
        raise fl.FeatureError("Challenge counters are missing, ambiguous or full.")


def stage_completions(editor, changes, error):
    """Use the established writer once and verify every completion and mirror."""
    edits = [c for c in changes if c.get("challengeBulk") is True]
    if not edits:
        return set()
    if any(c.get("mode")!="challenge" or c.get("section")!=fl.hexid(ch.SEC)
           or not re.fullmatch(r"/challenge/[0-9a-f]{8}",c["path"]) or c["value"] is not True
           or c["expected"] is not False for c in edits):
        raise error("bad_value", "Select incomplete, verified challenge records.")
    raw_prefix = f"/{fl.CODE}/{fl.key(ch.SEC)}/{ch.K_SETS}/"
    if any(c.get("mode") is None and str(c.get("section") or "").lower().removeprefix("0x")==fl.hexid(ch.SEC)
           and c["path"].startswith(raw_prefix) for c in changes):
        raise error("bad_request", "Apply raw challenge table edits separately from completion changes.")
    raw = editor.working_path.read_bytes()
    before = fl.Save(raw)
    text, records = _record_context(before)
    wanted = {int(c["path"][-8:],16) for c in edits}
    targets = [r for r in records if r["id"] in wanted and r["set"] in ch.CATEGORY_OF and not r["done"]]
    if len(targets)!=len(edits):
        raise error("stale_field", "A selected challenge changed. Reload before completing it.")
    stats, repeated = _stat_context(before)
    amounts = Counter(r["set"] for r in targets)
    amounts[0] = len(targets)
    credit = _credit(stats,repeated)
    if credit is None:
        raise error("not_editable", "The linked challenge credit could not be verified.")
    numbers, groups = {}, defaultdict(dict)
    for qual, count in amounts.items():
        counter = _counter(stats,repeated,qual)
        if counter is None or counter["value"] > MAX_COUNT-count:
            raise error("out_of_range", "A linked challenge count is missing, unverified or full.")
        old = counter["value"]
        numbers[qual] = (old,old+count)
        groups[counter["group"]][counter["row"]] = old+count
    new_credit = fl.pct32(numbers[0][1],ch.FOR_100)
    if not fl.savedit._same("float",credit["value"],new_credit):
        groups[credit["group"]][credit["row"]] = float(fl.savedit._fmt("float",new_credit))

    patches = []
    for record in records:
        if record["id"] in wanted:
            patches.extend(((*record["done_span"],b"true"),(*record["param"],ch.EMPTY_PARAM)))
        elif not record["done"]:
            for start,end,(base,qual,owner) in ch._scores(text,*record["param"]):
                if base==ch.B_COUNTER and owner==ch.STORY and qual in numbers:
                    old,new = numbers[qual]
                    if text[start:end]==str(old).encode("ascii"):
                        patches.append((start,end,str(new).encode("ascii")))
    expected = text
    for start,end,token in sorted(patches,reverse=True):
        expected = fl.splice(expected,start,end,token)
    built, _ = ch.apply(raw,{"challenges":[c["path"][-8:] for c in edits]})
    after = fl.Save(built)
    final,_ = _stat_context(after)
    if (after.text(ch.SEC)!=expected or final.tables!=stats.tables or any(final.groups[key]!={**group,
            "value":[groups[key].get(i,v) for i,v in enumerate(group["value"])]} for key,group in stats.groups.items())
            or any(a!=b for entry,a,b in zip(before.ents,before.secs,after.secs,strict=True) if entry[0] not in (ch.SEC,fl.STATS))):
        raise error("write_failed", "The selected challenges or linked totals did not verify.")
    editor._commit(built,fl.hexid(ch.SEC),"/challenge-bulk","Challenge completions",[],[ch._label(r) for r in targets])
    return {c["path"] for c in edits}


def _number(value, error):
    if type(value) is int or (type(value) is str and re.fullmatch(r"[0-9]{1,10}", value)):
        number = int(value)
        if 0 <= number <= MAX_COUNT:
            return number
    raise error("bad_value", f"Use a whole number from 0 to {MAX_COUNT:,}.")


def _mirrored_scores(text, records, q, value):
    for record in records:
        if record["done"]:
            continue
        for start, end, key in ch._scores(text, *record["param"]):
            if key == (ch.B_COUNTER, q, ch.STORY) and text[start:end] == str(value).encode("ascii"):
                yield start, end


def update(editor, section, path, value, expected, error):
    key = path.removeprefix("/challenge-counter/")
    if section != SECTION or not path.startswith("/challenge-counter/") or key not in SPECS:
        raise error("not_editable", "Unknown challenge counter.")
    new, old = _number(value, error), _number(expected, error)
    data = editor.working_path.read_bytes()
    save = fl.Save(data)
    q, title = SPECS[key]
    label = f"{title} · Saved completions"
    stats, repeated = _stat_context(save)
    row = _counter(stats, repeated, q)
    if row is None or (q == 0 and _credit(stats, repeated) is None):
        raise error("not_editable", "The challenge counter or linked credit could not be verified.")
    if row["value"] != old:
        raise error("stale_field", "Reload the challenge counters before retrying.")
    if old == new:
        return {"changed": False, "value": new}

    text, records = _record_context(save)
    score_spans = sorted(_mirrored_scores(text, records, q, old), reverse=True)
    end_limit = len(text)
    for start, end in score_spans:
        if end > end_limit:
            raise fl.FeatureError("layout_changed")
        text = fl.splice(text, start, end, str(new).encode("ascii"))
        end_limit = start
    if score_spans:
        save.set_text(ch.SEC, text)
    stats.set(ch.B_COUNTER, q, new, label)
    credit = fl.pct32(new, ch.FOR_100) if q == 0 else None
    if credit is not None:
        stats.set(*CREDIT, credit, "Challenge checklist credit")
    save.set_text(fl.STATS, stats.apply()[0])
    built = save.build()

    reparsed = fl.Save(built)
    final, _ = _stat_context(reparsed)
    if (reparsed.secs != save.secs or final.value(ch.B_COUNTER, q) != new or
            (credit is not None and fl.f32(final.value(*CREDIT)) != credit)):
        raise error("write_failed", "The saved challenge counters could not be verified.")
    editor._commit(built, section, path, label, old, new)
    return {"changed": True, "value": new, "history": editor._history[-1]}


def check_batch(save, changes, error):
    if len(changes) == 1:
        return
    manual = [c for c in changes if c.get("mode") == MODE]
    completed = {c["path"].removeprefix("/challenge/") for c in changes
                 if c.get("mode") == "challenge" and c["value"] is True}
    if not manual and not completed:
        return
    edited = {c["path"] for c in manual}
    if len(edited) != len(manual):
        raise error("bad_request", "Choose one value for each challenge counter.")
    try:
        fields = controls(save)
        keys = {f["challengeCounter"] for f in fields if f["path"] in edited}
        linked = set()
        if completed:
            _, records = _record_context(save)
            linked = {"overall"} | {ch.CATEGORY_OF[r["set"]][0] for r in records
                                    if r["set"] in ch.CATEGORY_OF and fl.hexid(r["id"]) in completed}
        if keys & linked:
            raise error("bad_request", "Apply the stored counter separately from a completion that changes it.")
        protected = keys | linked
        physical = {f["sourcePath"] for f in fields if f["challengeCounter"] in protected}
        if "overall" in protected:
            stats, repeated = _stat_context(save)
            credit = _credit(stats, repeated)
            if credit is not None:
                physical.add(_source_path(fl.payload(stats.txt, fl.STATS), credit))
    except READ_ERRORS as exc:
        raise error("not_editable", "The saved challenge counters could not be verified.") from exc
    if any(c.get("mode") != MODE and c["section"].lower() == SECTION and c["path"] in physical
           for c in changes if c.get("mode") != "studio"):
        raise error("bad_request", "Choose one edit for a saved challenge counter or its linked credit.")
