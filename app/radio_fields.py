"""Saved radio unlock flags with independent music-mix collection progress."""
import hashlib

import collectibles2 as coll
import featurelib as fl
import heistprep
import radio
import progress_fields as pf

MODE="radio_unlock"
SECTION=f"{radio.SEC:08x}"
PREFIX="/radio_unlock/"
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)
HIDDEN={
    "nine1nine_club":"Nine1Nine Club", "liquid_city":"Liquid City", "symphony_fm":"Symphony FM",
    "vice_city_fm":"Vice City FM", "the_chamber":"The Chamber", "emotion":"Emotion", "v_rock":"V-Rock",
    "stockyard_fm":"Stockyard FM", "ajax_gym":"Ajax Gym", "flash_fm":"Flash FM", "cocoteo_fm":"Cocoteo FM",
    "delights":"Delights", "vcrr":"VCRR", "back_country":"Back Country Radio",
}
HIDDEN_NAMES={fl.h("hidden_radio_"+key):"Hidden · "+label for key,label in HIDDEN.items()}


def snapshot(raw):
    save=fl.Save(raw)
    locations=[]
    try:
        tables=coll._tables(save.text(coll.SEC))
        pool=pf.EXTRA_COLLECTIONS["Music mix locations"]
        for name in ("Haitian","The Vault Radio"):
            keys=[key for label,key in pool.items() if label.startswith(name+" ")]
            unique=[key for key in keys if len(tables["U"]["pos"].get(key,[]))==1]
            found,other,missing=coll._found(tables,"U",unique)
            locations.append(dict(name=name,found=found,total=len(keys),unknown=other+missing+len(keys)-len(unique)))
    except READ_ERRORS:
        pass
    try:
        if sum(e[0]==radio.SEC for e in save.ents)!=1:raise fl.FeatureError("layout_changed")
        result=radio.read(raw)
        if result.get("problem"):raise fl.FeatureError("layout_changed")
        text=save.text(radio.SEC);_,rows=radio._rows(text)
        digest=hashlib.sha256(text).hexdigest()
        groups={};unknown=0
        for i,(st,tr,on,_) in enumerate(rows):
            if st not in groups:
                name=radio.STATIONS.get(st) or HIDDEN_NAMES.get(st)
                if not name:
                    unknown+=1;name=f"Unlabelled station {unknown}"
                groups[st]=dict(name=name,rows=[],talk=st==radio.VCRR,hidden=st in HIDDEN_NAMES)
            group=groups[st];n=len(group["rows"])+1
            row=dict(name=f"{'Talk episode' if group['talk'] else 'Track record'} {n}",unlocked=on)
            if not on:
                row["control"]=dict(mode=MODE,section=SECTION,path=PREFIX+str(i),type="boolean",value=False,
                    expected=[digest,st,tr],label="Unlock radio record",recordName=group["name"]+" · "+row["name"])
            group["rows"].append(row)
        vault=result["vault"]
        if vault["canUnlock"]:
            vault["control"]=dict(mode=MODE,section=SECTION,path=PREFIX+"vault",type="boolean",value=False,
                expected=[digest],label="Unlock station",recordName=vault["name"])
        return dict(groups=sorted(groups.values(),key=lambda g:(g["talk"],g["hidden"],g["name"])),vault=vault,
                    rows=result["rows"],lockedMusic=result["lockedMusic"],lockedTalk=result["lockedTalk"],locations=locations)
    except READ_ERRORS:
        return dict(problem="Saved radio flags could not be verified.",locations=locations)


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();save=fl.Save(raw)
        before,current=map(snapshot,(original,raw))
        def controls(data):
            return {r["control"]["path"]:r["control"] for r in [data.get("vault",{}),*(r for g in data.get("groups",[]) for r in g["rows"])] if "control" in r}
        old,now=map(controls,(before,current));seen=set();pick=set();vault=False
        for c in changes:
            path=c["path"];control=old.get(path)
            if c["section"]!=SECTION or c["value"] is not True or not control or c["expected"]!=control["expected"] or control!=now.get(path) or path in seen:
                raise error("stale_field","Review the saved radio flags again. Choose each record once.")
            seen.add(path)
            if path==PREFIX+"vault":vault=True
            else:pick.add(int(path.removeprefix(PREFIX)))
        text=save.text(radio.SEC);_,rows=radio._rows(text)
        music={i for i,(st,_,on,_) in enumerate(rows) if not on and st!=radio.VCRR}
        all_locked={i for i,(_,_,on,_) in enumerate(rows) if not on}
        # The engine already verifies full music/all and independent Vault writes.
        if not pick or pick==music or pick==all_locked:
            choice={"unlock":"all" if pick==all_locked and pick else "music" if pick else None,"vault":vault}
            built,_=radio.apply(raw,choice)
        else:
            updated=text
            if vault:
                span,state=radio._stations(text)
                if state!="off":raise fl.FeatureError("layout_changed")
                updated=updated[:span[0]]+radio.VAULT_ON+updated[span[1]:]
            for i in sorted(pick,reverse=True):
                start,end=rows[i][3]
                if text[start:end]!=b"false":raise fl.FeatureError("layout_changed")
                updated=updated[:start]+b"true"+updated[end:]
            save.set_text(radio.SEC,updated);built=save.build()
            heistprep._others_unchanged(raw,built,radio.SEC,updated)
        # Independently reproduce exact intended bytes and verify all sections, regardless of path.
        desired=text
        if vault:
            (start,end),state=radio._stations(text)
            if state!="off":raise fl.FeatureError("layout_changed")
            desired=desired[:start]+radio.VAULT_ON+desired[end:]
        for i in sorted(pick,reverse=True):
            start,end=rows[i][3];desired=desired[:start]+b"true"+desired[end:]
        heistprep._others_unchanged(raw,built,radio.SEC,desired)
        if [(st,tr,on) for st,tr,on,_ in radio._rows(desired)[1]]!=[(st,tr,on or i in pick) for i,(st,tr,on,_) in enumerate(rows)]:
            raise fl.FeatureError("verify_failed")
        if vault and radio._stations(desired)[1]!="on":raise fl.FeatureError("verify_failed")
        stage._commit(built,SECTION,PREFIX,"Radio unlock flags",None,len(pick)+int(vault))
        effects=[]
        if pick:effects.append(f"Radio · {len(pick & music)} music/hidden records · {len(pick-music)} VCRR talk episodes unlocked.")
        if vault:effects.append("The Vault Radio · Station unlocked. Music mix location discoveries unchanged.")
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","Saved radio flags could not be verified. Nothing applied.") from exc
