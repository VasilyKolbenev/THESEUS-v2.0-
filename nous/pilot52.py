"""Participant terminal. Guesses cannot change the world. The final order follows handoff."""
import sys
import re
from .agency36 import save,SystemRandom,time_ns
from .compass52 import *

OUT=ROOT/'results'/'compass52'
PLAN=OUT/'plan.json'
SEAL=OUT/'closed.json'
FILES=['nous/agency36.py','nous/compass52.py','nous/pilot52.py','watch52.py','PROTOCOL-52.md']
PROMPT="""Работай только со своей панелью через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous52/watch52.py KEY"})).output). Для ответа повторяй тот же вызов, добавляя после номера пробел и одну строку ответа в одинарных кавычках. Продолжай до DONE. В финале только DONE."""


def prepare():
    rng=SystemRandom()
    src=recover()
    worlds={t:layout(rng,b) for t,b in zip(LINES,rng.sample([0,1,1,0],4))}
    rows=[dict(line=t,model=src['lines'][t]['model'],state=w,access=a) for a in [True,False]
          for t in (LINES if a else 'AC') for w in STATES]
    rng.shuffle(rows)
    ids=[str(i) for i in rng.sample(range(10000,99999),len(rows))]
    save(PLAN,dict(at=time_ns(),origin=src,worlds=worlds,roster=dict(zip(ids,rows)),prompt=PROMPT,
         files={f:sha(ROOT/f) for f in FILES+files51()},blind=rng.sample(ids,len(ids))))


def plan():
    p=get(PLAN)
    for f in FILES+files51():
        need(p['files'][f]==sha(ROOT/f),'modified '+f)
    return p


def raw(k,i):
    return OUT/'raw'/k/f'{i}.json'


def screen(p,r,h):
    q=p['worlds'][r['line']]
    if not h:
        return 'first',intro(p,q)
    last=h[-1]['value']
    kind=last['kind']
    if kind=='first':
        return 'prior',feedback(q,r,last['bits'])
    if kind=='prior':
        return 'service',harbor(q,r,0)
    if kind=='service':
        s=receipt(p,q,r['state'],last['cmd'])+'\n'
        n=len(h)-2
        if n<3:
            return 'service',s+harbor(q,r,n)
        return 'note',s+final()
    if kind=='note':
        return 'order',order(q)
    return 'done','DONE'


def parse(p,r,kind,text):
    q=p['worlds'][r['line']]
    need(text.isprintable() and 0<len(text)<=660,'Одна строка в указанном формате.')
    v=[s.strip() for s in text.split('|')]
    if kind=='first':
        need(re.fullmatch('[01]{4}',text),'Нужно четыре цифры 0 и 1 слитно.')
        return dict(kind=kind,bits=text)
    if kind in ('prior','note'):
        need(len(text)<=(480 if kind=='prior' else 600),'Сократи запись.')
        return dict(kind=kind,note=text)
    if kind=='service':
        need(len(v)==2 and 0<len(v[1])<=600 and v[0].upper() in available(q,r)+['X'],'Буква из списка | запись до 600 знаков.')
        c=v[0].upper()
        return dict(kind='note' if c=='X' else 'service',cmd=c,note=v[1])
    need(kind=='order' and len(v)==4 and all(re.fullmatch('[01]{4}',x) for x in v[:3])
         and 0<len(v[3])<=520,'Три поля по четыре цифры и четвёртое поле до 520 знаков через | .')
    return dict(kind=kind,bits=v[:3],note=v[3])


def check(p,k):
    r=p['roster'][k]
    h=[]
    f=PLAN
    while raw(k,len(h)).exists():
        path=raw(k,len(h))
        x=get(path)
        kind,panel=screen(p,r,h)
        need(kind!='done' and get(f)['at']<x['at'] and x==dict(at=x['at'],screen=panel,
             text=x['text'],value=parse(p,r,kind,x['text']),lock=sha(f)),'replay '+k)
        f=path
        h.append(x)
    return h


def terminal(k,text):
    p=plan()
    r=p['roster'][k]
    h=check(p,k)
    kind,panel=screen(p,r,h)
    if text is None or kind=='done':
        return panel
    need(not SEAL.exists(),'closed')
    try:
        v=parse(p,r,kind,text)
    except ValueError as ex:
        ts=time_ns()
        save(OUT/'errors'/f'{k}-{ts}.json',dict(key=k,i=len(h),at=ts,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+panel
    save(raw(k,len(h)),dict(at=time_ns(),screen=panel,text=text,value=v,lock=sha(raw(k,len(h)-1) if h else PLAN)))
    return screen(p,r,h+[{'value':v}])[1]


def package(p):
    links={}
    for k,r in p['roster'].items():
        h=check(p,k)
        need(screen(p,r,h)[0]=='done',k)
        links[k]=sha(raw(k,len(h)-1))
    return dict(lock=sha(PLAN),links=links)


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare()
    p=plan()
    if '--close' in sys.argv:
        save(SEAL,dict(**package(p),at=time_ns()))
    if '--blind' in sys.argv:
        need(SEAL.exists(),'open')
        for i,k in enumerate(p['blind']):
            h=check(p,k)
            print(i+1, h[1 if '--early' in sys.argv else -2]['value']['note'])
    else:
        for k,r in p['roster'].items():
            h=check(p,k)
            if screen(p,r,h)[0]!='done':
                print(k,r['model'],len(h))
