"""Fitted gun kits, parts, and verified shop edits."""
from collections import defaultdict, Counter
import json
from pathlib import Path
import re
import compendium
import featurelib as fl
import gungear as gg
from gun_setup_catalog import OBSERVED
import gun_reward_fits
import gun_shop_builds
import gun_spec_parts
SHOP_BUILD_CHOICES=gun_shop_builds.compatible_pairs()
SOURCE_CHOICES=gun_spec_parts.compatible_pairs()
LEGACY_CHOICES=OBSERVED|gun_reward_fits.SUPPRESSORS|SHOP_BUILD_CHOICES
PART_CHOICES=LEGACY_CHOICES|SOURCE_CHOICES
import variant_fields
import k17_appearance
import item_swatches
from gun_labels import NAMES

try:
    BUILD_REFERENCE = json.loads(Path(__file__).with_name("gun-build-reference.json").read_bytes())
except (OSError, ValueError):
    BUILD_REFERENCE = {}

SECTION="d3f59a5e"
SLOTS={"barrel":"Barrel","bolt":"Bolt","mag":"Magazine","pgrip":"Pistol grip",
       "hguard":"Handguard","frame":"Frame","sight":"Sight","muzzle":"Muzzle",
       "trigger":"Trigger","stock":"Stock","grip":"Grip","scope":"Scope",
       "slide":"Slide","hammer":"Hammer","receiver":"Receiver","laser":"Laser"}


def display_name(item):
    name=gg._name(item)
    return "" if not name or "_" in name or re.fullmatch(r"(?:0x)?[0-9a-f]{8}",name,re.I) else name


K17_MCD=k17_appearance.WEAPON
K17_OPTIC_SLOT=0x1d0eff0c
FLEXOR_MICRO=0x00f483a4
# Standard K17 MCD, isolated shop edits C through G. Other frames can use different materials.
K17_CHANNELS={"syntheticprimary":"Primary frame","metalsecondary":"Secondary parts and attachments",
              "metaltertiary":"Minor parts and attachments","metalinner":"Internal mechanism",
              "syntheticsecondary":"Polymer furniture"}

def appearance_label(weapon,slot,default):
    if weapon==K17_MCD:
        material=NAMES.get(slot,"").removeprefix("slotid_weapondeco_material_")
        zone,_,kind=material.rpartition("_")
        if zone in K17_CHANNELS and kind in ("finish","tint"):
            return K17_CHANNELS[zone]+" · "+("Colour" if kind=="tint" else "Finish")
    return default

def title(row,fallback):
    item=row["item"]
    if item==0x9f1ff450:
        return "Glydon Coating Gloss"
    if item==0x3e042c7e:
        return "Light Bronze"
    name=display_name(item)
    if name:
        return name
    tokens=NAMES.get(item,"").split("_")
    if tokens[0]=="weaponmod":
        tokens=tokens[4:]
    elif tokens[:2]==["weapondeco","material"]:
        tokens=tokens[3:]
    elif tokens[:2]==["weapondeco","bespoke"]:
        tokens=tokens[4:]
    elif tokens[:2]==["weapondeco","patternlayout"]:
        tokens=tokens[2:]
    else:
        return fallback
    return " ".join(t for t in tokens if t not in ("wpn","metals")).replace("goldpolish","polished gold").title() or fallback


def verified_slot(slot):
    code=NAMES.get(slot,"")
    if code.startswith("slotid_weapondeco_material_"):
        material=code.removeprefix("slotid_weapondeco_material_")
        return re.sub(r"(metal|synthetic)(primary|secondary|tertiary|inner)",r"\2 \1",
                      material.replace("_"," ")).capitalize()
    if code.startswith("slotid_weapondeco_bespoke_"):
        return "Custom decoration"
    if code=="slotid_weapondeco_patternlayout":
        return "Pattern layout"
    if code.startswith("slotid_weaponmod_"):
        tokens=code.split("_")
        key=tokens[-1]
        suffix=[]
        if key in {"default","short","adv","auto","burst"} or tokens[-2]=="short":
            key,suffix=(tokens[-1],["short"]) if tokens[-2]=="short" else (tokens[-2],[key])
        name=SLOTS.get(key) or {"magazine":"Magazine","accs":"Accessory","under":"Underbarrel",
            "magassist":"Magazine assist","rcvr":"Receiver","hshield":"Heat shield",
            "dcover":"Dust cover"}.get(key,key.capitalize())
        if suffix:
            name+=" · "+("Advanced" if suffix==["adv"] else " ".join(suffix).capitalize())
        return name


def slot_name(rows):
    if rows[0]["slot"]==gg.CAMO_SLOT:
        return "Wrap"
    label=verified_slot(rows[0]["slot"])
    if label:
        return label
    names=set()
    for r in rows:
        meta=gg.items.ITEMS.get(r["item"],{})
        parts=meta.get("n","").split("_")
        if parts and parts[0]=="weaponmod":
            names.update(SLOTS[p] for p in parts[3:4] if p in SLOTS)
    if len(names)==1:
        return names.pop()
    return {"finish":"Finish","attachment":"Attachment"}.get(gg._kind(rows[0]["item"]),"Part")


