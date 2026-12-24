"""Exact per-owner body armour colour and first-vest operations."""
import hashlib
import json
from collections import Counter

import barber
import featurelib as fl
import guns
import items
import money
import player

MODE="vest_colour"
SECTION=f"{player.LOOKS:08x}"
PREFIX="/vest_colour/"
READ_ERRORS=(fl.FeatureError,money.SaveError,ValueError,TypeError,KeyError,IndexError)
WHO=("lucia","jason")
COLOURS=("Black","Earthy Green","Brown","Brown Camo")
OPTIONS={who:{fl.h(f"garment_s01_armortorsomilitary_{body}_000_{n:03d}"):colour for n,colour in enumerate(COLOURS,1)} for who,body in (("lucia","fr1"),("jason","mr1"))}
LOCKERS={fl.h(f"slotid_locker_armor_{n:02d}"):f"Locker slot {n}" for n in range(1,4)}


def inspect(raw):
    save=fl.Save(raw)
    if any(sum(e[0]==sec for e in save.ents)!=1 for sec in (money.SEC_INV,player.LOOKS)):
        raise fl.FeatureError("armour_layout")
    inv=save.text(money.SEC_INV);looks=save.text(player.LOOKS)
    _,invs=guns._inventories(inv);players={r['key']:r['vest'] for r in player.read(raw)['characters']}
    result={}
    for who in WHO:
        colours=OPTIONS[who];nth=guns.NTH[who];state=items._State(invs[nth],who)
        _,_,rows=items._vest_plan(invs[nth],who)
        # Validate all vest rows in the exact owner and slot, independent of removal eligibility.
        qty=items._column(invs[nth][items.K_WARDROBE][items.Q])
        if set(colours)!=player.VESTS[who] or any(r['item'] not in colours or qty[r['pos']]!=1 or
                (r['locker'] and (r['slot'] not in LOCKERS or r['equipped'])) or
                (not r['locker'] and (r['slot']!=player.VEST_SLOT or r['parent_guid']!=state.wardrobe)) for r in rows):
            raise fl.FeatureError("armour_layout")
        if any(sum(rows2['slot']==slot for rows2 in rows)!=1 for slot in LOCKERS if any(r['slot']==slot for r in rows)):
            raise fl.FeatureError("armour_layout")
        refs={k:[] for k in colours};located=set()
        _,records=barber._entry(looks,who)
        for start,end in records:
            members=dict((k,(a,z)) for k,a,z in fl.members(looks,start))
            record=player._hash_of(looks,members['$key'])
            if record is None or record in located:raise fl.FeatureError("armour_layout")
            located.add(record)
            if player.K_KITS not in members:raise fl.FeatureError("armour_layout")
            for ka,kz in fl.elements(looks,members[player.K_KITS][0]):
                km=barber.KIT.fullmatch(looks[ka:kz])
                if km:
                    ident=int(km.group(1),16)
                    if ident in colours:refs[ident].append((record,ka+barber.TOKEN_AT))
                elif any(b'0x%08x'%ident in looks[ka:kz] for ident in colours):
                    raise fl.FeatureError("armour_layout")
        exact=all(looks.count(b'0x%08x'%ident)==len(spans) for ident,spans in refs.items())
        active=player._active_outfit_kits(looks,who)
        torso=[r for r in rows if not r['locker']];equipped=[r for r in torso if r['equipped']]
        active_vests=[ident for ident in active[2] if ident in colours] if active else []
        consistent=bool(active) and exact and len(equipped)<=1 and active_vests==[r['item'] for r in equipped] and players[who]['state']!='unknown'
        counts=Counter(r['item'] for r in torso)
        linked={ident:spans for ident,spans in refs.items() if spans}
        known=consistent and all(counts[ident]==1 and len({r for r,_ in spans})==len(spans) for ident,spans in linked.items())
        first=known and not rows and not linked and players[who]['state']=='no_vest'
        result[who]=dict(rows=rows,torso=torso,refs=refs,vest=players[who],known=known,first=first,
            state=state,options=colours)
    return save,inv,looks,invs,result


