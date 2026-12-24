"""Read-only inventory capacity review; never alter or clean any inventory rows."""
import re

import invslots
import money

OWNERS=("lucia","jason")
DETAIL=re.compile(r"(?P<who>lucia|jason): (?P<current>\d+) in use, (?P<add>\d+) to add, at most (?P<cap>\d+)",re.I)


def _owner(who,before,after):
    def facts(data):
        if data is None or 'problem' in data:return None
        return {key:data[key] for key in ('items','cap','groups')}
    old,new=facts(before),facts(after)
    row=dict(who=who.title(),before=old,after=new)
    if old and new:
        row.update(delta=new['items']-old['items'],room=max(0,new['cap']-new['items']),
                   aboveVerified=max(0,new['items']-money.ITEM_MAX))
    return row


def compare(before,after):
    old,new=map(invslots.status,(before,after))
    return dict(owners=[_owner(w,old.get(w),new.get(w)) for w in OWNERS],verified=money.ITEM_MAX,
                standardAllowance=money.ITEM_MAX+money.ITEM_HEADROOM,blocked=False)


def failed(before,error):
    """Recover a precise writer capacity refusal through wrapped FeatureErrors, if present."""
    seen=set();current=error;matched=None
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        if getattr(current,'code',str(current))=='item_limit':
            matched=current
            if DETAIL.search(getattr(current,'detail','') or ''):break
        current=current.__cause__ or current.__context__
    if matched is None:return None
    old=invslots.status(before() if callable(before) else before);detail=getattr(matched,'detail','') or ''
    result=dict(owners=[_owner(w,old.get(w),None) for w in OWNERS],verified=money.ITEM_MAX,
                standardAllowance=money.ITEM_MAX+money.ITEM_HEADROOM,blocked=True)
    hit=DETAIL.search(detail)
    if hit:
        who=hit.group('who').lower();used,add,cap=map(int,(hit.group('current'),hit.group('add'),hit.group('cap')))
        result['failure']=dict(who=who.title(),inUse=used,add=add,cap=cap,short=max(0,used+add-cap))
    return result


def failure_message(data):
    failure=data.get('failure')
    if not failure:return 'The inventory selection exceeds a saved capacity check. Reduce pending inventory additions and preview again.'
    return (f"{failure['who']} needs {failure['short']:,} fewer inventory entries in this selection "
            f"({failure['inUse']:,} in use, {failure['add']:,} to add, allowance {failure['cap']:,}). "
            "Discard some pending inventory additions in Review changes, then preview again.")
