"""Standard-kit appearance changes using controlled K17 tests and exact fitted sets."""
from collections import defaultdict
import featurelib as fl
import items
from gun_finish_catalog import OBSERVED_FINISHES
from gun_labels import NAMES

WEAPON=0x58a6daa2
KIT=0xc8a93ddc
# Each choice is an atomic set of (slot, item) pairs. No guessed tints.
ZONES={
    "frame":("Primary frame",{
        "darkbronze":("Coatrez Metallic · Dark Bronze",((0xcf468d2a,0x8c4b46b0),(0x8d89d952,0x8890f5ad))),
        "military":("Polymer Dye · Military",((0xcf468d2a,0x9925ce6d),(0x8d89d952,0x938c431a))),
        "bronze":("Coatrez Metallic · Light Bronze",((0xcf468d2a,0x8c4b46b0),(0x8d89d952,0x3e042c7e)))}),
    "secondary":("Secondary parts and attachments",{
        "gold":("Polished Gold",((0xcb1baf9f,0xc2198643),)),
        "glydon":("Glydon Coating Gloss",((0xcb1baf9f,0x9f1ff450),)),
        "bronze":("Coatrez Metallic · Light Bronze",((0xcb1baf9f,0x4584c959),(0x45302dec,0xcee3900d)))}),
    "minor":("Minor parts and attachments",{
        "gold":("Polished Gold",((0x3dad1679,0xafbd4838),)),
        "nickel":("Nickel Boron Coating",((0x3dad1679,0x0b6adb93),)),
        "panther":("Coatrez Matte · Panther",((0x3dad1679,0xeda7df36),(0xaa5f82d3,0xee29ef74)))}),
    "internal":("Internal mechanism",{
        "gold":("Polished Gold",((0x79f7931e,0x7cb117e3),)),
        "steel":("Stainless Steel",((0x79f7931e,0x3807ce70),)),
        "panther":("Coatrez Matte · Panther",((0x79f7931e,0x4fe8e2df),(0x197d1eb0,0xc0102aee)))}),
    "polymer":("Polymer furniture",{
        "darkbronze":("Coatrez Metallic · Dark Bronze",((0xc312a58a,0x5746bc56),(0x9d70dbeb,0x66c46719))),
        "coyote":("Polymer Dye · Coyote",((0xc312a58a,0x1d5511e3),(0x9d70dbeb,0x9aa78c44))),
        "stealth":("Polymer Dye · Stealth",((0xc312a58a,0x1d5511e3),(0x9d70dbeb,0xe969d86d)))}),
    "wrap":("Wrap",{"tropical":("Transparent Tropical · Topcoat",((0xe52c5697,0xf4e5e1e4),(0x06ff21b4,0x4c6fb916)))})
}

CHANNELS={(WEAPON,KIT):list(ZONES)}
LABELS={"metalinner":"Internal metal","metalprimary":"Primary metal","metalsecondary":"Secondary metal",
        "metaltertiary":"Tertiary metal","syntheticprimary":"Primary synthetic",
        "syntheticsecondary":"Secondary synthetic","wrap":"Wrap"}
SLOTS={zone:{s for _,pairs in choices.values() for s,_ in pairs} for zone,(_,choices) in ZONES.items()}
for weapon,kit,material,name,pairs,count,engine_match in OBSERVED_FINISHES:
    if count<2 and not engine_match:
        raise ValueError("Unverified finish")
    channel=f"{weapon:08x}-{kit:08x}-{material}"
    if channel not in ZONES:
        CHANNELS.setdefault((weapon,kit),[]).append(channel)
        ZONES[channel]=(LABELS[material],{})
        # A special coating consumes the whole material. Guard the tint even
        # when this gun has only been seen with a one-row coating.
        SLOTS[channel]=SLOTS["wrap"] if material=="wrap" else {
            s for s,token in NAMES.items() if token in
            ("slotid_weapondeco_material_"+material+"_finish","slotid_weapondeco_material_"+material+"_tint")}
    if len(SLOTS[channel])!=2 or any(s not in SLOTS[channel] for s,_ in pairs):
        raise ValueError("Unexpected appearance slot")
    ZONES[channel][1]["-".join(f"{i:08x}" for _,i in pairs)]=(name,pairs)

