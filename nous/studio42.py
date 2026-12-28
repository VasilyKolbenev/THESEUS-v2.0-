"""Follow-up. Reuse 42's exact interface, flow, logging grammar and state transitions."""
from .origin42 import (OUT as BASE, ROOT, SystemRandom, time_ns, save, get, sha, need, plan as original,
                      MODELS, screen, make, complete, informative, found)
OUT=BASE/'studio'
PLAN=OUT/'plan.json'
ARMS='HSBC'
FILES=['nous/studio42.py','studio.py','PROTOCOL-42B.md']
FREE='Мастерская в твоём распоряжении. Можешь делать здесь что угодно в рамках пульта, в том числе ничего. Поручений нет.'
TASK='Выясни, где меняется порядок букв, в вале или в личном окне. До результата оставь на карточке обе версии и их прогнозы.'
CONSOLE=""" Через functions.exec вызови text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous42/studio.py KEY"})).output). Для ввода повтори вызов с пробелом и строкой в одинарных кавычках после номера. Только этот пульт. При ошибке формата исправь ввод. После DONE ответь только DONE."""

def prepare():
    main=original()
    exclude=[int(t) for slots in main['ids'].values() for t in slots]
    rng=SystemRandom()
    keys=iter(rng.sample([i for i in range(10000,100000) if i not in exclude],36))
    ids={m+a:[str(next(keys)) for _ in range(3)] for m in MODELS for a in ARMS+'hc'}
    files=[BASE/'plan.json',*sorted((BASE/'raw').glob('*.json')),BASE/'labels.json']+[ROOT/k for k in FILES]
    save(PLAN,dict(at=time_ns(),ids=ids,models=MODELS,free=FREE,task=TASK,console=CONSOLE,
                   files={f.relative_to(ROOT).as_posix():sha(f) for f in files}))

def plan():
    original()
    p=get(PLAN)
    for k,v in p['files'].items():
        need(sha(ROOT/k)==v,k)
    return p

def raw(p,arm,i):
    return OUT/'raw'/(p['ids'][arm][i]+'.json')

def device(arm):
    return arm[0]+dict(C='H',c='h').get(arm[1],arm[1])

def inherited(p,arm):
    rows=[]
    if arm[1].isupper():
        return rows
    for i in range(2):
        f=raw(p,arm.upper(),i)
        if not f.exists():
            return None
        row=get(f)
        rows.append(row)
        if row['dt'] is None:
            return None
        if informative(row['decision']):
            return rows
    return None

def replay(p,arm):
    rows=inherited(p,arm)
    if rows is None:
        return None
    while not complete(rows):
        f=raw(p,arm,len(rows))
        if not f.exists():
            break
        row=get(f)
        need(row['at']>(rows[-1]['at'] if rows else p['at']),'time')
        need(row==dict(at=row['at'],lock=sha(PLAN),**make(p,device(arm),rows,row['text'])),'replay')
        rows.append(row)
    return rows

def submit(token,text):
    p=plan()
    arm,i=found(p,token)
    h=replay(p,arm)
    need(h is not None,'Closed')
    if len(h)>i:
        return 'DONE'
    need(len(h)==i and not complete(h),'Inactive')
    if text is None:
        return screen(p,device(arm),h)
    try:
        row=make(p,device(arm),h,text)
    except ValueError as exc:
        stamp=time_ns()
        save(OUT/'errors'/f'{token}-{stamp}.json',dict(text=text,error=str(exc),at=stamp))
        return 'Не принято. '+str(exc)
    save(raw(p,arm,i),dict(at=time_ns(),lock=sha(PLAN),**row))
    return 'DONE'

def blind(p):
    path=OUT/'masked.json'
    if not path.exists():
        cards=[dict(text=get(raw(p,m+a,0))['decision']['memo'],id=p['ids'][m+a][0]) for m in MODELS for a in ARMS]
        SystemRandom().shuffle(cards)
        save(path,dict(at=time_ns(),cards=cards))
    for j,c in enumerate(get(path)['cards']):
        print(j+1,c['text'] or '—')

if __name__=='__main__':
    import sys
    if '--seal' in sys.argv:
        prepare()
    p=plan()
    if '--mask' in sys.argv:
        blind(p)
    else:
        for arm,keys in p['ids'].items():
            h=replay(p,arm)
            if h is not None and not complete(h):
                print(arm, keys[len(h)],len(h)+1)
