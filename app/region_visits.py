"""Edit one verified story-owned region visit flag, independent of fog."""
import json

import category_views
import featurelib as fl
import fog


SECTION = f"{fl.STATS:08x}"
PREFIX = "/region-visit/"
MODE = "region_visit"
READ_ERRORS = (fl.FeatureError, fl.money.SaveError, ValueError, TypeError, KeyError, IndexError)


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise fl.FeatureError("protected", "The stats contain duplicate fields.")
    return result


def fields(save, path_for):
    if sum(entry[0] == fl.STATS for entry in save.ents) != 1:
        return {}
    text = save.text(fl.STATS)
    try:
        root = json.loads(text, object_pairs_hook=_unique)[fl.CODE][fl.key(fl.STATS)]
        stats = fl.Stats(text)
        repeated = category_views.duplicate_stat_keys(stats)
    except READ_ERRORS:
        return {}
    story = fl.h(fl.STORY)
    result = {}
    for name, qualifier in fog.REGION_ID.items():
        if name not in fog.PLACE or (fog.VISITED, qualifier, story) in repeated:
            continue
        row = stats.row(fog.VISITED, qualifier, story)
        if row is not None and row["type"] == "bool" and type(row["value"]) is bool:
            result[name] = dict(section=SECTION, path=PREFIX + name, mode=MODE, type="boolean", label="Visited",
                                region=name, recordName=fog.PLACE[name], value=row["value"], expected=row["value"],
                                sourcePath=path_for(root, row["group"], row["row"]))
    return result


def update(editor, section, path, value, expected, error):
    if (section != SECTION or not isinstance(path, str) or not path.startswith(PREFIX)
            or type(expected) is not bool or type(value) is not bool):
        raise error("bad_value", "Select a named region's Visited checkbox.")
    name = path.removeprefix(PREFIX)
    original = editor.working_path.read_bytes()
    save = fl.Save(original)
    record = fields(save, editor._stat_value_path).get(name)
    if not record or record["value"] is not expected:
        raise error("stale_field", "The region visit changed or could not be verified. Reload World.")
    if value is expected:
        return {"changed": False, "value": value}
    text = save.text(fl.STATS)
    tokens = record["sourcePath"].split("/")[1:]
    start, end = editor._locate(text, tokens)
    if text[start:end] != (b"true" if expected else b"false"):
        raise error("stale_field", "The saved visit flag changed. Reload World.")
    save.set_text(fl.STATS, fl.splice(text, start, end, b"true" if value else b"false"))
    built = save.build()
    checked = fl.Save(built)
    after = fields(checked, editor._stat_value_path).get(name)
    if checked.secs != save.secs or not after or after["value"] is not value:
        raise error("write_failed", "The region visit edit could not be verified.")
    if editor.working_path.read_bytes() != original:
        raise error("stale_field", "The working save changed. Reload World.")
    editor._commit(built, section, path, record["recordName"] + " · Visited", expected, value)
    return {"changed": True, "value": value, "history": editor._history[-1]}


