"""Additional cabinet stats identified by owner, base, qualifier and storage type."""
import json
import re
import math


SCRIPT = "8f773abc"
STATE = "/$0x24d043f2/$0x8f773abc/$0x45a134ec"


def script_state(save):
    def unique(pairs):
        if len(dict(pairs))!=len(pairs):
            raise ValueError("Duplicate script key")
        return dict(pairs)
    if sum(e[0]==int(SCRIPT,16) for e in save.ents)!=1:
        return {}
    try:
        node=json.loads(save.text(int(SCRIPT,16)),object_pairs_hook=unique)
        for key in STATE.split("/")[1:]:
            node=node[key]
    except (ValueError,TypeError,KeyError):
        return {}
    return node if isinstance(node,dict) else {}


def cabinet_scores(save):
    """Keep unknown cabinets in stored order and bind each edit to its cabinet ID."""
    state=script_state(save)
    result=[]
    for key in ("$0x6d50996e","$0x6b07e995"):
        slots=state.get(key)
        if not isinstance(slots,list):
            continue
        def identity(slot):
            entry=slot.get("$0x688ae941") if isinstance(slot,dict) else None
            return entry.get("$data") if isinstance(entry,dict) else None
        ids=list(map(identity,slots))
        for i,(slot,cid) in enumerate(zip(slots,ids)):
            if not isinstance(cid,str) or not re.fullmatch("0x[0-9a-f]{8}",cid) or not int(cid,16) or ids.count(cid)!=1:
                continue
            def add(name,suffix,value,kind):
                if type(value) is not kind or (kind is int and not 0<=value<=2147483647):
                    return
                result.append(dict(section=SCRIPT,path=f"{STATE}/{key}/{i}/{suffix}",mode="arcade_script",
                                   label=name,type="boolean" if kind is bool else "integer",
                                   value=value,expected=[cid,value],minimum=0))
            if key=="$0x6d50996e":
                add(f"Leaderboard {i+1} · Score","$0x18ad8439",slot.get("$0x18ad8439"),int)
                continue
            for level,k in enumerate(("$0x125d4d6e","$0xe6fa83b3","$0x257a4d13"),1):
                row=slot.get(k)
                if not isinstance(row,dict):
                    continue
                prefix=f"Hunter {i+1} · Level {level}"
                add(prefix+" high score",k+"/$0x5de5557a",row.get("$0x5de5557a"),int)
                add(prefix+" unlock flag",k+"/$0x232757ed",row.get("$0x232757ed"),bool)
    return result


def world_fields(save):
    """Only existing slots in the arcade world blocks. Never infer a cabinet ID."""
    state=script_state(save)
    result=[]
    def add(group,label,path,value,kind=int,minimum=0,unit=None):
        if type(value) is not kind:
            return
        if kind is int and not minimum<=value<=2147483647:
            return
        if kind is float and (not math.isfinite(value) or abs(value)>3.4028234663852886e38):
            return
        result.append(dict(section=SCRIPT,path=STATE+path,mode="arcade_script",
                           label=label,type={int:"integer",float:"number",bool:"boolean"}[kind],
                           value=value,minimum=minimum,unit=unit,scriptGroup=group))
    puzzle="$0xbf0d99ef"
    world=state.get(puzzle)
    if isinstance(world,dict):
        for key,label in (("$0x952242d1","Puzzle completion bitset"),("$0xa401d8b2","World flags"),
                          ("$0x6ebf7b21","Randomisation seed"),("$0xa3754101","Unknown value 1"),
                          ("$0x04f56d95","Unknown value 2")):
            add("Puzzle world",label,f"/{puzzle}/{key}",world.get(key),minimum=-2147483648)
        position=world.get("$0x3379a8a7")
        if isinstance(position,dict):
            for axis in "xyz":
                add("Puzzle world","Position "+axis.upper(),f"/{puzzle}/$0x3379a8a7/${axis}",position.get("$"+axis),float)
        add("Puzzle world","Heading",f"/{puzzle}/$0xe07b4d37",world.get("$0xe07b4d37"),float)
        for key,label in (("$0x820021a8","Randomisation iteration"),("$0xf00d2580","Unidentified puzzle slot")):
            array=world.get(key)
            if isinstance(array,dict) and array.get("$content")=="int_array" and isinstance(array.get("$data"),list):
                for i,value in enumerate(array["$data"]):
                    add("Puzzle slots",f"{label} {i+1}",f"/{puzzle}/{key}/$data/{i}",value,minimum=-2147483648)
    shooter="$0xb934af6a"
    player=state.get(shooter)
    if isinstance(player,dict):
        for key,label in (("$0x43362dbe","Elapsed time"),("$0x38949341","Enemies killed"),
                          ("$0x80d7f268","Current weapon ID"),("$0x2d28cfda","World flags"),
                          ("$0xb42bea57","Unknown shooter value")):
            add("Twin-stick shooter",label,f"/{shooter}/{key}",player.get(key),
                unit="ms" if key=="$0x43362dbe" else None,
                minimum=0 if key in ("$0x43362dbe","$0x38949341") else -2147483648)
    slots=state.get("$0xd6b0d3fd")
    if isinstance(slots,list):
        for i,slot in enumerate(slots):
            if not isinstance(slot,dict):
                continue
            for key,label in (("$0x232757ed","Unlocked"),("$0xa00382ed","Ammo"),("$0xa99c100b","Weapon type")):
                add("Twin-stick shooter",f"Slot {i+1} · {label}",f"/$0xd6b0d3fd/{i}/{key}",slot.get(key),
                    bool if key=="$0x232757ed" else int)
    return result


