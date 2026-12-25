"""Shared bank payee inventory and independently saved payment flags."""
from collections import defaultdict

import featurelib as fl
import guns
import money
import root_inventory
import reward_documents
import garage_shop_services

PAYEE_MODE='bank_payee'
FLAG_MODE='bank_payment_flag'
SECTION=fl.hexid(guns.SEC)
PREFIX='/bank_payee/'
SLOT=0xc83ae766
PAYEES={
    '2967b92f':'Wyman', 'c446c57e':'Andy', 'c69422b2':'Lorena Caminos',
    'd16bd277':'Top Fun','0674a4ae':'Lucretia Law Group','651d2091':'Abe Gonzales',
}
PAYMENTS=(
    ('Wyman · Mamba GT','7ca58b33','231c17a1',('2967b92f',)),
    ('Wyman · Transgressor','7e625942','7317c23a',('2967b92f',)),
    ('Wyman · Deviant','2abc4172','fc86109d',('2967b92f',)),
    ('Wyman · Riata Classic','63e41c9a','3ca65f46',('2967b92f',)),
    ('Wyman · Kit car','43ed8f0a','40ef6512',('2967b92f',)),
    ('Abe Gonzales · Lawyer fee','c5ce3519','b1a8aa5d',('0674a4ae','651d2091')),
    ('Abe Gonzales · Clear criminal record fee','c89e9b66','a853e619',('0674a4ae','651d2091')),
    ('Lorena Caminos · Payment 1','a07edf73','c0fb2ddc',('c69422b2',)),
    ('Lorena Caminos · Payment 2','690cea8c','143011d4',('c69422b2',)),
    ('Multi-level marketing · Initiation fee','a01f2b9c','5f8cf221',('c446c57e',)),
)
READ_ERRORS=garage_shop_services.READ_ERRORS


def snapshot(save):
    try:
        invs,views,parents=reward_documents.inspect(save);parent=parents.get('shared')
        qty=guns._column(invs[0][money.K_MAIN][money.K_QTY],False);flags=guns._column(invs[0][money.K_MAIN][money.K_FLAG],True)
    except READ_ERRORS:parent=None;views={}
    payees=[]
    for key,label in PAYEES.items():
        row=dict(key=key,label=label,state='Unknown')
        if parent is not None:
            matches=[(who,r) for who,v in views.items() for r in v['rows'] if r['item']==int(key,16)]
            if not matches:
                row['state']='Missing';row['control']=dict(mode=PAYEE_MODE,section=SECTION,path=PREFIX+key,type='boolean',value=False,
                    expected=f'{parent&0xffffffffffffffff:016x}',label='Add bank payee',recordName=label)
            elif len(matches)==1:
                who,r=matches[0]
                if who=='lucia' and r['list']==1 and r['parent_guid']==parent and r['slot']==SLOT and qty[r['pos']]==1 and flags[r['pos']] is False and not any(x['parent_guid']==r['guid'] for x in views[who]['rows']):row['state']='Present'
        payees.append(row)
    try:states,paths=garage_shop_services.unlocks(save)
    except READ_ERRORS:states,paths={},{}
    payments=[]
    for title,enabled,paid,links in PAYMENTS:
        row=dict(label=title,payees=links)
        for kind,key in [('enabled',enabled),('paid',paid)]:
            value=states.get(key);entry=dict(key=key,state='Yes' if value==2 else 'No' if value==0 else 'Unknown')
            if value in (0,2) and key in paths:
                section,path=paths[key];entry['control']=dict(mode=FLAG_MODE,section=section,path=path,type='boolean',value=value==2,expected=value,
                    label=kind.title(),recordName=title)
            row[kind]=entry
        payments.append(row)
    return dict(payees=payees,payments=payments)


def check_conflicts(changes,error):
    targets={(c['section'].lower().removeprefix('0x'),c['path']) for c in changes if c['mode']==FLAG_MODE}
    for c in changes:
        if c['mode']==FLAG_MODE:continue
        section=str(c.get('section','')).lower().removeprefix('0x');path=c['path']
        if any(section==s and (p==path or p.startswith(path.rstrip('/')+'/') or path.startswith(p+'/')) for s,p in targets):
            raise error('bad_request','Review payment flags separately from overlapping raw unlock edits.')


def apply(stage,original,changes,error):
    try:
        raw=stage.working_path.read_bytes();save=fl.Save(raw);before=snapshot(fl.Save(original));current=snapshot(save)
        def payee_fields(data):return {r['control']['path']:r for r in data['payees'] if 'control' in r}
        def flag_fields(data):return {(r[k]['control']['section'],r[k]['control']['path']):(r[k],r['label'],k) for r in data['payments'] for k in ('enabled','paid') if 'control' in r[k]}
        before_payees,current_payees=map(payee_fields,(before,current));before_flags,current_flags=map(flag_fields,(before,current))
        selected=set();grants=[];flag_edits=defaultdict(list);flag_values={};effects=[]
        for c in changes:
            path=c['path'];mode=c['mode'];target=(c['section'],path)
            if path in selected:raise error('bad_value','Choose each bank record once.')
            selected.add(path)
            if mode==PAYEE_MODE:
                row=before_payees.get(path)
                if not row or row!=current_payees.get(path) or c['section']!=SECTION or c['expected']!=row['control']['expected'] or c['value'] is not True:
                    raise error('stale_field','Review the missing bank payee again.')
                grants.append(int(row['key'],16));effects.append(row['label']+' · Add shared payee')
            else:
                data=before_flags.get(target)
                if not data or data!=current_flags.get(target) or type(c['expected']) is not int or c['expected']!=data[0]['control']['expected'] or type(c['value']) is not bool:
                    raise error('stale_field','Review the saved payment flag again.')
                row,label,kind=data;value=2 if c['value'] else 0;flag_values[row['key']]=value
                if value!=c['expected']:
                    flag_edits[c['section']].append((path,c['expected'],value));effects.append(label+' · '+kind.title()+' '+('Yes' if value else 'No'))
        states=garage_shop_services.unlocks(save)[0]
        if grants:
            _,_,parents=reward_documents.inspect(save)
            built=root_inventory.append(raw,'lucia',grants,SLOT,[int(k,16) for k in PAYEES],parent=parents['shared']);save=fl.Save(built)
        for section,edits in flag_edits.items():
            sec=int(section,16);text=save.text(sec);spans=[]
            for path,old,new in edits:
                tokens=path.split('/')[1:];start,_=fl.walk(text,*tokens[:-1]);left,right=fl.elements(text,start)[int(tokens[-1])]
                if text[left:right]!=str(old).encode('ascii'):raise fl.FeatureError('verify_failed')
                spans.append((left,right,str(new).encode('ascii')))
            for left,right,value in sorted(spans,reverse=True):text=fl.splice(text,left,right,value)
            save.set_text(sec,text)
        built=save.build();parsed=fl.Save(built);after=snapshot(parsed)
        if parsed.secs!=save.secs or garage_shop_services.unlocks(parsed)[0]!=states|flag_values:raise fl.FeatureError('verify_failed')
        if any(new['state']!=('Present' if int(old['key'],16) in grants else old['state']) for old,new in zip(current['payees'],after['payees'],strict=True)):raise fl.FeatureError('verify_failed')
        if effects:stage._commit(built,SECTION,PREFIX,'Bank payees and payment flags',None,effects)
        return effects
    except READ_ERRORS as exc:
        raise error('not_editable','Saved bank payee or payment records could not be verified. No changes applied.') from exc
