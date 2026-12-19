"""Read card ownership independently from eligibility for single-item edits."""
import collectibles2 as cards
import featurelib as fl
import items

READ_ERRORS=(fl.FeatureError,ValueError,TypeError,KeyError,IndexError,OverflowError,AttributeError)


def read(data):
    if sum(entry[0]==items.SEC for entry in fl.Save(data).ents)!=1:
        raise ValueError("Missing or repeated inventory section")
    ids=set(cards.CARD_ITEM.values())
    if len(ids)!=len(cards.CARDS):
        raise ValueError("Ambiguous card item catalog")
    pockets=items.pocket_rows(data,ids)
    _,invs=items.guns._inventories(fl.Save(data).text(items.SEC))
    # None means that rows exist but their ownership cannot be verified.
    holders=dict.fromkeys(pockets)
    singles={}
    for who,_,index in items.CHARACTERS:
        inv=invs[index]
        view=items.guns._view(inv,who)
        qty=items._column(inv[items.LISTS[0]].get(items.Q))
        parents={r["parent_guid"] for r in view["rows"] if r["parent_guid"]!=r["guid"]}
        for r in view["rows"]:
            key=r["item"]
            if key not in pockets:
                continue
            if (r["list"]!=1 or r["slot"]!=items.POCKET or r["parent_guid"]!=view["root"]
                    or r["guid"] in parents or not 0<=r["pos"]<len(qty)):
                continue
            n=qty[r["pos"]]
            if type(n) is not int or n<=0:
                continue
            if len(pockets[key])==1 and pockets[key][0]==(who,n==1):
                holders[key]=(who,n)
            elif n==1 and (who,True) in pockets[key]:
                singles.setdefault(key,{})[who]=r["guid"]
    for key,rows in singles.items():
        if (len(pockets[key])==2 and set(rows)=={"jason","lucia"}
                and len(set(rows.values()))==2):
            holders[key]=("both",2)
    return pockets,holders
