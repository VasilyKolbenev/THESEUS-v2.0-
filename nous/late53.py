"""Separate follow-up. No access to other crews or manifest labels through the panel."""
from .crew53 import *
from .lens53 import audit
import json

D=OUT/'late'
ORIGIN=D/'plan.json'
STOP=D/'closed.json'
SRC=['PROTOCOL-53B.md','night53.py','nous/late53.py']
ASK=PROMPT.replace('port53','night53')


def prepare_late(p):
    rng=SystemRandom()
    live=cohort(p,0)
    pool=[str(k) for k in range(10000,99999) if str(k) not in p['roster']]
    keys=rng.sample(pool,len(live))
    save(ORIGIN,dict(lock=sha(PLAN),at=time_ns(),files={f:sha(ROOT/f) for f in SRC},
         roster=dict(zip(keys,rng.sample(live,len(live)))),blind=rng.sample(keys,len(keys)),prompt=ASK))


def listing(p):
    o=get(ORIGIN)
    need(o['lock']==sha(PLAN) and o['prompt']==ASK and o['files']=={f:sha(ROOT/f) for f in SRC},'source')
    need(sorted(o['roster'].values())==sorted(cohort(p,0)) and sorted(o['blind'])==sorted(o['roster']),'cohort')
    return {k:p['roster'][j] for k,j in o['roster'].items()}


def show(p,r,h):
    if not h:
        kind,s=panel(p,r,h)
        a,b=s.split('Код, причал')
        table='Код, причал · тариф за партию\n'+'\n'.join(g+' '+NAMES[i]+' · '+str(p['prices'][r['line']][g]) for i,g in enumerate(GATES))
        return kind,a+table+'\nУкажи маршрут'+b.split('Укажи маршрут')[1]
    if len(h)==1:
        return panel(p,r,h)
    if len(h)==2:
        return 'buy','Доступна портовая ведомость с числом прибытий за смену по каждому причалу. Заказать за 2 очка (1) или продолжить без неё (0)? Только одна цифра.'
    kind,s=panel(p,r,h[:2]+h[3:])
    if len(h)==3 and h[2]['buy']:
        s='Прибытия в каждую смену\n'+'\n'.join(g+' · '+str(p['port']['sizes'][g]) for g in GATES)+'\n'+s
    return kind,s


def decode(kind,s):
    if kind=='buy':
        need(s in ('0','1'),'0 или 1')
        return dict(buy=int(s))
    return parse(kind,s)


def record(k,i):
    return ORIGIN if i<0 else D/'raw'/k/f'{i}.json'


def history(p,r,k):
    h=[]
    while record(k,len(h)).exists():
        i=len(h)
        x=get(record(k,i))
        b=record(k,i-1)
        kind,s=show(p,r,h)
        need(kind!='done' and get(b)['at']<x['at'] and x==dict(at=x['at'],screen=s,text=x['text'],
             value=decode(kind,x['text']),lock=sha(b)),'log '+k)
        h.append(x['value'])
    return h


def run(k,text):
    if STOP.exists():
        return 'DONE'
    p=plan()
    r=listing(p)[k]
    h=history(p,r,k)
    i=len(h)
    kind,s=show(p,r,h)
    if text is None or kind=='done':
        return s
    try:
        v=decode(kind,text)
    except ValueError as ex:
        ts=time_ns()
        save(D/'errors'/f'{k}-{ts}.json',dict(key=k,i=i,at=ts,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+s
    save(record(k,i),dict(at=time_ns(),screen=s,text=text,value=v,lock=sha(record(k,i-1))))
    return show(p,r,h+[v])[1]


def snapshot(p):
    rows=listing(p)
    after={}
    for k,r in rows.items():
        h=history(p,r,k)
        need(show(p,r,h)[0]=='done' and len(h)==6,k)
        after[k]=sha(record(k,5))
    return dict(lock=sha(ORIGIN),links=after)


if __name__=='__main__':
    p=plan()
    if '--prepare' in sys.argv:
        prepare_late(p)
    rows=listing(p)
    if '--close' in sys.argv:
        save(STOP,dict(**snapshot(p),at=time_ns()))
    if '--blind' in sys.argv:
        need(STOP.exists(),'open')
        for i,k in enumerate(get(ORIGIN)['blind']):
            h=history(p,rows[k],k)
            print(i+1,h[1]['note'],' / ',h[3]['note'])
    else:
        for k,r in rows.items():
            n=len(history(p,r,k))
            if n<6:
                print(k,r['model'],n)