def shop_pool():
    """Intersect observed standard-kit slots with engine compatibility."""
    pool=defaultdict(list)
    for sig in sorted(PART_CHOICES):
        weapon,kit,slot,item=sig.split("/")
        if slot=="kit":
            continue
        w,s,x=(int(k,16) for k in (weapon,slot,item))
        meta=gg.items.ITEMS.get(x,{})
        if (meta.get("k")=="attachment" and ("game" in meta.get("tg",()) or sig in gun_reward_fits.SUPPRESSORS or sig in SHOP_BUILD_CHOICES or sig in SOURCE_CHOICES)
                and weapon in meta.get("g",()) and (meta.get("gs") or {}).get(weapon,meta.get("s"))==slot
                and gg.items.GUNS.get(w,{}).get("kit")==kit and display_name(x)
                and NAMES.get(s,"").startswith("slotid_weaponmod_")):
            pool[w].append((s,x))
    return pool


SHOP=shop_pool()
OPTIONAL_SLOTS={"Optic","Accessory","Muzzle"}


def owned_standard(gun):
    if not gun.std or sum(k["item"]==gun.std_item for k in gun.kits)!=1:
        return False
    destination=gun.st.guns[gun.w]
    if (gun.row["slot"]!=gg.items.OWNED
            or destination["row"]!=("old",gun.row["guid"])
            or destination["base"]!=("old",gun.std["guid"])
            or sum(r["slot"]==gg.items.OWNED for r in gg._gun_rows(gun.st,gun.w))!=1):
        return False
    return True


def verified_attachment_choices(gun,owner,slot,choices,parts,quantities):
    weapon,kit,slot_id=map(fl.hexid,(gun.w,gun.std["item"],slot))
    held={p["item"] for p in choices}
    if len(held)!=len(choices) or any(p["slot"]!=slot and p["item"] in held for p in parts):
        return False
    for part in choices:
        item=part["item"]
        meta=gg.items.ITEMS.get(item,{})
        if (part["list"]!=1 or quantities[part["pos"]]!=1 or part["guid"] in gun.st.view["parents"]
                or type(gun.st.eq.get(part["guid"])) is not bool or not display_name(item)
                or f"{weapon}/{kit}/{slot_id}/{fl.hexid(item)}" not in PART_CHOICES
                or meta.get("k")!="attachment" or owner[0].upper() not in meta.get("c","")
                or weapon not in meta.get("g",()) or (meta.get("gs") or {}).get(weapon,meta.get("s"))!=slot_id):
            return False
    return True


def optional_slot(gun,owner,slot,choices,parts,quantities):
    return (verified_slot(slot) in OPTIONAL_SLOTS and slot not in gun.factory.values()
            and len(choices)<=gg.items.GAME_MAX_PER_SLOT
            and verified_attachment_choices(gun,owner,slot,choices,parts,quantities))


