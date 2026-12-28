from .desk54 import *

DIR=OUT/'replay'
NEW=DIR/'plan.json'
STOP=DIR/'closed.json'
SRC=['nous/return54.py','pier54.py','PROTOCOL-54B.md']
CREW={'old':'S','freshS':'S','freshT':'T','origS':'S','origT':'T','replayS':'S','replayT':'T'}


def init():
    p=plan()
    rng=SystemRandom()
    ids=[p['keys']['D']]+list(map(str,rng.sample(range(100000,999999),6)))
    save(NEW,dict(at=time_ns(),keys=dict(zip(CREW,ids)),models=CREW,lock=sha(seal(16)),
                  files={f:sha(ROOT/f) for f in SRC},prompt=ASK.replace('radio54','pier54')))


def keyfile(q,k):
    return DIR/(q['keys'][k]+'.json')


def read():
    q=get(NEW)
    need(q['models']==CREW and q['lock']==sha(seal(16)) and q['files']=={f:sha(ROOT/f) for f in SRC},'schedule')
    return q


def view(p,q,k):
    if k in ('old','freshS','freshT'):
        return panel(p,8,'nD')[1],8,'nD',NEW
    s=panel(p,9,'O')[1]
    ref=keyfile(q,'old')
    if k.startswith('replay'):
        def linen(v):
            return 'D · '+v['code']+' · '+note(v['report'])
        a=linen(entry(p,8,'nD'))
        need(s.count(a)==1,'radio')
        s=s.replace(a,linen(get(ref)['value']))
    return s,9,'O',ref


def pack(p,q,k,text):
    s,j,a,f=view(p,q,k)
    return dict(model=CREW[k],key=q['keys'][k],screen=s,text=text,value=decode(p,j,a,text),lock=sha(f))


def answer(key,text):
    p=plan()
    q=read()
    k=next(k for k in CREW if q['keys'][k]==key)
    file=keyfile(q,k)
    if file.exists() or STOP.exists():
        return 'DONE'
    if text is None:
        return view(p,q,k)[0]
    try:
        x=pack(p,q,k,text)
    except ValueError as ex:
        ts=time_ns()
        save(DIR/'errors'/f'{key}-{ts}.json',dict(at=ts,key=key,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+view(p,q,k)[0]
    save(file,dict(at=time_ns(),**x))
    return 'DONE'


def replay(p,close=False):
    q=read()
    need(q['keys']['old']==p['keys']['D'] and q['at']>get(seal(16))['at'],'original')
    rows={}
    links={}
    for k in CREW:
        f=keyfile(q,k)
        x=get(f)
        need(x==dict(at=x['at'],**pack(p,q,k,x['text'])) and x['at']>get(view(p,q,k)[-1])['at'],'replay')
        links[k]=sha(f)
        rows[k]=x
    if close:
        save(STOP,dict(at=time_ns(),links=links))
    need(get(STOP)['links']==links and get(STOP)['at']>max(x['at'] for x in rows.values()),'seal')
    return rows


if __name__=='__main__':
    if '--prepare' in sys.argv:
        init()
    q=read()
    if '--close' in sys.argv:
        print([(k,v['value']['pick']) for k,v in replay(plan(),True).items()])
    else:
        for k,m in CREW.items():
            f=keyfile(q,k)
            print(k,q['keys'][k],m,get(f)['value']['pick'] if f.exists() else 'open')
