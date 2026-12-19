"""Membership documents are independent of gym visit flags."""
import featurelib as fl
import gyms
import money


SECTION = f"{fl.INVENTORY:08x}"
PREFIX = "/gym_membership/"


def inspect_save(data):
    save = fl.Save(data)
    stats = fl.Stats(save.text(fl.STATS))
    counter = stats.row(*gyms.COUNTER)
    text = save.text(fl.INVENTORY)
    documents = set()
    reason = ""
    names = {value: key for key, value in gyms.ITEM.items()}
    for owner in (0, 1):
        inv = money._inventory(text, owner)
        roots = [inv["guid"][i] for i, value in enumerate(inv["item"])
                 if value & fl.M32 == gyms.PLAYER_ROOT]
        if owner == 0 and len(roots) != 1:
            reason = "Membership inventory unavailable"
        for i, value in enumerate(inv["item"]):
            gym = names.get(value & fl.M32)
            if not gym:
                continue
            ref = inv["parent"][i]
            if (gym in documents or owner != 0 or len(roots) != 1 or
                    inv["qty"][i] != 1 or inv["slot"][i] & fl.M32 != gyms.SLOT_DOCUMENT or
                    not 0 <= ref < len(inv["parents"]) or inv["parents"][ref] != roots[0]):
                reason = "Membership documents need verification"
            documents.add(gym)
    key = (fl.h(gyms.COUNTER[0]), 0, fl.h("story000"))
    unique = sum(1 for g in stats.groups.values()
                 for b,q,o in zip(g["base"],g["qual"],g["owner"],strict=True)
                 if (stats.tables["base"][b],stats.tables["qual"][q],stats.tables["owner"][o]) == key)
    count = counter["value"] if counter and counter["type"] == "u8" and unique == 1 else None
    if not reason and count != len(documents):
        reason = "Purchase counter and documents disagree" if count is not None else "Purchase counter unavailable"
    return documents, count, reason


def update(editor, section, path, value, expected, error):
    gym = path.removeprefix(PREFIX) if isinstance(path,str) else ""
    labels = {g[0]: g[2] for g in gyms.GYMS}
    if section != SECTION or path != PREFIX + gym or gym not in labels or value is not True:
        raise error("not_editable", "Only missing paid memberships can be added.")
    data = editor.working_path.read_bytes()
    before, _, reason = inspect_save(data)
    if expected is not False or gym in before:
        raise error("stale_field", "Check the current membership documents.")
    if reason:
        raise error("not_editable", reason)
    built, _ = gyms.apply(data, {"gyms": [gym]})
    after, _, reason = inspect_save(built)
    if reason or after != before | {gym}:
        raise error("verify_failed", "The membership could not be verified.")
    if editor.working_path.read_bytes() != data:
        raise error("stale_field", "The working save changed.")
    editor._commit(built, section, path, labels[gym]+" · Membership", False, True)
    return {"changed": True, "history": editor._history[-1]}