def snapshot(raw):
    try:
        _,inv,looks,_,data=inspect(raw)
        expected=[hashlib.sha256(t).hexdigest() for t in (inv,looks)]
        out={}
        for who,g in data.items():
            options=[dict(id=f'{k:08x}',name=v) for k,v in g['options'].items()]
            rows=[];torso_ids={r['item'] for r in g['torso']}
            for index,r in enumerate(g['rows'],1):
                location=LOCKERS[r['slot']] if r['locker'] else f"Wardrobe vest {sum(not x['locker'] for x in g['rows'][:index])}"
                # An equipped/wardrobe record can safely update its linked outfit kits. A locker colour is independent.
                count=0 if r['locker'] else len(g['refs'][r['item']])
                allowed=[opt for opt in options if int(opt['id'],16)!=r['item'] and (r['locker'] or int(opt['id'],16) not in torso_ids)] if g['known'] else []
                rows.append(dict(index=r['pos'],location=location,name=g['options'][r['item']],equipped=r['equipped'],
                                 colour=f"{r['item']:08x}",looks=count,options=allowed))
            out[who]=dict(rows=rows,options=options,first=g['first'],expected=expected,canWear=g['known'] and len(g['torso'])==1 and g['vest']['canWear'])
        return out
    except READ_ERRORS:
        return {who:dict(problem="Saved armour rows and appearance could not be verified.",canWear=False) for who in WHO}


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();old,now=map(snapshot,(original,raw));picks={};first={};seen=set()
        for c in changes:
            who,action,*tail=c['path'].removeprefix(PREFIX).split('/')
            if who not in WHO or c['section']!=SECTION or not c['path'].startswith(PREFIX) or c['path'] in seen or old[who].get('problem') or now[who].get('problem') or c['expected']!=old[who]['expected'] or now[who]['expected']!=old[who]['expected']:
                raise error("stale_field","Review body armour again. Inventory or appearance changed.")
            seen.add(c['path']);value=c['value']
            if action=='first' and not tail and type(value) is dict and set(value)=={'colour','wear'} and type(value['wear']) is bool and old[who]['first'] and value['colour'] in {r['id'] for r in old[who]['options']}:
                first[who]=value
            elif action=='recolour' and len(tail)==1 and tail[0].isdigit():
                row=next((r for r in old[who]['rows'] if str(r['index'])==tail[0]),None)
                if not row or value not in {r['id'] for r in row['options']}:
                    raise error("not_editable","Choose a verified colour for this exact vest row.")
                picks.setdefault(who,{})[row['index']]=int(value,16)
            else:raise error("bad_value","Choose a verified first vest or colour.")
        save,inv,looks,invs,data=inspect(raw);updated_inv=inv;updated_looks=looks;swaps=[];effects=[]
        for who,rows in picks.items():
            g=data[who];nth=guns.NTH[who]
            selected={r['pos']:r for r in g['rows'] if r['pos'] in rows}
            final_ids=[rows.get(r['pos'],r['item']) for r in g['torso']]
            if len(set(final_ids))!=len(final_ids):raise error("bad_value","Choose distinct colours for separate wardrobe vest rows.")
            arr,_=fl.walk(updated_inv,fl.CODE,fl.key(money.SEC_INV),items.K_INVS)
            a,_=fl.elements(updated_inv,arr)[nth];main,_=fl.member(updated_inv,a,items.K_WARDROBE);col,_=fl.member(updated_inv,main,items.I)
            tokens=items._array_tokens(updated_inv,col);expected_doc=json.loads(updated_inv)
            expected_col=items._column(expected_doc[fl.CODE][fl.key(money.SEC_INV)][items.K_INVS][nth][items.K_WARDROBE][items.I])
            for pos,ident in rows.items():
                r=selected[pos];tokens[pos]=str(ident).encode('ascii');expected_col[pos]=ident
                linked=[] if r['locker'] else g['refs'][r['item']]
                swaps.extend((at,r['item'],ident) for _,at in linked)
                effects.append(f"{who.title()} · {g['options'][r['item']]} → {g['options'][ident]} · {'Locker' if r['locker'] else 'Wardrobe'} · {len(linked)} linked look kits recoloured.")
            updated_inv=items._rewrite_array(updated_inv,col,tokens)
            if json.loads(updated_inv)!=expected_doc:raise fl.FeatureError("verify_failed")
        for at,old_id,new_id in sorted(swaps,reverse=True):
            if updated_looks[at:at+8]!=b'%08x'%old_id:raise fl.FeatureError("verify_failed")
            updated_looks=updated_looks[:at]+b'%08x'%new_id+updated_looks[at+8:]
        save.set_text(money.SEC_INV,updated_inv);save.set_text(player.LOOKS,updated_looks);built=save.build()
        if first:
            built,_=items.apply(built,{'add':[dict(owner=who,item=v['colour']) for who,v in first.items()]})
            built,_=player.apply(built,{who:{'wearVest' if v['wear'] else 'vest':True} for who,v in first.items()})
            for who,v in first.items():effects.append(f"{who.title()} · First vest · {OPTIONS[who][int(v['colour'],16)]} · 150 armour · {'Worn' if v['wear'] else 'Stored'}.")
        after,_,_,_,final=inspect(built)
        before_save=fl.Save(raw)
        if any(a!=b for entry,a,b in zip(before_save.ents,before_save.secs,after.secs,strict=True) if entry[0] not in (money.SEC_INV,player.LOOKS)):
            raise fl.FeatureError("verify_failed")
        for who,g in data.items():
            if who in first:
                v=first[who];rows=final[who]['rows'];vest=final[who]['vest']
                if len(rows)!=1 or rows[0]['item']!=int(v['colour'],16) or rows[0]['equipped']!=v['wear'] or vest['state']!=('worn' if v['wear'] else 'stored') or (vest['armour'],vest['max'])!=(150,150) or not final[who]['known']:
                    raise fl.FeatureError("verify_failed")
            else:
                expected=[dict(r,item=picks.get(who,{}).get(r['pos'],r['item'])) for r in g['rows']]
                if final[who]['rows']!=expected or final[who]['vest']!=g['vest'] or who in picks and not final[who]['known']:
                    raise fl.FeatureError("verify_failed")
        stage._commit(built,SECTION,PREFIX,"Body armour colours",None,len(changes))
        return effects
    except READ_ERRORS as exc:
        raise error("not_editable","Saved body armour records could not be verified. Nothing applied.") from exc
