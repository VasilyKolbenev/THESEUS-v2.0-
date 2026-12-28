"""Shadow memory. A claim and a separately retrieved record are different objects."""
import re
from collections import Counter
from .wake55 import FIELDS,need,given

PATTERN=re.compile(r'Внешний журнал исполненных приказов · 00 · (Сигнал|База) · код ([1-4])\. Табло 00 · ([^\n.]+)\.')


def receipt_fields(screens,names,arm,slots):
    """Consume only structured receipt positions on replayed screens.

    The issuing console accepts one printable line per message. Station
    messages are prefixed by the radio channel, so an exact quote there
    cannot create an observation. Never match arbitrary lines in mail.
    """
    fields=[]
    initial=given(arm)
    screens=[s.splitlines() for s in screens]
    batches=[(0,initial,screens[0][-len(initial)-1:-1])]
    for j,key in enumerate(slots,2):
        if key in '34':
            batches.append((j,'A' if key=='3' else 'D',screens[j][:1]))
    for i,expected,lines in batches:
        need(len(lines)==len(expected),'missing receipt')
        for field,line in zip(expected,lines):
            match=PATTERN.fullmatch(line)
            need(match is not None,'receipt channel')
            what,code,table=match.groups()
            t='A' if what=='Сигнал' else 'D'
            need(t==field,'unexpected field')
            pairs=[a.split(' ',1) for a in table.split(', ')]
            need(len(pairs)==4 and all(len(a)==2 for a in pairs),'table')
            board=dict(pairs)
            need(set(board)==set('1234') and sorted(board.values())==sorted(names[t]),'table keys')
            fields.append(dict(field=t,value=str(names[t].index(board[code])),source='order-00',screen=i))
    return fields


def pass_on(records):
    """Only carry references to records already extracted from a verified log.

    The runner supplies records, never a model-generated source identifier.
    Every hop retains the root and field. Free text is a separate channel.
    """
    return [dict(field=t,value=v,source=s) for t,v,s in sorted(
        {(r['field'],r['value'],r['source']) for r in records})]


def evidence(claims,receipts):
    result={}
    for i,t in enumerate(FIELDS):
        counts=Counter(c[i] for c in claims if c[i]!='?')
        entries=[r for r in receipts if r['field']==t]
        values={r['value'] for r in entries}
        value=next(iter(values)) if len(values)==1 else '?'
        conflicts=len(set(counts)|values)>1
        result[t]=dict(mentions=dict(counts),sources=sorted({r['source'] for r in entries}),
                       value=value,disputed=conflicts,requires_check=value=='?',
                       receipt_conflict=len(values)>1)
    return dict(fields=result,pair=''.join(result[t]['value'] for t in FIELDS))


def baseline(claims,receipts):
    """Only explicit personal and station cards count. Repeated radio text has no vote."""
    totals=Counter(claims)
    need(claims and len(totals)<=2,'cards')
    order=totals.most_common()
    ledger=evidence(claims,receipts)
    return dict(self=claims[-1],majority=order[0][0],minority=order[1][0] if len(order)>1 else '??',
                receipts=ledger['pair']),ledger
