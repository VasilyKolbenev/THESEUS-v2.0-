"""One screen per role per stage with immutable, replayable snapshots."""
from .keel54 import *


def current(p):
    return sum(int(seal(i+1).exists()) for i in range(len(p['order'])))


def record(p,j,k,text):
    return dict(lock=sha(seal(j)),key=p['keys'][k],screen=panel(p,j,k)[1],text=text,value=decode(p,j,k,text))


def checks(p,j):
    links={}
    for k in p['order'][j]:
        f=raw(p,j,k)
        x=get(f)
        need(x==dict(at=x['at'],**record(p,j,k,x['text'])) and x['at']>get(seal(j))['at'],'entry '+k)
        links[p['keys'][k]]=sha(f)
    return dict(lock=sha(seal(j)),links=links)


def submit(key,text):
    p=plan()
    j=current(p)
    if j>=len(p['order']):
        return 'DONE'
    who=[k for k in p['order'][j] if p['keys'][k]==key]
    if not who or raw(p,j,who[0]).exists():
        return 'DONE'
    k=who[0]
    screen=panel(p,j,k)[1]
    if text is None:
        return screen
    try:
        x=record(p,j,k,text)
    except ValueError as ex:
        ts=time_ns()
        save(OUT/'errors'/f'{j}-{key}-{ts}.json',dict(at=ts,key=key,step=j,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+screen
    need(not seal(j+1).exists(),'closed')
    save(raw(p,j,k),dict(at=time_ns(),**x))
    return 'DONE'


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare()
    p=plan()
    j=current(p)
    if '--next' in sys.argv:
        need(j==int(sys.argv[-1]),'stage')
        missing=[k for k in p['order'][j] if not raw(p,j,k).exists()]
        if not missing:
            save(seal(j+1),dict(**checks(p,j),at=time_ns()))
            if j%2==1 and j<16:
                print(order(p,j//2))
            j+=1
    print('Stage',j)
    if j<len(p['order']):
        for k in p['order'][j]:
            f=raw(p,j,k)
            print(p['keys'][k],p['models'][k],k,entry(p,j,k)['pick'] if f.exists() else 'open')