# Exact shop templates supplement observed material combinations. A coating
# with no tint is represented atomically by its one finish row.
from gun_shop_builds import material_recipes, material_label
SHOP_FINISHES=set()
for weapon,kit,material,pairs,group in material_recipes():
    slots={fl.h('slotid_weapondeco_material_'+material+'_'+kind) for kind in ('finish','tint')}
    channels=CHANNELS.setdefault((weapon,kit),[])
    channel=next((z for z in channels if SLOTS[z]==slots),None)
    if channel is None:
        channel=f"{weapon:08x}-{kit:08x}-{material}"
        channels.append(channel)
        SLOTS[channel]=slots
        ZONES[channel]=(LABELS[material],{})
    choices=ZONES[channel][1]
    if any(set(known)==set(pairs) for _,known in choices.values()):
        continue
    label=' · '.join(material_label(group[kind]) for kind in ('finish','tint') if kind in group)
    key='-'.join(f'{item:08x}' for _,item in pairs)
    choices[key]=(label,pairs)
    SHOP_FINISHES.add((weapon,kit,material,pairs))


# Existing rows only. The save must contain the pattern and topcoat on this
# exact standard kit. These are experimental fits, never new inventory grants.
OWNED_ONLY={
    "362c337e-c4eef685-wrap":{"transparent":("Transparent Tropical · Topcoat",((0x06ff21b4,0x4c6fb916),(0xe52c5697,0xf4e5e1e4)))},
    "298d4e30-ca5732be-wrap":{"tropical":("Tropical · Topcoat",((0x06ff21b4,0x36122a02),(0xe52c5697,0xf4e5e1e4)))}
}

def zone_slots(zone):
    return SLOTS[zone]

def offers(gun,owner,prefix,section):
    channels=CHANNELS.get((gun.w,gun.std["item"]))
    if not channels:
        return []
    parts=gun.kids(gun.std["guid"])
    fields=[]
    for zone in channels:
        label,choices=ZONES[zone]
        slots=zone_slots(zone)
        current=[p for p in parts if p["slot"] in slots]
        if any(p["list"]!=1 or type(gun.st.eq.get(p["guid"])) is not bool or gun.kids(p["guid"]) for p in current):
            continue
        stored={(p["slot"],p["item"]) for p in current}
        if len(stored)!=len(current):
            continue
        if zone in OWNED_ONLY:
            choices={**choices,**{key:choice for key,choice in OWNED_ONLY[zone].items()
                      if stored.issuperset(choice[1])}}
        present=sorted((p["slot"],p["item"]) for p in current if gun.st.eq[p["guid"]])
        preserve=len(present)!=len(current) or any(set(pairs)<=stored for _,pairs in OWNED_ONLY.get(zone,{}).values())
        value=next((key for key,(_,pairs) in choices.items() if sorted(pairs)==present),None)
        if present and not value:
            continue
        options={"clear":"Remove saved finish" if label!="Wrap" else "Remove wrap"} if present else {"keep":"Leave unchanged"}
        if preserve and present:
            options["clear"]="Unequip · keep owned options"
        for key,(name,pairs) in choices.items():
            if preserve:
                used=stored.union(pairs)
                if any(sum(s==slot for s,_ in used)>items.GAME_MAX_PER_SLOT for slot in slots):
                    continue
            else:
                used=pairs
            if len(parts)-len(current)+len(used)<=max(len(parts),items.GAME_MAX_PARTS) and not any(
                    p["slot"] not in slots and p["item"]==i for p in parts for _,i in pairs):
                options[key]=name
        if len(options)>1 and (value or "keep") in options:
            fields.append(dict(label=label,section=section,mode="gun_setup",type="string",
                               path=prefix+"/appearance/"+zone,value=value or "keep",options=options,
                               appearance=True,recipe=True,preserve=preserve,
                               expected=[str(gun.row["guid"]),str(gun.std["guid"]),len(parts),
                                         [[str(p["guid"]),fl.hexid(p["item"]),gun.st.eq[p["guid"]]] for p in current]]))
    return fields