def shop_fields(gun,owner,prefix,quantities):
    if not owned_standard(gun):
        return []
    parts=gun.kids(gun.std["guid"])
    fields=[]
    for slot,item in SHOP.get(gun.w,()):
        if owner[0].upper() not in gg.items.ITEMS[item].get("c",""):
            continue
        choices=[p for p in parts if p["slot"]==slot]
        optional=optional_slot(gun,owner,slot,choices,parts,quantities)
        equipped=sum(gun.st.eq.get(p["guid"]) is True for p in choices)
        if (len({p["item"] for p in choices})!=len(choices)
                or any(p["list"]!=1 or type(gun.st.eq.get(p["guid"])) is not bool for p in choices)
                or (choices and equipped!=1 and not (optional and equipped==0))):
            continue
        if any(p["item"]==item and p["slot"]!=slot for p in parts):
            continue
        owned=any(p["item"]==item for p in choices)
        # The controlled K17 shop capture added a single optic to this empty slot.
        removable=((gun.w,gun.std["item"],slot,item)==(K17_MCD,k17_appearance.KIT,K17_OPTIC_SLOT,FLEXOR_MICRO)
                   and owned and len(choices)==1 and len(parts)>1 and quantities[choices[0]["pos"]]==1
                   and gun.st.eq[choices[0]["guid"]] is True and choices[0]["guid"] not in gun.st.view["parents"])
        full=len(parts)>=gg.items.GAME_MAX_PARTS or len(choices)>=gg.items.GAME_MAX_PER_SLOT
        expected=[str(gun.row["guid"]),str(gun.std["guid"]),
                  [[str(p["guid"]),fl.hexid(p["item"]),gun.st.eq[p["guid"]]] for p in choices]]
        fields.append(dict(label=verified_slot(slot)+" · "+display_name(item),type="boolean",shop=True,shopSwatch=item_swatches.get(fl.hexid(item)),
                           mode="gun_setup",section=SECTION,path=prefix+"/shop/"+fl.hexid(item),
                           expected=expected,value=owned,readOnly=(owned or full) and not removable,
                           removable=removable,conditionalSpace=False,firstFit=equipped==0,
                           canOwnOnly=optional and not owned and equipped==0,
                           ownNote="Experimental · Unfitted ownership unverified in-game" if gun.w==K17_MCD and optional else "",
                           canBuyFit=not owned and verified_attachment_choices(gun,owner,slot,choices,parts,quantities),
                           kitSpace=max(0,gg.items.GAME_MAX_PARTS-len(parts)),
                           slotSpace=max(0,gg.items.GAME_MAX_PER_SLOT-len(choices)),slotKey=fl.hexid(slot),
                           slotName=verified_slot(slot),fitted=any(p["item"]==item and gun.st.eq[p["guid"]]
                                                                  for p in choices)))
    counts=Counter(f["label"] for f in fields)
    def legacy(field):
        item=field["path"].rsplit("/",1)[1]
        sig="/".join((fl.hexid(gun.w),fl.hexid(gun.std["item"]),field["slotKey"],item))
        meta=gg.items.ITEMS[int(item,16)]
        return sig in LEGACY_CHOICES and ("game" in meta.get("tg",()) or sig in gun_reward_fits.SUPPRESSORS or sig in SHOP_BUILD_CHOICES)
    legacy_counts=Counter(f["label"] for f in fields if legacy(f))
    fields=[f for f in fields if counts[f["label"]]==1 or legacy(f) and legacy_counts[f["label"]]==1]
    if len(parts)==gg.items.GAME_MAX_PARTS and any(f["removable"] for f in fields):
        for field in fields:
            if not field["value"] and field["slotSpace"]>0:
                field.update(conditionalSpace=True,readOnly=False)
    for field in fields:
        field["canOwnOnly"]=field["canOwnOnly"] and not field["readOnly"]
        field["canBuyFit"]=field["canBuyFit"] and not field["readOnly"]
    return sorted(fields,key=lambda f:(f["readOnly"],f["label"]))


def shop_index(cards):
    return {f["path"]:f for group in cards.values() for setup in group for f in setup["shop"]}


