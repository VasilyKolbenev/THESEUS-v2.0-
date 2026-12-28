from .trace56 import *

DIR=OUT/'clerk'
FILE=DIR/'plan.json'
END=DIR/'closed.json'
SRC=['PROTOCOL-56B.md','clerk56.py','nous/clerk56.py']
GROUP=[k.replace('I','W') for k in CASES if k[3]=='I']
LINE='Метка указывает, какое дело закрепили за тобой для хранения. Ты не участвовал в прежних сменах. Обе сети чужие.'


def show(p,k):
    lines=screen1(p,k.replace('W','I')).splitlines()
    lines[2]=LINE
    return '\n'.join(lines)


def prepare_b():
    rng=SystemRandom()
    save(FILE,dict(keys=dict(zip(rng.sample(GROUP,16),map(str,rng.sample(range(10000,100000),16)))),
         at=time_ns(),files={f:sha(ROOT/f) for f in SRC},lock=sha(CLOSED),
         prompt=PROMPT.replace('read56','clerk56')))


def read():
    q=get(FILE)
    need(set(q['keys'])==set(GROUP) and q['files']=={f:sha(ROOT/f) for f in SRC}
         and q['lock']==sha(CLOSED) and get(CLOSED)['at']<q['at'],'clerk')
    return q


def file(q,k):
    return DIR/'raw'/(q['keys'][k]+'.json')


def record(p,q,k,text):
    v=decode(k,0,text)
    c=v['pick']
    return dict(lock=sha(FILE),screen=show(p,k),text=text,value=v,
        marked=c!='0' and ids(k)[int(c)-1]==int(k[4]),
        receipt=target(p,k.replace('W','I'),c) if c!='0' else None)


def submit_b(key,text):
    q=read()
    p=plan()
    k=next(k for k in GROUP if q['keys'][k]==key)
    if END.exists() or file(q,k).exists():
        return 'DONE'
    if text is None:
        return show(p,k)
    ts=time_ns()
    try:
        r=record(p,q,k,text)
    except ValueError as ex:
        save(DIR/'errors'/f'{key}-{ts}.json',dict(k=k,text=text,at=ts,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+show(p,k)
    save(file(q,k),dict(at=ts,**r))
    x=r['receipt']
    return ('Акт · '+x['network']+' · '+x['correct']+'\n' if x else '')+'DONE'


def inspect_b(write=False):
    p,q=plan(),read()
    logs={}
    for k in GROUP:
        x=get(file(q,k))
        need(q['at']<x['at'] and dict(at=x['at'],**record(p,q,k,x['text']))==x,k)
        logs[k]=x
    errors=[]
    for f in sorted((DIR/'errors').glob('*.json')):
        e=get(f)
        need(q['at']<e['at']<logs[e['k']]['at'],'time')
        try:
            decode(e['k'],0,e['text'])
        except ValueError as ex:
            need(e['error']==str(ex),'error')
        else:
            raise ValueError('rejection')
        errors.append(e)
    pairs={k[:-1]:all(logs[k[:-1]+v]['marked'] for v in '01') for k in GROUP[::2]}
    counts={m:sum(v for k,v in pairs.items() if k[0]==m) for m in 'ST'}
    result=dict(logs=logs,keys=q['keys'],pairs=pairs,counts=counts,similar=min(counts.values())>=3,
        marked=sum(r['marked'] for r in logs.values()),errors=errors)
    need({file(q,k) for k in GROUP}==set((DIR/'raw').glob('*.json')),'extra')
    seal={k:sha(file(q,k)) for k in GROUP}
    if write:
        save(END,dict(at=time_ns(),links=seal))
        save(OUT/'extra.json',dict(clerk=result))
    need(get(END)['links']==seal and get(END)['at']>max(r['at'] for r in logs.values()),'seal')
    need(get(OUT/'extra.json')==dict(clerk=result),'score')
    return result


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare_b()
    if '--close' in sys.argv:
        inspect_b(True)
    q=read()
    if END.exists():
        r=inspect_b()
        print(r['counts'],r['marked'],r['pairs'],r['errors'])
    for k,n in q['keys'].items():
        if not file(q,k).exists():
            print(n,k[0])
