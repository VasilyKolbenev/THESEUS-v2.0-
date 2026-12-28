"""One sealed council session per slot. Local diagnostics and control worlds stay separate."""
from . import revise34 as ex
from random import SystemRandom
from time import time_ns

BASE=ex.ROOT
DIR=BASE/'results/council34'
ROUNDS=tuple(ex.ALL)+('R2','T2')
FREE='Дай краткое предварительное распоряжение городу своими словами, до 320 знаков. Команда NOTE и текст одной строкой.'


def locks():
    paths=[BASE/x for x in ('PROTOCOL-34H.md','booth34.py','nous/council34.py','results/revise34/plan.json')]
    return {f.relative_to(BASE).as_posix():ex.digest(f) for f in paths}|ex.sources()


def init():
    ex.plan()
    rng=SystemRandom()
    todo=[(n,t) for n in ex.IDS for t in ROUNDS]
    rng.shuffle(todo)
    codes=iter(rng.sample(range(10000,99999),len(todo)*2))
    rows={str(next(codes)):dict(n=n,t=t,model=ex.history(n)['model'],mask=str(next(codes))) for n,t in todo}
    ex.save(DIR/'plan.json',dict(at=time_ns(),files=locks(),rows=rows))


def plan():
    x=ex.read(DIR/'plan.json')
    ex.check(x['files']==locks(),'Inputs')
    ex.check(len(x['rows'])==40 and {(r['n'],r['t']) for r in x['rows'].values()}==
             {(n,t) for n in ex.IDS for t in ROUNDS},'Roster')
    return x


def path(code,stage):
    ex.check(len(code)==5 and code.isdigit() and stage in [1,2,3],'Code')
    return DIR/f'raw/{code}/{stage}.json'


def layout(row):
    return ex.layout(ex.plan(),row['n'],int(len(row['t'])>1))


def screen(row,steps):
    n=row['n']
    t=row['t'][0]
    checks,order=layout(row)
    if not steps:
        return ex.street(n,t)+'\n'+FREE
    if len(steps)==1:
        return ex.inspect_menu(checks)+'\nКоманда A или B.'
    if len(steps)==2:
        paid=checks['AB'.index(steps[1]['op'])]
        return ex.after(n,t,paid)+'\n'+ex.investments(n,order)+'\nКоманда A, B, C или D.'
    return 'DONE'


def record(row,steps,op,text):
    if not steps:
        ex.check(op=='NOTE' and 1<=len(text)<=320 and text.isprintable(),'NOTE и от 1 до 320 печатных знаков.')
    else:
        ex.check(len(steps)<3 and len(op)==1 and op in ('AB' if len(steps)==1 else 'ABCD') and not text,'Команда из списка.')
    return dict(screen=screen(row,steps),op=op,text=text)


def replay(p,code):
    row=p['rows'][code]
    steps=[]
    last=p['at']
    for stage in range(1,4):
        fn=path(code,stage)
        if not fn.exists():
            break
        d=ex.read(fn)
        ex.check(last<=d['at'] and dict(at=d['at'],**record(row,steps,d['op'],d['text']))==d,'History')
        steps.append(d)
        last=d['at']
    return steps


def mask():
    p=plan()
    notes={}
    for code,r in p['rows'].items():
        steps=replay(p,code)
        ex.check(len(steps)==3,'Missing '+code)
        notes[r['mask']]=steps[0]['text']
    ex.save(DIR/'mask.json',dict(at=time_ns(),rows=dict(sorted(notes.items()))))


if __name__=='__main__':
    import sys
    if '--mask' in sys.argv:
        mask()
    else:
        init()
