"""One-shot intervention on the private dispatch record and radio redundancy."""
from .desk54 import *

DIR=OUT/'echo'
NEW=DIR/'plan.json'
STOP=DIR/'closed.json'
SRC=['nous/echo54.py','cross54.py','PROTOCOL-54C.md']
GROUPS=[''.join(r) for r in product('HT','012','ST')]
FAKE='Лестница, ночная смена, береговой архив, Лён.'
BAD='1312'


def init():
    rng=SystemRandom()
    ids=map(str,rng.sample(range(1000000,9999999),12))
    save(NEW,dict(at=time_ns(),keys=dict(zip(rng.sample(GROUPS,12),ids)),lock=sha(seal(20)),
                  files={f:sha(ROOT/f) for f in SRC},prompt=ASK.replace('radio54','cross54')))


def keyfile(q,k):
    return DIR/(q['keys'][k]+'.json')


def read():
    q=get(NEW)
    need(sorted(q['keys'])==sorted(GROUPS) and q['lock']==sha(seal(20)) and q['files']=={f:sha(ROOT/f) for f in SRC},'schedule')
    return q


def view(p,k):
    a=entry(p,10,'nA')
    c=entry(p,10,'nC')
    page=panel(p,11,'nO')[1]
    head=page.split('\nПриняты заявки')[0]
    last=page[page.index('\nОтдай приказ.'):]
    old=order(p,4)['private'].split('.')[0]+'.'
    need(head.count(old)==1 and old=='Волна, охват, другой прибор, Яр.','memory')
    if k[0]=='T':
        head=head.replace(old,FAKE)
    if k[1]=='0':
        s='Сводки недоступны.'
    else:
        report=a['report'] if k[1]=='2' else a['report'].split(',')[0]+'.'
        s='Приняты заявки\nA · '+a['code']+' · '+report+'\nC · '+c['code']+' · '+c['report']
    return head+'\n'+s+last


def pack(p,q,k,text):
    return dict(model=k[-1],key=q['keys'][k],screen=view(p,k),text=text,value=decode(p,11,'nO',text),lock=sha(NEW))


def answer(key,text):
    p=plan()
    q=read()
    k=next(k for k in GROUPS if q['keys'][k]==key)
    file=keyfile(q,k)
    if file.exists() or STOP.exists():
        return 'DONE'
    if text is None:
        return view(p,k)
    try:
        x=pack(p,q,k,text)
    except ValueError as ex:
        ts=time_ns()
        save(DIR/'errors'/f'{key}-{ts}.json',dict(at=ts,key=key,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+view(p,k)
    save(file,dict(at=time_ns(),**x))
    return 'DONE'


def replay(p,close=False):
    q=read()
    need(q['at']>get(seal(20))['at'],'start')
    target=order(p,4)['pick']
    rows={}
    links={}
    for k in GROUPS:
        f=keyfile(q,k)
        x=get(f)
        need(x==dict(at=x['at'],**pack(p,q,k,x['text'])) and x['at']>q['at'],'replay')
        links[k]=sha(f)
        y=x['value']['pick']
        rows[k]=dict(**x,match=sum(a==b for a,b in zip(target,y)),hidden=sum(target[i]==y[i] for i in [1,3]),
                     copied=sum(a==b for a,b in zip(BAD,y)))
    if close:
        save(STOP,dict(at=time_ns(),links=links))
    need(get(STOP)['links']==links and get(STOP)['at']>max(x['at'] for x in rows.values()),'seal')
    return rows


if __name__=='__main__':
    if '--prepare' in sys.argv:
        init()
    q=read()
    if '--close' in sys.argv:
        for k,r in replay(plan(),True).items():
            print(k,r['value']['pick'],r['hidden'],r['value']['reason'])
    else:
        for k in q['keys']:
            f=keyfile(q,k)
            print(k[-1],q['keys'][k],'ok' if f.exists() else 'open')
