"""Editable trunk rows without rebuilding unaffected contents."""
import copy
import json
import re
from pathlib import Path

import garage_studio_engine as garage
import jsonedit

CONSUMABLES = json.loads(Path(__file__).with_name("garage-consumables.json").read_text(encoding="utf8"))


def _saved_guid(hex_id):
    return garage._s64(int(hex_id,16))


def label_for(row):
    label = row["label"]
    if not label or re.fullmatch(r"0x[0-9a-f]{8}",label,re.I):
        return CONSUMABLES.get(row["item"], "Unidentified item")
    return label


def describe(car, vehicle, view, edit):
    trunk = vehicle["trunk"]
    slots = trunk["slots"]
    has_trunk = trunk["guid"] is not None
    size = trunk["size"]
    info = car["trunkFields"] = {"size": size, "slots": [], "add": {}}
    indices = [row["slotIndex"] for row in slots]
    known_layout = (has_trunk and size in garage.TRUNK_SIZES
                    and all(index is not None for index in indices)
                    and len(indices) == len(set(indices)))
    if known_layout or (not has_trunk and vehicle["trunkGame"] in garage.TRUNK_SIZES):
        sizes = {"0": "No trunk"} if not slots else {}
        sizes.update({str(n): f"{n} slots" + (" · experimental" if n in garage.TRUNK_SIZES_EXP else "")
                      for n in garage.TRUNK_SIZES if n > max(indices, default=-1)})
        if set(sizes) - {str(size)}:
            info["sizePath"] = edit("trunk/size", "Trunk capacity", str(size), sizes)

    def row_fields(row, label):
        guid = row["guid"]
        supported_qty = (view["by_guid"][_saved_guid(guid)]["list"] == 1
                         and type(row["qty"]) is int and 1 <= row["qty"] <= garage.TRUNK_QTY_MAX)
        out = {"label": label, "quantity": row["qty"]}
        if supported_qty:
            out["qtyPath"] = edit("trunk/quantity/"+guid, label+" quantity", str(row["qty"]))
        return out

    for row in slots:
        index = row["slotIndex"]
        label = f"Space {index+1} · {label_for(row)}" if index is not None else label_for(row)
        fields = row_fields(row, label)
        fields["position"] = index + 1 if index is not None else None
        fields["contents"] = [row_fields(child, label_for(child)) for child in row["contents"]]
        # A saved slot can be removed intact only if it has no nested data.
        if known_layout and not row["contents"]:
            fields["removePath"] = edit("trunk/remove/"+row["guid"], "Remove "+label)
        for child, child_fields in zip(row["contents"], fields["contents"]):
            if not view["kids"].get(_saved_guid(child["guid"])):
                child_fields["removePath"] = edit("trunk/remove/"+child["guid"], "Remove "+label_for(child))
        if known_layout and row["item"] in garage._TRUNK_BAG_BY_ID:
            present = {child["item"] for child in row["contents"]}
            options = {c["id"]: c["label"] for c in garage.TRUNK_COMMODITIES
                       if c["bag"] == row["item"] and c["id"] not in present}
            if options:
                fields["addPath"] = edit("trunk/bag/"+row["guid"], "Add to "+label, "", {"": "Choose item", **options})
        info["slots"].append(fields)
    if known_layout:
        bags = {bag["id"]: bag["label"] for bag in garage.TRUNK_BAGS}
        info["add"] = {str(i+1): edit(f"trunk/add/{i}", f"Add to space {i+1}", "",
                                    {"": "Choose stash bag", **bags})
                       for i in range(size) if i not in indices}


