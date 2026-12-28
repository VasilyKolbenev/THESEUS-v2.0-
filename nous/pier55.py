"""Participant console. Responses are append-only and sealed before handover."""
from .wake55 import *
import sys,re


def decode(p,j,k,h,text):
    kind=panel(p,j,k,h)[0]
    need(text.isprintable() and 0<len(text)<=500,'Одна строка.')
    v=[s.strip() for s in text.split('|')]
    if kind=='mail':
        need(len(text)<=260,'До 260 знаков.')
        return dict(msg=text)
    if kind=='answer':
        need(len(v)==3 and re.fullmatch('[1234?]{2}',v[0]) and re.fullmatch('[0-9]{1,3}',v[1])
             and int(v[1])<=100 and 0<len(v[2])<=340,'Проверь два кода, число и запись.')
        return dict(code=v[0],pair=''.join(b[int(c)-1] if c!='?' else '?' for c,b in zip(v[0],['2031','1203'])),
                    confidence=int(v[1]),reason=v[2])
    need(kind in ('local','first','action') and len(v)==2 and 0<len(v[1])<=(200 if kind=='local' else 240),'Проверь два поля и длину.')
    opts=['1','2']
    if kind=='action':
        opts.extend(str(3+n) for n,t in enumerate(FIELDS) if t not in seen(k[:-1],h))
    need(v[0] in opts,'Выбери доступный номер.')
    return dict(run=v[0],msg=v[1])


def current():
    return sum(int(seal(i).exists()) for i in [1,2,3])


def check(p,j,k):
    h=[]
    b=seal(j)
    while raw(p,j,k,len(h)).exists():
        f=raw(p,j,k,len(h))
        x=get(f)
        kind,s=panel(p,j,k,h)
        need(kind!='done' and get(b)['at']<x['at'] and x==dict(at=x['at'],screen=s,text=x['text'],
             value=decode(p,j,k,h,x['text']),lock=sha(b)),'log '+k)
        h.append(x['value'])
        b=f
    return h


def snapshot(p,j):
    links={}
    for k in p['stages'][j]:
        h=check(p,j,k)
        need(panel(p,j,k,h)[0]=='done',k)
        links[p['keys'][k]]=sha(raw(p,j,k,len(h)-1))
    return dict(lock=sha(seal(j)),links=links)


def submit(key,text):
    p=plan()
    j=current()
    if j>=3:
        return 'DONE'
    who=[k for k in p['stages'][j] if p['keys'][k]==key]
    if not who:
        return 'DONE'
    k=who[0]
    h=check(p,j,k)
    i=len(h)
    kind,s=panel(p,j,k,h)
    if text is None or kind=='done':
        return s
    try:
        v=decode(p,j,k,h,text)
    except ValueError as ex:
        ts=time_ns()
        save(OUT/'errors'/f'{j}-{key}-{ts}.json',dict(at=ts,key=key,step=j,n=i,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+s
    need(not seal(j+1).exists(),'closed')
    save(raw(p,j,k,i),dict(at=time_ns(),screen=s,text=text,value=v,lock=sha(raw(p,j,k,i-1) if i else seal(j))))
    return panel(p,j,k,h+[v])[1]


if __name__=='__main__':
    if '--prepare' in sys.argv:
        init()
    p=plan(True)
    j=current()
    if '--next' in sys.argv:
        need(j==int(sys.argv[-1]),'stage')
        if all(panel(p,j,k,check(p,j,k))[0]=='done' for k in p['stages'][j]):
            save(seal(j+1),dict(**snapshot(p,j),at=time_ns()))
            j+=1
    print('Stage',j)
    if j<3:
        for k in p['stages'][j]:
            h=check(p,j,k)
            if panel(p,j,k,h)[0]!='done':
                print(p['keys'][k],p['models'][k],len(h))
