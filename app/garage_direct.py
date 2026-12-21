"""Direct garage fields. Keep identity links intact and verify rebuilt bytes and inventory."""
import copy
import json
import re
import struct
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

import jsonedit
import garage_studio_engine as g
import garage_records
import garage_livery_references
from garage_components import NAMES, CANDIDATES
from vehicle_parts import pretty, common
from garage_part_names import PART_NAMES, catalog_label

FAMILIES = {
    "tyre": ("Tyre model", r"tyre_(?!preset_)(.+_[0-9]{3})"),
    "rear": ("Rear tyre model", r"tyre_(?!preset_)(.+_[0-9]{3})_rear"),
    "preset": ("Tyre preset word", r"tyre_preset_(?!rim_scale_)(.+_[0-9]{3})"),
    "tread": ("Tread", r"cmn_tyres_tread_(?!.*_rear$)(.+)"),
    "rearTread": ("Rear tread", r"cmn_tyres_tread_(.+)_rear"),
    "wall": ("Sidewall", r"cmn_tyres_wall_(?!.*_rear$)(.+)"),
    "rearWall": ("Rear sidewall", r"cmn_tyres_wall_(.+)_rear"),
    "grip": ("Grip", r"cmn_statmod_tyres_(.+)"),
    **{f"rim{i}": (label+" rim scale", f"tyre_preset_rim_scale_{i}_(.+)")
       for i,label in zip("fmr",("Front","Middle","Rear"))},
    **{f"glass{i}": (f"Tint layer {i}", f"cmn_window_tint{i}_(.+)") for i in range(1,4)},
    **{f"glass{i}": (label, f"cmn_window_tint_assign_{i}_(tint[123])")
       for i,label in zip(("f_windscreen","f_windows","r_windows","r_windscreen"),
                          ("Windscreen","Front windows","Rear windows","Rear windscreen"))},
    "glassShop": ("Shop tint", r"cmn_window_tints_shop_(.+)"),
    "glassBase": ("Window tint", r"cmn_window_tints_(?!shop_)(.+)"),
}
STOCK_RIMS = {"rimf": "74151025", "rimm": "5131ca5f", "rimr": "866734bd"}
CONDITION = "condition/"
PERCENT = re.compile(r"(?:100(?:\.0{1,2})?|(?:0|[1-9][0-9]?)(?:\.[0-9]{1,2})?)")


@lru_cache(maxsize=1)
def families():
    out = {}
    for key, (label,pattern) in FAMILIES.items():
        match = re.compile(pattern).fullmatch
        options = {f"{w:08x}":pretty(m[1])+(" · candidate" if w in CANDIDATES else "")
                   for w,n in NAMES.items() if (m:=match(n)) and g.J(n)==w
                   # The expanded catalog also names feature references. They
                   # remain visible in Saved components and the raw word editor.
                   and not re.search(r"_(?:feature\d*|ft)$",n)}
        if key in STOCK_RIMS:
            options[STOCK_RIMS[key]] = "Stock · no scale"
        out[key] = (label,dict(sorted(options.items(), key=lambda p:p[1])))
    return out


def condition_offsets(raw):
    """Offsets of proven stored street-form floats, with the expected TLV flags."""
    if not raw:
        return {}
    tlvs = g.record_tlvs(raw)
    if [(tag, flag) for tag, _, _, flag in tlvs or ()] != list(zip(range(2, 10), (0, 1, 1, 1, 0, 0, 0, 0))):
        return {}
    cond = g.vst.condition(raw, tlvs)
    return {name: off + delta for name, tag, delta in (("fuel", g.vst.FUEL_TAG, 0), ("dirt", g.vst.DIRT_TAG, 8))
            for key, off, _, _ in tlvs if key == tag and cond[name] is not None}


def condition_percentage(value):
    return f"{value * 100:.2f}".rstrip("0").rstrip(".")


@lru_cache(maxsize=1)
def _tyre_model_references():
    """Portable display notes compiled from the research TSV and exact local record words."""
    source = Path(__file__).with_name("garage-tyre-model-options.json")
    try:
        index = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    models = index.get("models") if isinstance(index, dict) else None
    return models if isinstance(models, dict) else {}