def map_discovery(editor, original, data, choice, error):
    """Verify fog reveal and its exact, independent set of saved visit flags."""
    if choice!='known' and (not isinstance(choice,dict) or set(choice)!={'leave'} or
                            not isinstance(choice['leave'],str) or choice['leave'] not in fog.REGION_ID):
        raise error('bad_value','Choose all known regions or a hidden, unvisited region to leave.')
    leave=choice['leave'] if isinstance(choice,dict) else None
    old,save=map(fl.Save,(original,data))
    before=fog.read(data)
    old_visits=fields(old,editor._stat_value_path)
    visits=fields(save,editor._stat_value_path)
    reported={r['key']:r['visited'] for r in before['namedRegions'] if r['visited'] is not None}
    checked={key:r['value'] for key,r in visits.items()}
    if before['problem'] or checked!=reported or not visits:
        raise error('not_editable','The map or one of its recorded visit flags could not be verified.')
    if old.text(fog.SEC)!=save.text(fog.SEC) or {key:r['value'] for key,r in old_visits.items()}!=checked:
        raise error('stale_field','Another pending edit changed the map or visit flags. Preview separately.')
    eligible=next((r for r in before['namedRegions'] if r['key']==leave and not r['revealed'] and
                   checked.get(r['key']) is False and r['keptCovered'] is not None),None)
    if leave and eligible is None:
        raise error('not_editable','Choose a hidden, unvisited region. Previously revealed regions cannot be left covered.')
    expected_text=save.text(fl.STATS)
    changes=[]
    for key,r in visits.items():
        if r['value'] is False and key!=leave:
            start,end=editor._locate(expected_text,r['sourcePath'].split('/')[1:])
            if expected_text[start:end]!=b'false':raise error('stale_field','A saved region visit changed.')
            changes.append((start,end))
    for start,end in sorted(changes,reverse=True):expected_text=fl.splice(expected_text,start,end,b'true')
    built,log=fog.apply(data,choice)
    new=fl.Save(built);after=fog.read(built)
    kept=eligible['keptCovered'] if eligible else 0
    expected_flags={key:key!=leave for key in visits}
    if (after['problem'] or after['missing']!=(1+kept if leave else 0) or
            after['named']!=before['knownNamed']-bool(leave) or after['cells']!=before['knownCells']-kept or
            {key:r['value'] for key,r in fields(new,editor._stat_value_path).items()}!=expected_flags or
            new.text(fl.STATS)!=expected_text or any(a!=b for entry,a,b in zip(save.ents,save.secs,new.secs,strict=True)
                                                    if entry[0] not in (fog.SEC,fl.STATS))):
        raise error('write_failed','The map discovery and visit flags did not verify.')
    summary=[f"Map · {before['named']} → {after['named']} named regions revealed; {before['cells']} → {after['cells']} cells revealed",
             f"Region visits · {sum(checked.values())} → {sum(expected_flags.values())} of {len(visits)} recorded"]
    if eligible:summary.append(f"Leave {eligible['name']} hidden and unvisited · {kept} cells remain covered")
    return built,log,summary


def stage(editor, original, changes, error):
    """Apply selected exact visit flags together, preserving every other saved byte."""
    if not changes:return []
    baseline=fields(fl.Save(original),editor._stat_value_path)
    data=editor.working_path.read_bytes();save=fl.Save(data)
    current=fields(save,editor._stat_value_path)
    text=save.text(fl.STATS);edits=[];wanted={}
    for c in changes:
        name=c['path'].removeprefix(PREFIX)
        if c['section']!=SECTION or not c['path'].startswith(PREFIX) or type(c['expected']) is not bool or type(c['value']) is not bool:
            raise error('bad_value','Choose a verified region visit flag.')
        if name in wanted:raise error('bad_request','Choose each region once.')
        old,now=baseline.get(name),current.get(name)
        if not old or not now or old['value'] is not c['expected'] or now['value'] is not c['expected']:
            raise error('stale_field','The region visit changed or could not be verified. Reload World.')
        start,end=editor._locate(text,now['sourcePath'].split('/')[1:])
        if text[start:end]!=(b'true' if c['expected'] else b'false'):
            raise error('stale_field','The saved visit flag changed. Reload World.')
        wanted[name]=c['value']
        if c['expected'] is not c['value']:edits.append((start,end,b'true' if c['value'] else b'false'))
    if not edits:return []
    for start,end,replacement in sorted(edits,reverse=True):text=fl.splice(text,start,end,replacement)
    save.set_text(fl.STATS,text);built=save.build();parsed=fl.Save(built)
    expected={name:wanted.get(name,r['value']) for name,r in current.items()}
    if parsed.secs!=save.secs or {name:r['value'] for name,r in fields(parsed,editor._stat_value_path).items()}!=expected:
        raise error('write_failed','The selected region visit flags did not verify.')
    editor._commit(built,SECTION,PREFIX,'Recorded region visits',
                   {current[name]['recordName']:current[name]['value'] for name in wanted},
                   {current[name]['recordName']:value for name,value in wanted.items()})
    return [f"Recorded region visits · {sum(r['value'] for r in current.values())} → {sum(expected.values())} of {len(current)} · map visibility preserved"]