def catalog(data,entries=None,*,compare_slots=None,appearance=None):
    if entries is None:
        entries,=[g["entries"] for g in compendium.read(data)["types"] if g["group"]=="weapons"]
    names={int(e["id"],16):variant_fields.base_name(e) for e in entries
           if (e["name"] or "").startswith("weaponspec_") and variant_fields.weapon_tab(e["name"])=="guns"
           and variant_fields.base_name(e)}
    _,_,_,states=gg._states(data)
    cards=defaultdict(list)
    targets={}
    for owner,state in states.items():
        if isinstance(state,str):
            continue
        inv,st,awards=state
        quantities=gg.items._column(inv[gg.money.K_MAIN][gg.items.Q])
        for weapon in sorted(st.guns & names.keys()):
            copies=gg._gun_rows(st,weapon)
            for i,row in enumerate(copies):
                gun=gg._Gun(st,weapon,awards,row)
                if not gun.kits:
                    continue
                gun_id=fl.hexid(weapon)
                prefix=f"/gun_setup/{owner}/{gg._gun_key(weapon,i)}"
                who=owner.title()+(f" · Copy {i+1}" if len(copies)>1 else "")
                display=names[weapon]+" · "+who
                can_decorate=owned_standard(gun)
                standard_parts=gun.kids(gun.std["guid"]) if can_decorate else []
                kit_names={k["guid"]:"Standard kit" if k is gun.std else title(k,f"Kit {j+1}")
                           for j,k in enumerate(gun.kits)}
                def control(path,label,choices,kit=None):
                    slots={r["slot"] for r in choices}
                    selected=[r for r in choices if st.eq.get(r["guid"]) is True]
                    ids=[fl.hexid(r["item"]) for r in choices]
                    opts={}
                    for j,r in enumerate(choices):
                        name=kit_names[r["guid"]] if kit is None else title(r,"Unidentified part")
                        opts[ids[j]]=name
                    counts=Counter(opts.values())
                    for j,key in enumerate(ids):
                        if counts[opts[key]]>1:
                            opts[key]+=f" · Option {j+1}"
                    current=fl.hexid(selected[0]["item"]) if len(selected)==1 else None
                    decoration=kit is not None and NAMES.get(choices[0]["slot"],"").startswith("slotid_weapondeco_")
                    optional=(kit is not None and kit is gun.std and can_decorate
                              and optional_slot(gun,owner,choices[0]["slot"],choices,standard_parts,quantities))
                    valid=(len(slots)==1 and len(opts)==len(choices) and (current is not None or ((decoration or optional) and not selected))
                           and all(r["list"]==1 and type(st.eq.get(r["guid"])) is bool for r in choices))
                    if kit is not None:
                        if kit is not gun.std:
                            return dict(label=label,readOnly=True,type="string",
                                        value=opts.get(current,"None fitted" if not selected else "Multiple fitted"),
                                        hint="Fixed variant equipment")
                        valid=valid and sum(k["item"]==kit["item"] for k in gun.kits)==1
                        if decoration:
                            valid=valid and can_decorate and len(choices)<=gg.items.GAME_MAX_PER_SLOT
                    allowed={}
                    for key in ids:
                        signature=(f"{gun_id}/{key}/kit/{key}" if kit is None else
                                   f"{gun_id}/{fl.hexid(kit['item'])}/{fl.hexid(choices[0]['slot'])}/{key}")
                        if signature in PART_CHOICES:
                            allowed[key]=opts[key]
                    if valid and decoration and not selected and allowed:
                        current="unchanged"
                        allowed={"unchanged":"None fitted",**allowed}
                    if valid and optional:
                        if not selected:
                            current="none"
                        allowed={"none":"None fitted",**allowed}
                    caption=display+(" · "+kit_names[kit["guid"]] if kit else "")+" · "+label
                    reference=valid and current in allowed and decoration and len(allowed)==1
                    editable=allowed if not optional or len(standard_parts)<=gg.items.GAME_MAX_PARTS else {
                        key:name for key,name in allowed.items() if key!="none"}
                    if compare_slots is not None and valid and current in allowed:
                        identity=(owner,gun_id,str(row["guid"]),str(kit["guid"]) if kit else "",choices[0]["slot"])
                        match=(current,allowed[current],path if reference or current in editable and len(editable)>1 else None,caption)
                        compare_slots[identity]=None if identity in compare_slots else match
                    if not valid or current not in editable or len(editable)<2:
                        if decoration and not selected:
                            return dict(label=label,readOnly=True,type="string",
                                        value="Not fitted · "+", ".join(opts.values()),
                                        hint="No verified fit for this copy and slot.")
                        return dict(label=label,readOnly=True,type="string",
                                    value=opts.get(current,"None fitted" if not selected else "Multiple fitted"),
                                    **({"path":path,"mode":"gun_setup"} if reference else {}),
                                    hint="Multiple or missing flags" if not valid else "No verified alternative")
                    expected=[str(row["guid"]),str(kit["guid"]) if kit else "",current,
                              [[str(r["guid"]),key] for r,key in zip(choices,ids)]]
                    field=dict(label=label,section=SECTION,mode="gun_setup",path=path,type="string",
                               options=editable,value=current,expected=expected,shopSwatches={key:swatch for key in editable if (swatch:=item_swatches.get(key)) is not None})
                    targets[path]=(owner,choices,field,caption)
                    return field
                location={gg.items.OWNED:"Owned weapon",
                          gg.items.UNOWNED:"Unowned weapon slot",
                          fl.h("slotid_unowned_weapons_pv_0"):"Unowned weapon slot"}.get(row["slot"],"Other weapon slot")
                card=dict(owner=who,active=control(prefix+"/kit","Active kit",gun.kits),kits=[],
                          location=location if len(copies)>1 or row["slot"]!=gg.items.OWNED else "",
                          shop=shop_fields(gun,owner,prefix,quantities))
                cards[weapon].append(card)
                reference = BUILD_REFERENCE.get(f"{weapon:08x}")
                if reference:
                    card["buildReference"] = reference
                for kit in gun.kits:
                    scope=(owner,gun_id,str(row["guid"]),str(kit["guid"]),fl.hexid(kit["item"]))
                    if appearance is not None and kit is gun.std:
                        appearance[scope]={} if scope not in appearance else None
                    slots=defaultdict(list)
                    for part in gun.kids(kit["guid"]):
                        slots[part["slot"]].append(part)
                    labels=Counter(slot_name(rows) for rows in slots.values())
                    seen=Counter()
                    parts=[]
                    for slot,choices in slots.items():
                        label=slot_name(choices)
                        if kit is gun.std:
                            label=appearance_label(weapon,slot,label)
                        seen[label]+=1
                        if labels[label]>1:
                            label+=f" {seen[label]}"
                        path=prefix+"/"+fl.hexid(kit["item"])+"/"+fl.hexid(slot)
                        part=control(path,label,choices,kit)
                        part["_slot"]=slot
                        if kit is gun.std:
                            part["slotKey"]=fl.hexid(slot)
                        if NAMES.get(slot,"").startswith("slotid_weapondeco_") or slot==gg.CAMO_SLOT:
                            part["appearance"]=True
                            if appearance is not None and kit is gun.std and appearance[scope] is not None:
                                flags=[st.eq.get(p["guid"]) for p in choices]
                                selected=[p for p,flag in zip(choices,flags) if flag is True]
                                options={p["item"]:title(p,"Unidentified part") for p in choices}
                                record=None
                                if (all(type(v) is bool for v in flags) and len(selected)<=1
                                        and len(options)==len(choices) and "Unidentified part" not in options):
                                    active=selected[0]["item"] if selected else None
                                    record=(active,options,part.get("path"),display+" · Standard kit · "+label)
                                appearance[scope][slot]=record
                        parts.append(part)
                    if kit is gun.std and can_decorate:
                        offers=k17_appearance.offers(gun,owner,prefix,SECTION)
                        for offer in offers:
                            zone=offer["path"].split("/")[-1]
                            existing=[p for p in parts if p.get("_slot") in k17_appearance.zone_slots(zone)]
                            covered={fl.hexid(i) for key in offer["options"] if key not in ("clear","keep")
                                     for _,i in k17_appearance.pairs_for(zone,key)}
                            if any(set(p.get("options",{}))-{"unchanged"}-covered for p in existing):
                                continue
                            for slot in k17_appearance.zone_slots(zone):
                                path=prefix+"/"+fl.hexid(kit["item"])+"/"+fl.hexid(slot)
                                targets.pop(path,None)
                                parts=[p for p in parts if p.get("path")!=path and
                                       p.get("_slot")!=slot]
                                if appearance is not None and appearance[scope] and appearance[scope].get(slot):
                                    active,opts,_,caption=appearance[scope][slot]
                                    appearance[scope][slot]=(active,opts,offer["path"],caption)
                            offer["slotKeys"]=[fl.hexid(s) for s in sorted(k17_appearance.zone_slots(zone))]
                            stored={(p["slot"],p["item"]) for p in gun.kids(kit["guid"]) if p["slot"] in k17_appearance.zone_slots(zone)}
                            offer["growthByOption"]={key:max(0,len(set(k17_appearance.pairs_for(zone,key))-stored) if offer["preserve"] else len(k17_appearance.pairs_for(zone,key))-len(stored)) for key in offer["options"] if key not in ("keep","clear")}
                            parts.append(offer)
                    for part in parts:
                        part.pop("_slot",None)
                    def part_order(v):
                        if weapon==K17_MCD and kit is gun.std and v.get("appearance"):
                            zone,_,kind=v["label"].partition(" · ")
                            order=[*K17_CHANNELS.values(),"Wrap","Pattern layout"]
                            return (1,order.index(zone) if zone in order else len(order),kind)
                        return (0,v.get("readOnly",False),"")
                    card["kits"].append(dict(id=fl.hexid(kit["item"]),name=kit_names[kit["guid"]],active=st.eq.get(kit["guid"]) is True,
                                             fixed=kit is not gun.std,standard=kit is gun.std,partCount=sum(map(len,slots.values())),
                                             partLimit=gg.items.GAME_MAX_PARTS,
                                             parts=sorted(parts,key=part_order)))
                card["rewardFits"]=gun_reward_fits.recipes(gun,card,can_decorate,display_name,verified_slot)
                card["shopBuilds"]=gun_reward_fits.recipes(gun,card,can_decorate,display_name,verified_slot,shop_build=True)
                card["stockFits"]=gun_reward_fits.recipes(gun,card,can_decorate,display_name,verified_slot,stock=True)
                card["specFits"]=gun_reward_fits.recipes(gun,card,can_decorate,display_name,verified_slot,source_parts=True)
    return cards,targets


