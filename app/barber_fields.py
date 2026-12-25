"""Owner-scoped barber choices, exact engine preview and guarded application."""

import hashlib

import barber
import item_swatches
import featurelib as fl
import money


MODE="barber_edit"
SECTION=f"{barber.LOOKS:08x}"
PREFIX="/barber_edit/"
READ_ERRORS=(fl.FeatureError,money.SaveError,ValueError,TypeError,KeyError,IndexError)


def snapshot(data):
    try:
        save=fl.Save(data)
        if any(sum(e[0]==section for e in save.ents)!=1 for section in (money.SEC_INV,barber.LOOKS)):
            raise fl.FeatureError("barber_layout")
        read=barber.read(data)
        expected=[hashlib.sha256(save.text(section)).hexdigest() for section in (money.SEC_INV,barber.LOOKS)]
        result={}
        for character in read["characters"]:
            who=character["key"]
            offers={}
            for kind,rows in read["offer"][who].items():
                options=[]
                worn=character["current"].get(kind,{})
                inventory=character["rows"].get(kind,[])
                for row in rows:
                    opt=dict(row,primary=worn.get("id")==row["wears"],
                        owned=row.get("rowItem",row["id"]) in inventory,swatch=read["swatches"].get(row["id"]),shopSwatch=item_swatches.get(row["id"]))
                    options.append(opt)
                offers[kind]=options
            names={kind:[barber.name(ident) or "Unlabelled saved item" for ident in ids] for kind,ids in character["rows"].items()}
            result[who]=dict(character,offers=offers,inventoryNames=names,expected=expected,beardsSold=read["beardsSold"],beardsOffered=read["beardsOffered"])
        return result
    except READ_ERRORS:
        return {who:dict(problem="barber_layout",offers={}) for who in barber.WHO}


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();before,current=map(snapshot,(original,raw))
        chosen={};seen=set()
        for c in changes:
            key=c["path"].removeprefix(PREFIX)
            who,kind=key.split("/")
            if c["section"]!=SECTION or c["path"]!=PREFIX+key or who not in barber.WHO or key in seen:
                raise error("bad_value","Choose one barber option per character and kind.")
            seen.add(key)
            old=before.get(who,{});now=current.get(who,{})
            if old.get("problem") or now.get("problem") or c["expected"]!=old.get("expected") or old.get("expected")!=now.get("expected"):
                raise error("stale_field","Another edit changed the wardrobe or appearance. Review barber changes separately.")
            value=c["value"]
            if kind=="beardReset":
                if who!="jason" or value is not True or not old.get("beardStuck"):
                    raise error("bad_value","No verified beard repair is needed.")
            elif kind not in barber.KINDS[who] or type(value) is not str or value not in barber.BY_ID[who][kind]:
                raise error("bad_value","Choose a verified barber option for this character.")
            chosen.setdefault(who,{})[kind]=value
        built,log=barber.apply(raw,chosen)
        before_save,after_save=map(fl.Save,(raw,built))
        if any(a!=b for entry,a,b in zip(before_save.ents,before_save.secs,after_save.secs,strict=True) if entry[0] not in (money.SEC_INV,barber.LOOKS)):
            raise fl.FeatureError("verify_failed")
        effects=[]
        for who,picks in chosen.items():
            notes=[r for r in log if r.get("character")==who and r.get("kind") in barber.KINDS[who]]
            if notes:
                effects.append(f"{who.title()} · {max(r['records'] for r in notes)} saved looks changed · {max(len(r['skipped']) for r in notes)} skipped.")
                for r in notes:
                    effects.append(f"{r['label']} · {r['to']} · "+("Inventory item and appearance" if r["row"] else "Appearance kit")+(f" · {len(r['merged'])} duplicate look kit groups merged" if r.get("merged") else ""))
            if picks.get("beardReset"):
                effects.append("Jason · Repair detected duplicate beard kits and barber inventory rows.")
        if built!=raw:stage._commit(built,SECTION,PREFIX,"Barber inventory and appearance",None,log)
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","Saved barber records could not be verified. Nothing applied.") from exc