def tyre_model_options(model, family, choices):
    if family not in ("tyre", "rear"):
        return {}
    families_by_model = _tyre_model_references().get(model)
    references = families_by_model.get(family) if isinstance(families_by_model, dict) else None
    if not isinstance(references, dict):
        return {}
    return {word: note for word, note in references.items()
            if word and word in choices and isinstance(note, str) and note}


@lru_cache(maxsize=2)
def shop_items(prefix):
    pairs = [(str(w),PART_NAMES.get(f"{w:08x}") or pretty(name[len(prefix):]))
             for w,name in NAMES.items() if name.startswith(prefix)
             and w==g.J(name) and w not in CANDIDATES]
    return dict(sorted(pairs,key=lambda x:x[1]))



REPAIR_COST = "repairCost"
REPAIR_COST_COLUMN = f"column/0/{g.V_REPAIR}"


def repair_price(record, row, view):
    """The known price form of the column, including zero for no saved cost."""
    if not record["linked"] or row["list"] != 2:
        return None
    col = view["invs"][0][g.K_VEH][g.V_REPAIR]
    value = row["cols"][g.V_REPAIR]
    if (not isinstance(col, dict) or col.get("$content") != "int_array"
            or type(value) is not int or (value != 0 and g.vst.repair_cost(value) is None)):
        return None
    return value

def describe(car, record, row, children, view, edit, mods):
    raw = record["raw"] if record["linked"] else None
    raw_fields = car["developer"] = []
    car["shopFields"]={}
    car["liveryReferences"] = []
    car["componentChoices"] = []
    price = repair_price(record, row, view)
    if price is not None:
        car["repairCostControl"] = edit(REPAIR_COST, "Repair cost", str(price), unit="money", minimum=0,
                                        maximum=g.vst.REPAIR_COST_MAX)
    for ix,r in enumerate([row,*children]):
        if ix:
            for kind,prefix in (("tyre","vehiclemod_tyre_preset_"),("glass","vehiclemod_mf_window_")):
                options=shop_items(prefix)
                if str(r["item"]) in options:
                    key=f"shop/{kind}/{ix}"
                    car["shopFields"][kind]=car["guid"]+"/"+key
                    edit(key,"Installed tyre preset" if kind=="tyre" else "Installed window tint",
                         str(r["item"]),options)
        cols=view["invs"][0][g.LISTS[r["list"]-1]]
        for k,col in cols.items():
            val=(col if isinstance(col,list) else col.get("$data",[]))[r["pos"]]
            if type(val) not in (int,bool):
                continue
            label=("Vehicle" if not ix else f"Attachment {ix}")+" · "+NAMES.get(int(k[1:],16),k)
            key=f"column/{ix}/{k}"
            locked=k in (g.G,g.P,g.S) or (not ix and k in (g.I,g.V_KEY,g.V_PARK,g.V_PROP,g.V_SERIAL))
            value=val if type(val)==bool else str(val)
            raw_fields.append(dict(label=label,value=value,key=None if locked else car["guid"]+"/"+key))
            if not locked:
                edit(key,label,value)
    if not raw or g.record_words(raw) is None:
        return
    words=[f"{w:08x}" for w in g.record_words(raw)]
    # For workshop-ineligible slots expose the record word independently.
    # A model recipe is evidence of a choice, not of a fitted inventory item.
    standard={key.split("/mod/")[-1] for key in car["edits"] if "/mod/" in key}
    for spec in mods["models"].get(car["model"],[]):
        slot=spec["slot"]
        if slot in standard:
            continue
        opts={w:mods["names"].get(w) or PART_NAMES.get(w) or catalog_label(car["model"],slot,w)
              or pretty(NAMES.get(int(w,16),"")) or f"Unnamed option {idx}" for idx,w in enumerate(spec["options"],1)}
        if slot=="livery":
            opts.update(common())
        indices=[i for i,w in enumerate(words) if w in opts]
        if not opts or (not indices and not spec["nullable"]):
            continue
        for i in indices or [-1]:
            edit(f"component/{slot}/{i}",spec["label"]+(f" · #{i+1}" if len(indices)>1 else ""),
                 words[i] if i>=0 else "",{"":"No listed component",**opts})
    for key,(label,options) in families().items():
        indices=[i for i,w in enumerate(words) if w in options]
        if not options or (not indices and key in ("glassShop","glassBase","rimm","preset")):
            continue
        references = tyre_model_options(car["model"], key, options) if record["model"] == int(car["model"], 16) else {}
        metadata = {"modelOptions": references} if references else {}
        for i in indices or [-1]:
            current=words[i] if i>=0 else ""
            edit(f"direct/{key}/{i}",label+(f" · #{i+1}" if len(indices)>1 else ""),
                 current,{"":"No explicit component",**options},**metadata)
    for key,label in (("glass","Resistant glass"),("tyres","Run-flat tyres"),("body","Body armour")):
        edit("resist/"+key,label,key in g._protection(g.record_words(raw)))
    livery = (garage_livery_references.installed(car["model"], words)
              if record["model"] == int(car["model"], 16) else {})
    choices = (garage_livery_references.installed_options(car["model"], words)
               if record["model"] == int(car["model"], 16) else {})
    for i,w in enumerate(words):
        evidence = livery.get(i)
        metadata = {"liveryReference": evidence} if evidence else {}
        path = edit(f"word/{i}",f"#{i+1} · "+(NAMES.get(int(w,16)) or "Unknown"),w,**metadata)
        if i in choices:
            car["componentChoices"].append({"path": path, **choices[i]})
        if evidence:
            car["liveryReferences"].append({"path": path, **evidence})
    edit("append","Append component words (space separated)","")
    for label,offset,size in [("Specification",16,4),("Record number",24,2),
                              *((f"Tag {tag} at byte {off}",off,n) for tag,off,n,_ in g.record_tlvs(raw) if n),
                              ("Footer value",len(raw)-8,4)]:
        edit(f"bytes/{offset}",label,raw[offset:offset+size].hex())
    car["audit"]["recordHex"]=raw.hex()