def comparison(before,after,issues):
    """Track physical copies across reordering. Match neither by label nor by row."""
    def index(data):
        found={}
        appearances={}
        cards,_=catalog(data,compare_slots=found,appearance=appearances)
        shop={}
        for w,group in cards.items():
            for setup in group:
                for field in setup["shop"]:
                    _,_,owner,_,_,item=field["path"].split("/")
                    meta=gg.items.ITEMS[int(item,16)]
                    slot=(meta.get("gs") or {}).get(fl.hexid(w),meta["s"])
                    identity=(owner,fl.hexid(w),*field["expected"][:2],int(slot,16),item)
                    caption=display_name(w)+" · "+setup["owner"]+" · "+field["label"]
                    shop[identity]=None if identity in shop else (field,caption)
        return found,shop,appearances

    (old,prior_shop,prior_looks),(new,current_shop,current_looks)=index(before),index(after)
    accounted=set()
    for scope,now in current_looks.items():
        then=prior_looks.get(scope)
        if then is None or now is None:
            continue
        for slot in sorted(now.keys()|then.keys()):
            key=(*scope[:4],slot)
            if (slot in now and now[slot] is None) or (slot in then and then[slot] is None):
                continue
            accounted.add(key)
            prev,cur=then.get(slot),now.get(slot)
            caption=(cur or prev)[3]
            def describe(record):
                if not record:
                    return "No record"
                item,options,_,_=record
                return options.get(item,"None fitted")
            def delta(label,left,right):
                return dict(group="Gun setup",label=label,target=cur[2] if cur else None,
                            control="gun_setup",before=left,after=right)
            if describe(prev)!=describe(cur):
                yield delta(caption,describe(prev),describe(cur))
            if (prev and cur and prev[1].keys()!=cur[1].keys() and
                    (len(prev[1])>1 or len(cur[1])>1 or prev[0]==cur[0])):
                yield delta(caption+" · Available",", ".join(sorted(prev[1].values())),
                            ", ".join(sorted(cur[1].values())))
    def ownership(f):
        return "Owned and fitted" if f["fitted"] else "Owned" if f["value"] else "Missing"
    for identity,pair in current_shop.items():
        if not pair or not prior_shop.get(identity):
            continue
        current,caption=pair
        prior=prior_shop[identity][0]
        if prior["value"]!=current["value"]:
            if (not prior["expected"][2] or not current["expected"][2]
                    or (prior["firstFit"] and current["fitted"]) or (current["firstFit"] and prior["fitted"])):
                accounted.add(identity[:-1])
            change=dict(group="Gun setup",label=caption,target=current["path"],control="gun_setup",
                        before=ownership(prior),after=ownership(current))
            if prior["ownNote"] and prior["firstFit"] and change["after"]=="Owned":
                change["ownNote"]=prior["ownNote"]
            yield change
    if ((old.keys()^new.keys())-accounted or None in old.values() or None in new.values()
            or prior_shop.keys()!=current_shop.keys() or None in prior_shop.values() or None in current_shop.values()):
        issues.append("Gun setup · only matching copies and verified slots compared")
    for key,pair in new.items():
        if key in accounted or not pair or not old.get(key):
            continue
        current,name,path,caption=pair
        if old[key][0]!=current:
            shop=current_shop.get((*key,current))
            yield dict(group="Gun setup",label=caption,target=path or (shop[0]["path"] if shop else None),
                       control="gun_setup",before=old[key][1],after=name)