def survivor_fields(save):
    """Only existing scalar slots. A card array is not a history of runs."""
    node=script_state(save)
    result=[]
    def append(label,path,value,minimum):
        if type(value) is int and minimum<=value<=2147483647:
            result.append(dict(section=SCRIPT,path=STATE+path,mode="arcade_script",
                               label=label,type="integer",value=value,minimum=minimum,
                               cabinetGroup="Run and card data · Experimental"))
    run=node.get("$0x0ee9fd77")
    if isinstance(run,dict):
        append("Current run","/$0x0ee9fd77/$0x9cd89bd0",run.get("$0x9cd89bd0"),0)
        append("Card bitset · raw","/$0x0ee9fd77/$0xb7a7a159",run.get("$0xb7a7a159"),0)
    cards=node.get("$0xdd4657bd")
    if isinstance(cards,list):
        for i,card in enumerate(cards):
            if isinstance(card,dict):
                append(f"Card slot {i+1} · Level",f"/$0xdd4657bd/{i}/$0xd23696be",card.get("$0xd23696be"),-1)
    return result

# Verified catalog names. Keep the existing display order by saved qualifier.
PUZZLES = (
    (0x15598837, "Unidentified puzzle 01"),
    (0x430dfe47, "Unidentified puzzle 02"),
    (0x49fcfa83, "Tattoo unlock puzzle"),
    (0xaa1a624b, "Pier door phone puzzle"),
    (0xd1e5c2cd, "Shipping container door sliding puzzle"),
    (0xdc865345, "Beach shack door sliding puzzle"),
)
CREDITS = (
    (0x1012b3dc, 2), (0x26d9e775, 29), (0x367d059f, 12), (0x3a218aac, 33), (0x3cd215a1, 23),
    (0x4bb52dd3, 32), (0x4e90391d, 22), (0x50b63a11, 11), (0x6360df66, 10), (0x722c001c, 20),
    (0x7b7190a7, 25), (0x88452936, 15), (0x89baad39, 24), (0x8ff13393, 9), (0x96f0c196, 6),
    (0x9a82cdb1, 14), (0x9c5a4c65, 8), (0x9e8cd385, 31), (0xa1e55f8e, 21), (0xaa806dac, 13),
    (0xaa8ce8ca, 7), (0xab43ea3c, 5), (0xafd9761e, 30), (0xb4fe83c0, 28), (0xb98006b8, 4),
    (0xc38c9fc4, 19), (0xc80fa3d7, 3), (0xcccfb24a, 18), (0xdcda525f, 17), (0xdf26d810, 27),
    (0xe5f75fa6, 1), (0xed6cf49c, 26), (0xef14f6d4, 16),
)
ZONES = (
    (0x2b2ee533, "Residential"), (0x2f59d238, "Slums"), (0x39b1807e, "Prologue"),
    (0x3b30477e, "Epilogue"), (0x4ce2f7e6, "Data Vault"), (0x98a297ba, "Drug Lab"),
    (0xabfc87e8, "Arena"),
)