def pairs_for(zone,key):
    if key in OWNED_ONLY.get(zone,{}):
        return OWNED_ONLY[zone][key][1]
    return () if key=="clear" else ZONES[zone][1][key][1]

def apply(data,requests,error):
    """Use the engine's column writer and parent/GUID verification for all new rows."""
    save=fl.Save(data)
    text=save.text(items.SEC)
    _,invs=items.guns._inventories(text)
    high,used,low=items._console(invs)
    def guid():
        nonlocal low
        low+=1
        if low>items.M32 or ((high<<32)|low) in used:
            raise fl.FeatureError("guid_overflow")
        return items._signed((high<<32)|low)
    grouped=defaultdict(list)
    for owner,parent,zone,key,preserve in requests:
        grouped[owner].append((parent,zone,key,preserve))
    for owner,edits in grouped.items():
        nth=items.NTH[owner]
        top,original=items.guns._inventories(text)
        inv=original[nth]
        view=items.guns._view(inv,owner)
        quantities=items._column(inv[items.LISTS[0]][items.Q])
        capacity={parent:max(items.GAME_MAX_PARTS,sum(p["parent_guid"]==parent for p in view["rows"]))
                  for parent,_,_,_ in edits}
        rows=[]
        drop=set()
        for parent,zone,key,preserve in edits:
            present=[p for p in view["rows"] if p["parent_guid"]==parent and p["slot"] in zone_slots(zone)]
            if any(p["list"]!=1 or quantities[p["pos"]]!=1 for p in present):
                raise error("bad_value","This finish has an unexpected quantity or inventory type.")
            desired=pairs_for(zone,key)
            if key in OWNED_ONLY.get(zone,{}) and not set(desired)<={(p["slot"],p["item"]) for p in present}:
                raise error("stale_field","The saved wrap or topcoat is missing.")
            if not preserve:
                drop.update(p["pos"] for p in present if (p["slot"],p["item"]) not in desired)
            rows.extend((parent,s,i) for s,i in desired if not any(
                (p["slot"],p["item"])==(s,i) for p in present))
        if drop:
            reduced=items._drop_edit(text,nth,inv,{1:drop})
            if not items._outside_unchanged(text,reduced,{nth}):
                raise fl.FeatureError("verify_failed")
            top,original=items.guns._inventories(reduced)
            items._drop_verify(inv,original[nth],owner,{1:drop})
            inv=original[nth]
            view=items.guns._view(inv,owner)
            text=reduced
        if not rows:
            continue
        if items.item_over(len(view["items"]),len(rows),owner):
            raise items.item_limit(owner,len(view["items"]),len(rows))
        plan=items._Plan(owner,None)
        for parent,slot,item in rows:
            children=[p for p in view["rows"] if p["parent_guid"]==parent]
            if (len(children)+sum(q[0]==parent for q in rows)>capacity[parent]
                    or sum(p["slot"]==slot for p in children)>=items.GAME_MAX_PER_SLOT
                    or any(p["item"]==item for p in children)):
                raise error("bad_value","Check the kit capacity and selected finishes.")
            plan.add(1,item,slot,("old",parent),eq=True)
        values,parents,entries,_=items._layout(plan,inv,guid)
        text=items._edit(text,nth,inv,values,parents,entries,[])
        updated,after=items.guns._inventories(text)
        if (len(original)!=len(after) or any(a!=b for i,(a,b) in enumerate(zip(original,after)) if i!=nth)
                or {k:v for k,v in top.items() if k!=items.K_INVS}!=
                   {k:v for k,v in updated.items() if k!=items.K_INVS}):
            raise fl.FeatureError("verify_failed")
        items._verify(inv,after[nth],owner,values,parents,entries,[],plan)
    save.set_text(items.SEC,text)
    built=save.build()
    if fl.Save(built).secs!=save.secs:
        raise fl.FeatureError("verify_failed")
    return built