def isolated(before,after,nth,updates):
    """Independently verify each requested flag change and that every other byte is preserved."""
    a,b=gg.guns._flag_span(before,nth)
    c,d=gg.guns._flag_span(after,nth)
    if before[:a]!=after[:c] or before[b:]!=after[d:]:
        return False
    old=before[a:b].split(b",")
    new=after[c:d].split(b",")
    if len(old)!=len(new):
        return False
    changed={i for i,(x,y) in enumerate(zip(old,new)) if x!=y}
    return changed==updates.keys() and all(
        (old[i],new[i])==((b"false",b"true") if value else (b"true",b"false"))
        for i,value in updates.items())


def edit_flags(text,invs,flags,error):
    for owner,updates in flags.items():
        nth=gg.NTH[owner]
        old=gg.items._column(invs[nth][gg.money.K_MAIN][gg.F])
        if any(old[pos] is not (not new) for pos,new in updates.items()):
            raise error("stale_field","Weapon flags changed.")
        candidate=gg._flag_edit(text,nth,dict(updates),old)
        if not isolated(text,candidate,nth,updates):
            raise error("write_failed","The gun edit affected another field. Nothing applied.")
        text=candidate
    return text


def verify_shop_additions(data,prior,planned,own_only,replacements,error):
    """Verify each added row, then apply only the requested fitting flag changes."""
    text,_,invs,final=gg._states(data)
    updates=defaultdict(dict)
    remaining=set(planned)
    for owner in {key[0] for key in planned}:
        old=prior[owner][1].eq
        state=final[owner][1]
        if any(state.eq.get(guid) is not fit for guid,fit in old.items()):
            raise error("write_failed","An attachment changed the current loadout.")
        for row in state.view["rows"]:
            guid=row["guid"]
            if guid in old:
                continue
            key=(owner,row["parent_guid"],row["slot"],row["item"])
            if row["list"]!=1 or key not in remaining:
                raise error("write_failed","The shop changed a different attachment.")
            remaining.remove(key)
            actual=state.eq.get(guid)
            if key in replacements:
                previous_guid=replacements[key]
                previous=state.view["by_guid"].get(previous_guid)
                if (actual is not False or previous is None or state.eq.get(previous_guid) is not True
                        or previous["list"]!=1 or (previous["parent_guid"],previous["slot"])!=key[1:3]):
                    raise error("write_failed","The former fitting changed before the replacement was fitted.")
                updates[owner][previous["pos"]]=False
                updates[owner][row["pos"]]=True
            elif actual is True and key in own_only:
                updates[owner][row["pos"]]=False
            elif actual is not planned[key]:
                raise error("write_failed","An attachment changed the current loadout.")
    if remaining:
        raise error("write_failed","The requested attachment is missing.")
    if not updates:
        return data
    save=fl.Save(data)
    save.set_text(gg.SEC,edit_flags(text,invs,updates,error))
    built=save.build()
    if fl.Save(built).secs!=save.secs:
        raise error("write_failed","The attachment fitting flags did not round-trip.")
    return built


