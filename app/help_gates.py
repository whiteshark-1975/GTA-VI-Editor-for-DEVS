"""Exact story-linked Help unlock bytes and two observed profile references."""

from collections import defaultdict

import featurelib as fl
import progression_catalog as pc


MODE="help_gate"
CATALOG={
    "ac89b6e5":("Bank accounts and ATMs",6,("Checking account","Family account","ATMs")),
    "eaf13728":("Combat focus",6,("Combat focus",)),
    "ce0da2ba":("Pay ’n’ Spray",6,("Vehicle respray",)),
    "82f3759e":("Teamwork and switching",6,("Teamwork","Switch characters","Check on partner","Hang out","Drive together","Robbery together","Split up","Partner wanted heat","Smash and grab")),
    "bf441acf":("Hunting",2,("Tracking animals","Selling animals","Kill quality")),
    "e0a9593a":("Treasure hunting",15,("Treasure hunting",)),
    "64b18256":("Meditation",0,("Meditation",)),
    "2b6320a2":("Relationship level",6,("Relationship level",)),
    "e698e437":("Vehicle management",6,("Vehicle app","Destroyed vehicles","Vehicle management","Registration","Garage","Slim Jim","Stealing vehicles","Selling vehicles")),
    "05be160e":("Vehicle key cloner",6,("Vehicle key cloner phone plugin",)),
    "a91daa7f":("Selling goods to fences",6,("Selling goods",)),
}
TRIGGERS={
    "ac89b6e5":("unlock_flow_chapter_001_bank","Chapter 1 bank"),
    "eaf13728":("unlock_flow_intro_plane_dinner_date","Intro plane dinner date"),
    "ce0da2ba":("unlock_flow_keys_boss_car_collateral_completed","Keys boss car collateral completed"),
    "82f3759e":("unlock_flow_robbery_montage","Robbery montage"),
    "bf441acf":("unlock_flow_story000_hunting","Hunting"),
    "e0a9593a":("unlock_flow_story000_kenton_treasure_charter","Kenton treasure charter"),
    "64b18256":("unlock_flow_story000_meditation","Meditation"),
    "2b6320a2":("unlock_motel_wake_up","Motel wake-up"),
    "e698e437":("unlock_mo_tier_1","Mo tier 1"),
    "05be160e":("unlock_randy_tier_3","Randy tier 3"),
    "a91daa7f":("unlock_shop_rent_and_motel","Shop rent and motel"),
}
assert TRIGGERS.keys()==CATALOG.keys() and all(fl.h(name)==int(key,16) for key,(name,label) in TRIGGERS.items())
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


def snapshot(save):
    paths={}
    try:
        values=pc._unlock_states(save,paths)
    except READ_ERRORS:
        values={}
    rows=[]
    for key,(title,reference,topics) in CATALOG.items():
        row=dict(key=key,title=title,topics=topics,early=0,reference=reference,value=values.get(key),
                 triggerLookup=TRIGGERS[key][0],storyTrigger=TRIGGERS[key][1])
        if key in values and key in paths:
            section,path=paths[key]
            row["control"]=dict(section=section,path=path,mode=MODE,label="Saved gate byte",recordName=title,type="integer",value=values[key],expected=values[key],minimum=0,maximum=255)
        rows.append(row)
    return rows


def apply(stage,original,changes,error):
    save=fl.Save(stage.working_path.read_bytes())
    before={ (r["control"]["section"],r["control"]["path"]):r for r in snapshot(fl.Save(original)) if "control" in r }
    current={r["key"]:r for r in snapshot(save) if "control" in r}
    requested={};by_section=defaultdict(list)
    for change in changes:
        offered=before.get((change["section"],change["path"]))
        if not offered or type(change["expected"]) is not int or change["expected"]!=offered["value"]:
            raise error("stale_field","Review the saved Help gate again.")
        key=offered["key"]
        if key in requested or type(change["value"]) is not int or not 0<=change["value"]<=255:
            raise error("bad_value","Choose each verified gate once and enter a byte from 0 to 255.")
        now=current.get(key)
        if not now or now["control"]!=offered["control"]:
            raise error("stale_field","Another edit changed the saved Help gate. Review the changes separately.")
        requested[key]=change["value"]
        by_section[now["control"]["section"]].append(now)
    expected=pc._unlock_states(save)|requested
    for section,rows in by_section.items():
        index=save.index(int(section,16));text=save.secs[index]
        start,_=fl.walk(text,*rows[0]["control"]["path"].split("/")[1:-1])
        spans=fl.elements(text,start)
        replacements=[]
        for row in rows:
            left,right=spans[int(row["control"]["path"].rsplit("/",1)[-1])]
            if int(text[left:right])!=row["value"]:
                raise error("stale_field","The saved gate byte changed.")
            replacements.append((left,right,str(requested[row["key"]]).encode("ascii")))
        for left,right,value in sorted(replacements,reverse=True):text=fl.splice(text,left,right,value)
        save.set_text(int(section,16),text)
    built=save.build();parsed=fl.Save(built)
    if parsed.secs!=save.secs or pc._unlock_states(parsed)!=expected:
        raise error("write_failed","The Help gate edits did not verify.")
    stage._commit(built,"help_gate","/help_gate","Story-linked Help gates",{key:current[key]["value"] for key in requested},requested)
    return [f"{current[key]['title']} · Help gate byte {current[key]['value']} → {value}" for key,value in requested.items()]