def weapons(specs, suffix):
    for name, spec in specs:
        key = "weaponspec_" + spec + suffix
        yield "Weapon kills", name + " · Kills", "kills", "int32", key
        yield "Time held · raw", name + " · Held duration", "heldduration", "int64", key
    yield "Favourite weapon", "Favourite weapon kills", "favoritekills", "int32", "weapon"
    yield "Favourite weapon", "Favourite held duration · raw", "favoriteheldduration", "int64", "weapon"
    yield "Advanced · Identifiers", "Weapon ID", "favoriteid", "u32", "weapon"
    yield "Advanced · Identifiers", "Weapon label ID", "favoritelabel", "u32", "weapon"


def schema(owner):
    if owner == "arcadegametenebrae":
        yield "Exploration", "Distance on foot · raw", "dist", "float", "travelledfoot"
        for i in range(1, 12):
            yield "Notebook pages found", f"Page {i}", "notebookpagediscovered", "bool", f"page{i}"
        for i in range(1, 21):
            yield "Shadow creatures seen", f"Shadow creature {i}", "shadowcreaturesighting", "bool", f"shadowcreature{i}"
        for q, title in (("bunker","Bunker"),("arches","Arches"),("void","Void")):
            yield "Puzzles solved", title + " puzzle", "puzzlesolved", "bool", q+"puzzle"
        for i in range(3):
            yield "Puzzles solved", f"Beach sliding puzzle {i}", "puzzlesolved", "bool", f"beachslidingpuzzle{i}"
        for key, label in PUZZLES:
            yield "Puzzles solved", label, "puzzlesolved", "bool", key
        for key, number in CREDITS:
            yield "Credits seen", f"Credit {number}", "creditseen", "bool", key
    elif owner == "arcadegamebangforyourbuck":
        yield "Stage results", "Highest grade total", "stagescompletedwithhighestgrade", "int32", "total"
        for i in range(1, 4):
            for label, base in (("Completed","stagecompleted"), ("Highest grade","stagecompletewithhighestgrade"),
                                ("100% accuracy","completestagewith100percentaccuracy"),
                                ("Grade B with rifle only","earngradebusingonlyrifle")):
                yield "Stage results", f"Stage {i} · {label}", base, "bool", f"bangforyourbuckstage{i:03}"
        for q in ("rifle","shotgun","minigun","buck","doe","trophy","critter","crate","biggestchain"):
            label = "Biggest chain" if q=="biggestchain" else q.capitalize()+" · Kills"
            yield "Kills and chains", label, "kills", "int32", q
    elif owner == "arcadegamesurvivor":
        yield "Combat", "Kill streak", "kills", "int32", "streak"
        for q,label in (("successful","Successful extraction"),("noredraws","No redraws"),
                        ("trustingtheprocess","Trusting the Process"),("mode666","Mode 666"),
                        ("killstreak666","Kill streak 666"),("mode666trustingtheprocess","Mode 666 · Trusting the Process")):
            yield "Extraction challenges", label, "challengecompleted", "bool", q+"extraction"
        yield from weapons((("RPG","launched_rpg"),("Combat MG","heavy_combatmg"),("Hunting rifle","tacrifle_hunting"),
                            ("Assault rifle","autorifle_assault"),("Double shotgun","shotgun_double"),
                            ("Auto shotgun","shotgun_auto"),("Polymer pistol","pistol_polymer"),
                            ("Micro SMG","smg_micro"),("Heavy revolver","revolver_heavy")), "_default")
        yield "Advanced · Identifiers", "Card label ID", "favoritelabel", "u32", "card"
        yield "Advanced · Unverified flag", "Best score flag", "bestscore", "bool", 0
    elif owner == "arcadegametimejackersrewind":
        yield "Run stats", "One life without optional TUC", "completeinonelifenooptionaltuc", "bool", 0
        yield "Run stats", "Time in slow motion · raw", "timespentinslow", "int64", 0
        yield "Run stats", "Enemy kills", "kills", "int32", "enemy"
        yield from weapons(((".50 pistol","pistol_fiftycal"),("Assault shotgun","shotgun_assault"),
                            ("Special rifle","autorifle_special")), "_arcade_topdown")
        for key, label in ZONES:
            yield "Zones completed", label, "zonecompleted", "bool", key