DIRECT=("direct/","component/","resist/","word/","bytes/","column/","shop/","append",REPAIR_COST)


def write(data, grouped, error):
    def check(ok,msg="Vehicle record verification failed."):
        if not ok:
            raise error("bad_value",msg)
    save=g.fl.Save(data)
    inv=save.text(g.SEC_INV)
    view=g._view(inv)
    expected=copy.deepcopy(view["invs"][0])
    rows={f"{r['guid'] & g.M64:016x}":r for r in view["vehicles"]}
    text=save.text(g.SEC_VEH)
    records=g.fl.payload(text,g.SEC_VEH)[g.K_RECORDS]
    base,_=garage_records.inspect(data)
    plan=[]
    for guid,edits in grouped.items():
        row=rows[guid]
        original=base[guid]["raw"]
        words=list(g.record_words(original) or []) if original else []
        modified=bytearray(original or b"")
        touched=set()
        extra=[]
        for action,value in edits.items():
            kind,*fields=action.split("/")
            if kind=="condition":
                offsets=condition_offsets(original)
                name=fields[0]
                check(base[guid]["linked"] and name in offsets,
                      "This vehicle does not have a verified stored condition field.")
                check(PERCENT.fullmatch(value), "Enter a percentage from 0 to 100 with up to two decimal places.")
                offset=offsets[name]
                overlap=any(k.startswith("bytes/") and int(k.split("/")[1])<=offset<
                            int(k.split("/")[1])+len(v)//2 for k,v in edits.items())
                check(not overlap,"Choose the condition percentage or its developer bytes on this vehicle.")
                struct.pack_into("<f", modified, offset, float(Decimal(value)/100))
                continue
            if kind == REPAIR_COST:
                check(REPAIR_COST_COLUMN not in edits, "Choose either Repair cost or its developer column on this vehicle.")
                check(repair_price(base[guid], row, view) is not None, "No verified repair price on this vehicle.")
                check(type(value) is str and re.fullmatch(r"(?:0|[1-9][0-9]{0,5})", value)
                      and int(value) <= g.vst.REPAIR_COST_MAX,
                      f"Enter whole dollars from 0 to {g.vst.REPAIR_COST_MAX:,}.")
                kind, fields = "column", ["0", g.V_REPAIR]
            if kind=="shop":
                child=fields[1]
                check(f"column/{child}/{g.I}" not in edits,"Choose the installed item or its raw ID, not both.")
                fields=[child,g.I]
            if kind in ("column","shop"):
                child,k=fields
                r=([row]+view["kids"].get(row["guid"],[]))[int(child)]
                table=g.LISTS[r["list"]-1]
                col=expected[table][k]
                path=[g.fl.CODE,g.fl.key(g.SEC_INV),g.K_INVS,0,table,k]
                if isinstance(col,list):
                    token=b"true" if value else b"false"
                    col[r["pos"]]=value
                else:
                    check(re.fullmatch(r"-?[0-9]{1,20}",value),"Enter an exact decimal integer.")
                    number=int(value)
                    bits=64 if col["$content"]=="int64_array" else 32
                    if k in (g.I,g.S):
                        check(0<=number<=g.M32,"Use an unsigned 32-bit item or slot ID.")
                    else:
                        check(-(1<<(bits-1))<=number<(1<<(bits-1)),f"Use a signed {bits}-bit integer.")
                    token=str(number).encode()
                    path.append("$data")
                    col["$data"][r["pos"]]=number
                inv=jsonedit.put(inv,path+[r["pos"]],token)
                continue
            check(base[guid]["linked"] and g.record_words(original) is not None)
            if kind=="bytes":
                off=int(fields[0])
                size=next((n for _,pos,n,_ in g.record_tlvs(original) if pos==off),2 if off==24 else 4)
                check(len(value)==2*size and re.fullmatch("[0-9a-fA-F]+",value),f"Enter exactly {size} bytes of hexadecimal.")
                modified[off:off+size]=bytes.fromhex(value)
            elif kind=="append":
                tokens=value.split()
                check(0<len(tokens)<=128 and all(re.fullmatch("[0-9a-fA-F]{8}",s) for s in tokens),
                      "Use eight hexadecimal digits per component.")
                extra.extend(int(s,16) for s in tokens)
            elif kind=="resist":
                group=g.PROTECTION[fields[0]]
                if value:
                    extra.append(group[0])
                else:
                    for idx,w in enumerate(g.record_words(original)):
                        if w in group:
                            check(idx not in touched,"Conflicting protection edits.")
                            words[idx]=None
                            touched.add(idx)
            else:
                index=int(fields[-1])
                check(not value or re.fullmatch("[0-9a-fA-F]{8}",value),"Use eight hexadecimal digits or clear to remove.")
                if index==-1 and value:
                    extra.append(int(value,16))
                elif index>=0:
                    check(index not in touched,"Choose either the dropdown or raw edit for the same component.")
                    touched.add(index)
                    words[index]=int(value,16) if value else None
        if original and any(k != REPAIR_COST and not k.startswith(("column/", "shop/")) for k in edits):
            final=[w for w in words if w is not None]+extra
            for family,(_,options) in families().items():
                if family in STOCK_RIMS and any(action.startswith(f"direct/{family}/") for action in edits):
                    check(sum(f"{w:08x}" in options for w in final)<=1,
                          "Keep at most one rim scale per axle. Remove the duplicate in the same edit.")
            raw,_=g.record_set_words(bytes(modified),final)
            idx=next(i for i,rec in enumerate(records) if rec[g.K_REC_ID]&g.M32==base[guid]["key"])
            plan.append(dict(index=idx,raw=raw))
    if inv!=save.text(g.SEC_INV):
        g._verify_inventory(inv,view,expected)
        save.set_text(g.SEC_INV,inv)
    if plan:
        text,_=g._write_record_edits(text,records,[],[],raws=plan)
        save.set_text(g.SEC_VEH,text)
    built=save.build()
    parsed=g.fl.Save(built)
    check(parsed.secs==save.secs)
    out=g.fl.payload(parsed.text(g.SEC_VEH),g.SEC_VEH)[g.K_RECORDS]
    changed={p["index"]:p["raw"] for p in plan}
    check(len(out)==len(records) and all(g._record_raw(rec)==changed[i] if i in changed else rec==records[i]
                                        for i,rec in enumerate(out)))
    after,_=garage_records.inspect(built)
    check(base.keys()==after.keys() and all(base[k]["linked"]==after[k]["linked"] and
          base[k]["spot"]==after[k]["spot"] for k in base),"Garage linkage changed.")
    return built
