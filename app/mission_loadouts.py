"""Verified mission equipment references, with ordinary base-weapon offers."""

import csv
import hashlib
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

import base_weapon_grants as grants
import featurelib as fl
import guns
import variant_fields


CATALOG=Path(__file__).with_name("mission-loadouts.json")
LABELS={
    "LO_CLB_VIDEO_BAT_LUCIA":"Bat and sidearm",
    "LO_ROB_DRIVE_JASON_RIFLE":"Rifle equipped",
    "LO_MNY_KIDNP_LUCIA":"Suppressed sidearm and tools",
    "LO_BIL_PRECI_JASON_ARMOURY":"Armoury rifle",
    "LO_BIL_PENT_LUCIA_B":"ES9 sidearm",
    "LO_BIL_PENT_LUCIA_M":"DRX sidearm",
    "LO_BIL_PENT_JASON":"Sidearm and rifle",
    "LO_BIL_FINAL_JASON":"ES9 sidearm",
    "LO_AIR_FINAL_LUCIA_PISTOL":"Sidearm only",
    "LO_AIR_FINAL_JASON_PISTOL_SUPPRESSED":"Suppressed sidearm equipped",
    "LO_AIR_FINAL_LUCIA_RIFLE":"Sidearm and equipped rifle",
    "LO_COA_RAID_JASON":"Sniper and backup weapons",
    "LO_COA_RAID_JASON_EQUIPPED":"Sniper equipped",
    "LO_COA_RAID_LUCIA":"Marksman and sidearms",
    "LO_COA_RAID_LUCIA_PISTOL_EQUIPPED":"Sidearm equipped",
    "LO_COA_RAID_LUCIA_RIFLE_EQUIPPED":"Marksman equipped",
    "LO_COA_RAID_LUCIA_RIFLE_ALT_EQUIPPED":"VF-G1 equipped",
    "LO_COA_RAID_LUCIA_AKIMBO":"Marksman and VF-G1",
    "LO_COA_RAID_LUCIA_AKIMBO_EQUIPPED":"Marksman and equipped VF-G1",
    "LO_COA_RAID_LUCIA_NET":"Launcher and VF-G1",
    "LO_COA_RAID_LUCIA_NET_EQUIPPED":"Launcher equipped and VF-G1",
    "LO_COA_SHIP_JASON":"Rifle, backup weapons and tools",
    "LO_COA_SHIP_LUCIA":"Sidearm, marksman and tools",
    "LO_INT_CHASE_JASON":"ES9 sidearm",
}
FLAGS={"EquipThisWeapon":"Equipped in mission","InfiniteAmmo":"Infinite ammo in mission"}


def build(source):
    groups={}
    with Path(source).open(encoding="utf8",newline="") as handle:
        for row in csv.DictReader(handle,delimiter="\t"):
            key=row["Loadout"]
            if (guns.J(row["Specification"])!=int(row["Weapon ID"],16) or
                    guns.J(row["Reference"])!=int(row["Reference ID"],16) or row["Character"] not in ("Jason","Lucia")):
                raise ValueError(f"Invalid weapon or owner in {key}")
            name=row["Mission title"] or ("Raid scene · Title unverified" if key.startswith("LO_COA_RAID_") else "Finale scene · Title unverified")
            group=groups.setdefault(key,dict(id=key,mission=name,name=LABELS[key],owner=row["Character"],gear=[]))
            if group["owner"]!=row["Character"] or group["mission"]!=name or int(row["Position"])!=len(group["gear"])+1:
                raise ValueError(f"Inconsistent loadout {key}")
            group["gear"].append(dict(id=row["Weapon ID"],name=row["Name"],ammo=int(row["Ammo"]) if row["Ammo"] else None,
                flags=[FLAGS[flag] for flag in row["Flags"].split()],recipe=row["Engine recipe"]=="Yes",tab=variant_fields.weapon_tab(row["Specification"])))
    if set(groups)!=set(LABELS):
        raise ValueError("Missing or unknown mission loadout")
    return list(groups.values())


@lru_cache(maxsize=1)
def catalog():
    return json.loads(CATALOG.read_text(encoding="utf8"))


def snapshot(save):
    data=catalog()
    inventory={}
    revision=None
    try:
        if sum(e[0]==guns.SEC for e in save.ents)!=1:
            raise fl.FeatureError("inventory_damaged")
        text,inventories=grants.inventory(save)
        revision=hashlib.sha256(text).hexdigest()
        for who in guns.NTH:
            try:
                state=grants.items._State(inventories[guns.NTH[who]],who)
                count=Counter(row["item"] for row in state.view["rows"] if row["list"]==3)
                present={row["item"] for row in state.view["rows"]}
                inventory[who]=(state,count,present)
            except grants.READ_ERRORS:
                continue
    except grants.READ_ERRORS:
        pass
    groups=[]
    for group in data:
        who=group["owner"].lower()
        gear=[]
        for row in group["gear"]:
            ident=int(row["id"],16)
            item=dict(row)
            if who not in inventory:
                item["reason"]="Inventory could not be verified"
            else:
                state,count,present=inventory[who]
                if count[ident] or (not row["recipe"] and ident in present):
                    item["reason"]="Already owned" if count[ident] else "Present in inventory"
                elif not row["recipe"]:
                    item["reason"]="No verified base weapon grant"
                else:
                    offer=grants.offer(who,ident,revision,state,count[ident])
                    if offer.get("path"):
                        item["control"]=offer
                    else:
                        item["reason"]=offer["reason"]
            gear.append(item)
        groups.append(dict(group,gear=gear))
    return groups


if __name__=="__main__":
    source=CATALOG.parent.parent/"local-knowledge/progress/mission-loadouts.tsv"
    CATALOG.write_text(json.dumps(build(source),ensure_ascii=False,separators=(",",":")),encoding="utf8")