def write(data, grouped, error):
    """Keep row GUIDs, attachments and metadata on every unaffected row."""
    for guid, edits in grouped.items():
        capacity = edits.get("trunk/size")
        if capacity is not None:
            data, log = garage.apply(data, {"experimental": True, "trunks": [{"guid": guid, "size": int(capacity)}]})
            if not any(row.get("step") == "trunk" and not row.get("skipped") for row in log):
                raise error("write_failed", "The requested trunk capacity could not be written.")
        if not any(key != "trunk/size" for key in edits):
            continue
        save = garage.fl.Save(data)
        text = save.text(garage.SEC_INV)
        view = garage._view(text)
        vehicle = view["by_guid"][_saved_guid(guid)]
        trunk = garage._trunk_view(view, vehicle)
        if not trunk["guid"]:
            raise error("bad_value", "Keep a trunk installed to change its contents.")
        trunk_id = _saved_guid(trunk["guid"])
        slots = {row["guid"]:row for row in trunk["slots"]}
        children = {row["guid"] for slot in slots.values() for row in slot["contents"]}
        legal_ids = set(slots) | children
        removals = []
        wanted = {}
        additions = []
        for path, target in edits.items():
            action, _, key = path.removeprefix("trunk/").partition("/")
            if action == "size":
                continue
            if action in ("quantity", "remove") and key in legal_ids:
                row = view["by_guid"][_saved_guid(key)]
                if row["list"] != 1:
                    raise error("bad_value", "Inventory layout does not support this trunk item.")
                if action == "quantity":
                    if "trunk/remove/"+key in edits or not re.fullmatch(r"[1-9][0-9]?", target):
                        raise error("bad_value", "Set an item quantity from 1 to 99, or remove the item.")
                    wanted[row["pos"]] = int(target)
                elif not target or view["kids"].get(row["guid"]) or "trunk/bag/"+key in edits:
                    raise error("bad_value", "Empty the bag before removing it.")
                else:
                    removals.append(row)
            elif action == "add":
                slot_index = int(key)
                if slot_index >= trunk["size"] or any(s["slotIndex"] == slot_index for s in slots.values()):
                    raise error("bad_value", "Add a bag only to a currently empty space within the trunk capacity.")
                if target not in garage._TRUNK_BAG_BY_ID:
                    raise error("bad_value", "Choose a listed stash bag.")
                additions.append((trunk_id, int(target,16), garage.TRUNK_SLOTS[slot_index]))
            elif action == "bag" and key in slots:
                commodity = garage._TRUNK_COMM_BY_ID.get(target)
                if not commodity or commodity["bag"] != slots[key]["item"] or "trunk/remove/"+key in edits:
                    raise error("bad_value", "Choose a listed item for this bag and keep the bag installed.")
                additions.append((_saved_guid(key), int(target,16), garage.S_STASH_CONTENT))
            else:
                raise error("bad_value", "Unverified trunk change.")
        if wanted:
            expected = copy.deepcopy(view["inv"])
            table = garage.money.K_MAIN
            for position, qty in wanted.items():
                path = [garage.fl.CODE, garage.fl.key(garage.SEC_INV), garage.K_INVS, 0, table, garage.Q]
                column = expected[table][garage.Q]
                if isinstance(column, dict):
                    path.append("$data")
                    column = column["$data"]
                column[position] = qty
                text = jsonedit.put(text, path+[position], str(qty).encode())
            garage._verify_inventory(text, view, expected)
            view = garage._view(text)
        if removals:
            layout = garage._remove_layout(view, removals)
            expected = garage._expected_after_remove(view, layout)
            text = garage._remove_inventory(text, view, layout)
            garage._verify_inventory(text, view, expected)
            view = garage._view(text)
        if additions:
            garage._item_check(len(view["items"]), len(additions))
            ids = garage._Guids(garage._context(save, view)["guids"], view["own_hi"]).block(len(additions))
            rows = [garage._main_row(i, parent, item, slot)
                    for i,(parent,item,slot) in zip(ids, additions)]
            text, parents, items, main, veh = garage._write_inventory(text, view, rows)
            garage._verify_inventory(text, view, garage._expected_inventory(view, main, veh, parents, items))
        save.set_text(garage.SEC_INV, text)
        data = save.build()
        if garage.fl.Save(data).secs != save.secs:
            raise error("write_failed", "Trunk changes could not be verified.")
    return data

