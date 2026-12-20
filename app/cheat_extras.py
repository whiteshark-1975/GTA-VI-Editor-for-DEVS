"""The two verified packed flags outside the 61-cheat menu."""
import featurelib as fl
import progress_fields as pf


ch = pf.ch
MODE = "cheat_extra"
SUPER_JUMP = 0x5469BC9C
MARKER = ch.MARKER
SPECS = {
    "super-jump": (SUPER_JUMP, 0x7F587594, "Super Jump",
                   "Saved unlock flag for the extra Super Jump entry."),
    "story-marker": (MARKER, 0x6DF5D2CF, "Shared cheat access marker",
                     "Saved shared access bit. This control only edits the marker."),
}
READ_ERRORS = (fl.money.SaveError, fl.FeatureError, ValueError, TypeError, IndexError, KeyError)


def controls(save, found=None, lists=None):
    if found is None:
        try:
            found, lists = ch._unlock_lists(save)
        except READ_ERRORS:
            return []
    result = []
    for key, (ident, section, label, description) in SPECS.items():
        n, pos, packed = found[ident]
        if (save.ents[n][0] != section or sum(e[0] == section for e in save.ents) != 1
                or lists[n][1][pos] != str(packed).encode("ascii")):
            continue
        physical = f"/{fl.CODE}/{fl.key(section)}"
        result.append(dict(label=label, recordName=label, description=description, type="boolean",
                           mode=MODE, section=fl.hexid(section), path=f"/cheat-extra/{key}",
                           value=bool(packed & ch.UNLOCKED), expected=packed, cheatExtra=key,
                           sourcePath=f"{physical}/{ch.K_UNLOCK_STATES}/$data/{pos}",
                           sourceIdPath=f"{physical}/{ch.K_UNLOCK_IDS}/$data/{pos}"))
    return result


def update(editor, section, path, value, expected, error):
    if type(value) is not bool:
        raise error("bad_value", "Use the saved cheat flag checkbox.")
    data = editor.working_path.read_bytes()
    save = fl.Save(data)
    before, lists = ch._unlock_lists(save)
    field = next((f for f in controls(save, before, lists) if f["path"] == path and f["section"] == section), None)
    if field is None:
        raise error("not_editable", "This path does not match a verified extra cheat flag.")
    packed = field["expected"]
    if type(expected) is not int or expected != packed:
        raise error("stale_field", "Reload the saved cheat flag before editing.")
    old = field["value"]
    if old is value:
        return {"changed": False, "value": value}
    ident = SPECS[field["cheatExtra"]][0]
    built = pf.set_unlock(data, ident, value)
    after, _ = ch._unlock_lists(fl.Save(built))
    result = packed | ch.UNLOCKED if value else packed & ~ch.UNLOCKED
    if after != (before | {ident: (*before[ident][:2], result)}):
        raise error("write_failed", "The extra cheat flag could not be verified.")
    editor._commit(built, section, path, field["recordName"], old, value)
    return {"changed": True, "value": value, "history": editor._history[-1]}


def _parts(path):
    return tuple((part.lstrip("0") or "0") if part.isascii() and part.isdecimal() else part
                 for part in path.split("/"))


def check_batch(save, changes, error):
    edits = [c for c in changes if c.get("mode") == MODE]
    if not edits or len(changes) < 2:
        return
    paths = {c["path"] for c in edits}
    if len(paths) != len(edits):
        raise error("bad_request", "Choose one edit for each extra cheat flag.")
    for field in controls(save):
        if field["path"] not in paths:
            continue
        paths_to_guard = [_parts(field[key]) for key in ("sourcePath", "sourceIdPath")]
        ident = SPECS[field["cheatExtra"]][0]
        for change in changes:
            if change.get("mode") == "cheat" and change["path"] == f"/cheat/{ident:08x}":
                raise error("bad_request", "Choose one control for the extra cheat flag.")
            if change.get("mode") is not None or change.get("section", "").lower() != field["section"]:
                continue
            raw_path = _parts(change["path"])
            if any(raw_path[:len(p)] == p or p[:len(raw_path)] == raw_path for p in paths_to_guard):
                raise error("bad_request", "Edit the extra cheat flag separately from its raw unlock record.")
