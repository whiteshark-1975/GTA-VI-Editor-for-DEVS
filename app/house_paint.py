"""Recorded Chapter 1 house paint and repair content tags."""
import json

import featurelib as fl
import socialposts as story

MODE = "house_paint"
SECTION = f"{story.SEC_TAGS:08x}"
PATH = "/house/bedroom-paint"
PAINTS = {"13e98ee5": "Tropical Green", "9178b56a": "Stormy Blue", "83fa55ba": "Pastel Peach"}
REPAIRS = {
    "61f77822": "Bedroom walls",
    "99a53e04": "Bedroom paint",
    "5eb8f76b": "Roof",
    "d37423b2": "Fence / railing",
    "c1c27783": "Stairs",
    "1d9da236": "House repairs complete",
}


def snapshot(save):
    try:
        tags = story._tag_ids(save)
        if tags is None:
            return None
        paints = [f"{i:08x}" for i in tags if i in {int(key, 16) for key in PAINTS}]
        rows = [dict(title=name, present=int(key, 16) in tags) for key, name in REPAIRS.items()]
        result = dict(repairs=rows, paints=PAINTS, selected=paints, control=None)
        if len(paints) == 1:
            result["control"] = dict(mode=MODE, section=SECTION, path=PATH, label="Bedroom paint",
                                     recordName="Chapter 1 house", value=paints[0], expected=paints[0], type="string")
        return result
    except (fl.FeatureError, ValueError, TypeError, KeyError, IndexError):
        return None


def check_conflicts(changes, error):
    if any(c.get("mode") != MODE and str(c.get("section", "")).lower().removeprefix("0x") == SECTION
           for c in changes):
        raise error("bad_request", "Review bedroom paint separately from other content-tag edits.")


def apply(stage, original, changes, error):
    if len(changes) != 1:
        raise error("bad_request", "Choose one bedroom paint colour.")
    change = changes[0]
    try:
        original_record = snapshot(fl.Save(original))
        save = fl.Save(stage.working_path.read_bytes())
        current = snapshot(save)
        control = original_record and original_record["control"]
        if (not control or current != original_record or change["section"] != SECTION
                or change["path"] != PATH or change["expected"] != control["expected"]):
            raise error("stale_field", "Review the recorded bedroom paint again.")
        old, new = control["value"], change["value"]
        if not isinstance(new, str) or new not in PAINTS or new == old:
            raise error("bad_value", "Choose a different recorded paint colour.")
        text = save.text(story.SEC_TAGS)
        start, _ = fl.walk(text, story.CODE, fl.key(story.SEC_TAGS), story.K_ACTIVE_TAGS)
        expected = json.loads(text)
        rows = expected[story.CODE][fl.key(story.SEC_TAGS)][story.K_ACTIVE_TAGS]
        matches = [i for i, row in enumerate(rows) if story._id(row.get(story.K_TAG_ID)) == int(old, 16)]
        if len(matches) != 1:
            raise fl.FeatureError("layout_changed")
        row_start, _ = fl.elements(text, start)[matches[0]]
        tag_start, _ = fl.member(text, row_start, story.K_TAG_ID)
        left, right = fl.member(text, tag_start, "$data")
        if text[left:right] != ('"0x'+old+'"').encode("ascii"):
            raise fl.FeatureError("layout_changed")
        updated = fl.splice(text, left, right, ('"0x'+new+'"').encode("ascii"))
        rows[matches[0]][story.K_TAG_ID]["$data"] = "0x"+new
        if json.loads(updated) != expected:
            raise fl.FeatureError("verify_failed")
        save.set_text(story.SEC_TAGS, updated)
        built = save.build()
        parsed = fl.Save(built)
        if parsed.secs != save.secs or snapshot(parsed)["selected"] != [new]:
            raise fl.FeatureError("verify_failed")
        effects = ["Bedroom paint · "+PAINTS[old]+" → "+PAINTS[new]]
        stage._commit(built, MODE, PATH, "Bedroom paint", None, effects)
        return effects
    except (fl.FeatureError, ValueError, TypeError, KeyError, IndexError) as exc:
        raise error("not_editable", "The recorded bedroom paint could not be verified.") from exc
