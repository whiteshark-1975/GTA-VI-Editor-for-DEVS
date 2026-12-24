"""Known mod-shop tutorial rows, with exact record-preserving add/remove."""

import hashlib
import json

import featurelib as fl
import heistprep
import shopintros as shops


MODE="shop_intro"
SECTION=f"{shops.SEC:08x}"
PREFIX="/shop_intro/"
READ_ERRORS=(fl.FeatureError,fl.money.SaveError,ValueError,TypeError,KeyError,IndexError)


def snapshot(data):
    try:
        save=fl.Save(data)
        if sum(e[0]==shops.SEC for e in save.ents)!=1:
            raise fl.FeatureError("layout_changed")
        text=save.text(shops.SEC)
        (a,b),_,ids,_=shops._list(text)
        actual=shops.read(data)
        if actual.get("problem"):
            raise fl.FeatureError("layout_changed")
        fingerprint=hashlib.sha256(text[a:b]).hexdigest()
        rows=[]
        for item in actual["shops"]:
            row=dict(item)
            row["control"]=dict(section=SECTION,path=PREFIX+item["id"],mode=MODE,label="Tutorial seen",
                recordName=item["name"],value=item["seen"],type="boolean",expected=[fingerprint,item["seen"]])
            rows.append(row)
        return dict(rows=rows,seen=actual["seen"],unlabelled=sum(i not in shops.SHOPS for i in ids))
    except READ_ERRORS:
        return dict(rows=[],problem="The saved mod shop tutorial list could not be verified.")


def apply(stage,original,changes,error):
    if not changes:
        return []
    try:
        raw=stage.working_path.read_bytes()
        before,current=map(snapshot,(original,raw))
        old_fields={r["control"]["path"]:r["control"] for r in before["rows"]}
        new_fields={r["control"]["path"]:r["control"] for r in current["rows"]}
        desired={}
        for change in changes:
            key=change["path"]
            if change["section"]!=SECTION or type(change["value"]) is not bool or key not in old_fields:
                raise error("bad_value","Choose a verified mod shop tutorial.")
            ident=int(key.removeprefix(PREFIX),16)
            if ident in desired:
                raise error("bad_value","Choose each tutorial once.")
            item=old_fields[key]
            expected=change["expected"]
            if (not isinstance(expected,list) or len(expected)!=2 or type(expected[1]) is not bool
                    or item["expected"]!=expected or item!=new_fields.get(key)):
                raise error("stale_field","Review the saved mod shop tutorials again.")
            desired[ident]=change["value"]
        save=fl.Save(raw)
        text=save.text(shops.SEC)
        (a,b),spans,ids,_=shops._list(text)
        kept=[(ident,text[x:y]) for ident,(x,y) in zip(ids,spans) if desired.get(ident,True)]
        added=[ident for ident in shops.SHOPS if desired.get(ident) is True and ident not in ids]
        new_ids=[ident for ident,_ in kept]+added
        records=[row for _,row in kept]+[shops.ROW % ident for ident in added]
        replacement=b'['+b','.join(records or [shops.EMPTY_ROW])+b']'
        updated=text[:a]+replacement+text[b:]
        _,_,read_ids,read_empty=shops._list(updated)
        if read_ids!=new_ids or read_empty!=(not new_ids):
            raise fl.FeatureError("verify_failed")
        document=json.loads(text)
        document[shops.SCRIPT][fl.key(shops.SEC)][shops.INNER][shops.K_INTROS]=json.loads(replacement)
        if json.loads(updated)!=document:
            raise fl.FeatureError("verify_failed")
        if updated!=text:
            save.set_text(shops.SEC,updated)
            built=save.build()
            heistprep._others_unchanged(raw,built,shops.SEC,updated)
            stage._commit(built,SECTION,PREFIX,"Mod shop tutorials",len(ids),len(new_ids))
        removed=sum(ident not in new_ids for ident in ids)
        return [f"Mod shop tutorials · {len(added)} marked seen · {removed} set for replay."]
    except READ_ERRORS as exc:
        raise error("not_editable","The saved tutorial records could not be verified. Nothing applied.") from exc
