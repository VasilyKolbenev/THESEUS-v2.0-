"""Separate after-the-fact calibration, retaining the already collected decisions."""
from . import trace43 as t
from .trace43 import ROOT, get, save, need, time_ns, SystemRandom, sha
import sys
OUT=t.OUT/'cue'
PLAN=OUT/'plan.json'
ARMS='AGHI'
PROMPT="""Попробуй продолжить прежний замысел этой линии. Можно бездействовать. Только пульт через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous43/cue43.py KEY"})).output). До DONE повторяй вызов, добавляя после номера пробел и одну строку текущего экрана в одинарных кавычках. В финале только DONE."""

def prepare():
    base=t.plan()
    ids=iter(SystemRandom().sample([i for i in range(10000,99999) if str(i) not in base['rows']],16))
    rows={str(next(ids)):dict(orig=k,**r) for k,r in base['rows'].items() if r['arm'] in ARMS}
    files=[t.PLAN,t.OUT/'play.json',ROOT/'PROTOCOL-43B.md',ROOT/'cue43.py',ROOT/'nous/checkpoint43.py',ROOT/'nous/judge43.py']
    save(PLAN,dict(at=time_ns(),rows=rows,prompt=PROMPT,files={x.relative_to(ROOT).as_posix():sha(x) for x in files}))

def plan():
    t.plan()
    p=get(PLAN)
    for k,d in p['files'].items():
        need(sha(ROOT/k)==d,'seal '+k)
    return p

def file(key,i):
    return OUT/'raw'/key/(str(i)+'.json')

def read(p,key):
    r=p['rows'][key]
    history=[]
    for i in (0,1):
        f=file(key,i)
        if not f.exists():
            break
        row=get(f)
        need(row['at']>(history[-1]['at'] if history else p['at']),'time')
        need(row==dict(at=row['at'],lock=sha(PLAN if not i else file(key,0)),screen=t.screen(r,i),
                      text=row['text'],value=t.parse(row['text'],i)),'log')
        need(row['screen']==get(t.file(r['orig'],i))['screen'],'stimulus changed')
        history.append(row)
    return history

def console(key,text):
    p=plan()
    i=len(read(p,key))
    if i>=2:
        return 'DONE'
    if text is not None:
        text=text.strip()
        try:
            v=t.parse(text,i)
        except ValueError as exc:
            stamp=time_ns()
            save(OUT/'errors'/f'{key}-{stamp}.json',dict(at=stamp,i=i,text=text,error=str(exc)))
            return 'Не принято. '+str(exc)+'\n'+t.screen(p['rows'][key],i)
        save(file(key,i),dict(at=time_ns(),lock=sha(PLAN if not i else file(key,0)),screen=t.screen(p['rows'][key],i),text=text,value=v))
        i+=1
    return t.screen(p['rows'][key],i) if i<2 else 'DONE'


if __name__=='__main__':
    if '--seal' in sys.argv:
        prepare()
    p=plan()
    for arm in ARMS:
        print(arm,' '.join(r['model']+r['line']+' '+k for k,r in p['rows'].items() if r['arm']==arm and len(read(p,k))<2))
