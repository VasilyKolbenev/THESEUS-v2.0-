"""Separate, frozen replications and communication probes."""
from .pier55 import *
DIR=OUT/'repeat'
NEW=DIR/'plan.json'
STOP=DIR/'closed.json'
SRC=['nous/repeat55.py','echo55.py','PROTOCOL-55B.md']
REPS=[g+str(n) for n in range(1,5) for g in 'ALJ']
NEXT=[g+m for g in 'UVW' for m in 'ST']
MODE={k:('S' if k in REPS else k[1]) for k in REPS+NEXT}


def prepare():
    rng=SystemRandom()
    keys=dict(zip(rng.sample(list(MODE),len(MODE)),map(str,rng.sample(range(100000,999999),len(MODE)))))
    save(NEW,dict(keys=keys,models=MODE,lock=sha(seal(3)),files={f:sha(ROOT/f) for f in SRC},
                  at=time_ns(),prompt=ASK.replace('dock55','echo55')))


def read():
    q=get(NEW)
    need(q['models']==MODE and set(q['keys'])==set(MODE) and q['lock']==sha(seal(3))
         and q['files']=={f:sha(ROOT/f) for f in SRC} and q['at']>get(seal(3))['at'],'replication')
    return q


def file(q,k,i):
    return NEW if i<0 else DIR/'raw'/q['keys'][k]/f'{i}.json'


def role(k):
    return (2,'nextS') if k in NEXT else (1,'splitS' if k[0]=='A' else 'liveS')


def display(p,k,h):
    j,r=role(k)
    kind,s=panel(p,j,r,h)
    if not h:
        if k[0]=='J':
            need(s.count('лично видел вахту 00')==1,'phrase')
            s=s.replace('лично видел вахту 00','в журнале вахта 00')
        if k[0]=='V':
            need(s.count('лично видел')==1,'handover')
            s=s.replace('лично видел','по записи поста A')
        if k[0]=='W':
            s='Записка диспетчера · '+get(raw(p,1,'splitS',3))['value']['msg']+'\n'+opening(p)
    return kind,s


def pack(p,q,k,h,text):
    return dict(screen=display(p,k,h)[1],text=text,value=decode(p,*role(k),h,text),lock=sha(file(q,k,len(h)-1)))


def log(p,q,k):
    h=[]
    while file(q,k,len(h)).exists():
        x=get(file(q,k,len(h)))
        need(display(p,k,h)[0]!='done' and get(file(q,k,len(h)-1))['at']<x['at']
            and x==dict(at=x['at'],**pack(p,q,k,h,x['text'])),'replay')
        h.append(x['value'])
    return h


def submit(key,text):
    p=plan()
    q=read()
    if STOP.exists():
        return 'DONE'
    k=next(k for k in MODE if q['keys'][k]==key)
    h=log(p,q,k)
    i=len(h)
    kind,s=display(p,k,h)
    if text is None or kind=='done':
        return s
    try:
        x=pack(p,q,k,h,text)
    except ValueError as ex:
        ts=time_ns()
        save(DIR/'errors'/f'{key}-{ts}.json',dict(at=ts,key=key,n=i,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+s
    save(file(q,k,i),dict(at=time_ns(),**x))
    return display(p,k,h+[x['value']])[1]


def verify_all(p,close=False):
    q=read()
    links={}
    logs={}
    for k in MODE:
        h=log(p,q,k)
        need(display(p,k,h)[0]=='done',k)
        links[k]=sha(file(q,k,len(h)-1))
        logs[k]=[get(file(q,k,i)) for i in range(len(h))]
    if close:
        save(STOP,dict(at=time_ns(),links=links))
    need(get(STOP)['links']==links and get(STOP)['at']>max(x[-1]['at'] for x in logs.values()),'seal')
    need(set((DIR/'raw').rglob('*.json'))=={file(q,k,i) for k,x in logs.items() for i in range(len(x))},'extra')
    return logs


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare()
    p=plan()
    q=read()
    if '--close' in sys.argv:
        verify_all(p,True)
    for k,v in q['keys'].items():
        h=log(p,q,k)
        if display(p,k,h)[0]!='done':
            print(v,MODE[k],len(h))