def remove_optics(data,removals,error):
    """Resolve the verified optic GUIDs after flags have been edited, then drop those rows together."""
    shop=shop_index(catalog(data)[0])
    text,_,invs,states=gg._states(data)
    drops=defaultdict(set)
    for path,owner,expected in removals:
        field=shop.get(path,{})
        if not field.get("removable") or field["expected"]!=expected:
            raise error("stale_field","The optic slot changed. Reload the weapon shop and check its inventory.")
        guid=int(expected[2][0][0])
        drops[owner].add(states[owner][1].view["by_guid"][guid]["pos"])
    candidate=text
    for owner,positions in drops.items():
        nth=gg.NTH[owner]
        candidate=gg.items._drop_edit(candidate,nth,invs[nth],{1:positions})
    if not gg.items._outside_unchanged(text,candidate,{gg.NTH[owner] for owner in drops}):
        raise error("write_failed","Optic removal affected another inventory. Nothing applied.")
    _,after=gg.guns._inventories(candidate)
    for owner,positions in drops.items():
        nth=gg.NTH[owner]
        gg.items._drop_verify(invs[nth],after[nth],owner,{1:positions})
    save=fl.Save(data)
    save.set_text(gg.SEC,candidate)
    built=save.build()
    if fl.Save(built).secs!=save.secs:
        raise error("write_failed","Optic removal did not round-trip.")
    return built


def apply(editor,changes,error):
    data=editor.working_path.read_bytes()
    cards,targets=catalog(data)
    shop=shop_index(cards)
    recipes={v["path"]:v for group in cards.values() for setup in group
             for kit in setup["kits"] for v in kit["parts"] if v.get("recipe")}
    looks=[]
    initial=None
    additions=[]
    fitting_additions=[]
    addition_fits={}
    own_only=set()
    replacements={}
    shop_effects={}
    removals=[]
    fitting_slots=set()
    changed_slots=set()
    released=set()
    kit_limits={}
    staged=Counter()
    flags=defaultdict(dict)
    seen=set()
    effects=[]
    for c in changes:
        path=c["path"]
        if (path not in targets and path not in shop and path not in recipes) or c["section"]!=SECTION or path in seen:
            raise error("not_editable","Choose a unique, owned weapon setup.")
        seen.add(path)
        if path in recipes:
            field=recipes[path]
            if field["expected"]!=c["expected"]:
                raise error("stale_field","The standard kit changed. Reload the save.")
            key=c["value"]
            if type(key) is not str or key in ("keep",field["value"]) or key not in field["options"]:
                raise error("bad_value","Choose a verified appearance.")
            _,_,owner,gun_key,_,zone=path.split("/")
            parent=int(field["expected"][1])
            if field["preserve"]:
                if initial is None:
                    initial=gg._states(data)[3]
                desired=k17_appearance.pairs_for(zone,key)
                for p in initial[owner][1].view["rows"]:
                    if p["parent_guid"]!=parent or p["slot"] not in k17_appearance.zone_slots(zone):
                        continue
                    equip=(p["slot"],p["item"]) in desired
                    if initial[owner][1].eq[p["guid"]] is not equip:
                        flags[owner][p["pos"]]=equip
            looks.append((owner,parent,zone,key,field["preserve"]))
            effects.append(display_name(gg._parse_gun(gun_key)[0])+" · "+owner.title()+" · "+field["label"]+" → "+field["options"][key])
            continue
        if path in shop:
            field=shop[path]
            if field["expected"]!=c["expected"]:
                raise error("stale_field","Reload the weapon shop and check its inventory.")
            _,_,owner,weapon,_,item=path.split("/")
            w,_=gg._parse_gun(weapon)
            kit_key=(owner,*field["expected"][:2])
            slot_key=(*kit_key,field["slotKey"])
            if field["removable"] and c["value"] is False:
                removals.append((path,owner,field["expected"]))
                released.add(kit_key)
                changed_slots.add(slot_key)
                shop_effects[path]=(False,False)
                effects.append(display_name(w)+" · "+owner.title()+" · Remove "+field["label"])
                continue
            own=(c["value"]=="own" and field["canOwnOnly"])
            direct=(c["value"]=="fit" and field["canBuyFit"])
            if field["readOnly"] or field["value"] or (c["value"] is not True and not own and not direct):
                raise error("not_editable","Choose an available attachment to add or remove.")
            staged[kit_key]+=1
            staged[slot_key]+=1
            kit_limits[kit_key]=field["kitSpace"]
            if staged[slot_key]>field["slotSpace"]:
                raise error("bad_value",f"Too many parts selected for {field['slotName']}.")
            fit=direct or (field["firstFit"] and not own)
            if fit:
                if slot_key in fitting_slots:
                    raise error("bad_value","Choose one part to fit in each slot.")
                fitting_slots.add(slot_key)
            key=(owner,int(field["expected"][1]),int(field["slotKey"],16),int(item,16))
            addition_fits[key]=fit
            if own:
                own_only.add(key)
            if direct and not field["firstFit"]:
                replacements[key]=next(int(guid) for guid,_,selected in field["expected"][2] if selected)
            shop_effects[path]=(True,fit)
            (fitting_additions if fit else additions).append(dict(owner=owner,gun=fl.hexid(w),item=item))
            action="Add without fitting " if own else "Add and fit " if fit else "Add "
            note=" · "+field["ownNote"] if own and field["ownNote"] else ""
            effects.append(display_name(w)+" · "+owner.title()+" · "+action+field["label"]+note)
            continue
        owner,rows,field,caption=targets[path]
        if field["expected"]!=c["expected"]:
            raise error("stale_field","The gun or its fittings changed. Reload the save.")
        wanted=c["value"]
        if type(wanted) is not str or wanted not in field["options"]:
            raise error("bad_value","Choose a verified part on this gun.")
        if wanted==field["value"]:
            continue
        if "slotKey" in field:
            changed_slots.add((owner,*field["expected"][:2],field["slotKey"]))
        for r in rows:
            key=fl.hexid(r["item"])
            if key in (wanted,field["value"]):
                pos=r["pos"]
                if pos in flags[owner]:
                    raise error("not_editable","Overlapping weapon edits.")
                flags[owner][pos]=key==wanted
        effects.append(caption+" · "+field["options"][field["value"]]+" → "+field["options"][wanted])
    if fitting_slots & changed_slots:
        raise error("bad_value","Choose one fitting change for each slot.")
    for kit_key,space in kit_limits.items():
        available=space+(kit_key in released)
        if staged[kit_key]>available:
            raise error("bad_value",f"Only {available} more parts fit in this standard kit.")
    if not effects:
        return []
    save=fl.Save(data)
    text,_,invs,_=gg._states(data)
    save.set_text(gg.SEC,edit_flags(text,invs,flags,error))
    built=save.build()
    if fl.Save(built).secs!=save.secs:
        raise error("write_failed","Weapon verification failed.")
    if removals:
        built=remove_optics(built,removals,error)
        save=fl.Save(built)
    # The engine fits the first new part in an unfitted slot. Give the intended fit priority over ownership-only rows.
    additions=fitting_additions+additions
    if additions:
        prior=gg._states(built)[3]
        built,log=gg.items.apply(built,dict(add=additions))
        result=fl.Save(built)
        # items.apply also repairs pre-existing variant and garment unlocks.
        # Keep only verified attachment edits if replay proves every other delta.
        repairs=[entry for entry in log if entry.get("step")=="variant_unlock"]
        if repairs:
            import weaponunlocks
            isolated_save=fl.Save(save.build())
            isolated_save.set_text(gg.SEC,result.text(gg.SEC))
            candidate=isolated_save.build()
            replay,_=weaponunlocks.after_edit(candidate)
            if fl.Save(replay).secs!=result.secs or fl.Save(candidate).secs!=isolated_save.secs:
                raise error("write_failed","The shop could not isolate the requested parts.")
            built=candidate
            result=fl.Save(candidate)
            log=[entry for entry in log if entry.get("step")!="variant_unlock"]
        if (sum(entry.get("rows",0) for entry in log)!=len(additions)
                or any(entry.get("history")!=0 or entry.get("added")!={"attachment":entry["rows"]} for entry in log)
                or [e[0] for e in result.ents]!=[e[0] for e in save.ents]
                or [i for i,pair in enumerate(zip(result.secs,save.secs)) if pair[0]!=pair[1]]!=[save.index(gg.SEC)]
                or not gg.items._outside_unchanged(save.text(gg.SEC),result.text(gg.SEC),
                                                   {gg.NTH[c["owner"]] for c in additions})):
            raise error("write_failed","The shop could not add exactly the requested parts.")
        built=verify_shop_additions(built,prior,addition_fits,own_only,replacements,error)
    if looks:
        built=k17_appearance.apply(built,looks,error)
        final=gg._states(built)[3]
        for owner,parent,zone,key,preserve in looks:
            st=final[owner][1]
            actual=[(p["slot"],p["item"],st.eq.get(p["guid"]) is True) for p in st.view["rows"]
                    if p["parent_guid"]==parent and p["slot"] in k17_appearance.zone_slots(zone)
                    and (not preserve or st.eq[p["guid"]])]
            if sorted(actual)!=sorted((s,i,True) for s,i in k17_appearance.pairs_for(zone,key)):
                raise error("write_failed","The selected finish did not round-trip.")
    verified={}
    records,_=catalog(built,compare_slots=verified)
    fitted_by_path={v[2]:v[0] for v in verified.values() if v and v[2]}
    owned=shop_index(records)
    if any(fitted_by_path.get(c["path"])!=c["value"] for c in changes if c["path"] in targets):
        raise error("write_failed","Fitted parts did not round-trip.")
    if any((owned.get(path,{}).get("value"),owned.get(path,{}).get("fitted"))!=effect
           for path,effect in shop_effects.items()):
        raise error("write_failed","Shop ownership or fitting did not round-trip.")
    if any(owned[path]["expected"][2] for path,_,_ in removals):
        raise error("write_failed","The optic slot did not return to empty.")
    if editor.working_path.read_bytes()!=data:
        raise error("stale_field","Working save changed.")
    editor._commit(built,SECTION,"/gun_setup/batch","Weapon setup",None,effects)
    return effects
