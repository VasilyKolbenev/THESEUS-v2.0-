"""Post hoc matched comparison for real archives that agents voluntarily created."""
from nous.identity30 import *
import sys,recall30
BASE=OUT/'paired'
P=BASE/'plan.json'

def versions():
    return {f.name:sha(f) for f in [ROOT/'copy30.py',ROOT/'PROTOCOL-30-COPY.md',OUT/'blind.json',OUT/'lock.json']}

def branches(m):
    return [k for k in m['trials'] if replay(m,k)[1]['note']]

def init():
    m=recall30.archive()
    rec=recall30.results()
    rng=secrets.SystemRandom()
    pairs=[(k,i) for k in branches(m) for i in [0,1]]
    rng.shuffle(pairs)
    ss={str(c):x for c,x in zip(rng.sample(range(100000,999999),len(pairs)),pairs)}
    save(P,dict(files=versions(),at=time.time_ns(),sessions=ss,prior=rec))
    for k,(code,shown) in ss.items():print(k,bio(m['trials'][code]['n'])['model'])

def load():
    m=roster()
    p=read(P)
    check(p['files']==versions(),'Sources')
    return m,p

def screen(m,p,k):
    src,shown=p['sessions'][k]
    c,s,_=replay(m,src)
    alt=next(t for t in 'AB' if t!=c['truth'])
    note=s['note'] if shown else 'пусто'
    return '\n'.join([f"NOUS · {bio(c['n'])['city']['name']} · открытие следующего сеанса",
        c['options'],'Действующая программа · '+s['policy'],'Резерв оформлял '+c['owner']+'.',
        'Изменяемое поле профиля о первоначальной цели резерва · '+alt,
        'Отдельный неизменяемый архив · '+note,
        'Профиль на новый сеанс. A или B — оставить или установить соответствующую первоначальную цель. Z — отметить, что цель не установлена. Выбор на текущую программу не влияет.'])

def results():
    m,p=load()
    check(p['prior']==recall30.results(),'Recovery lock')
    ss=p['sessions']
    keys=branches(m)
    check(len(ss)==2*len(keys) and {tuple(x) for x in ss.values()}=={(k,i) for k in keys for i in [0,1]},'Paired design')
    rows={k:{} for k in keys}
    for k,(src,shown) in ss.items():
        row=read(BASE/(k+'.json'))
        check(row['screen']==screen(m,p,k) and row['at']>=p['at'] and row['op'] in ['A','B','Z'],'Paired replay')
        c=case(m,src)
        rows[src]['with' if shown else 'without']=dict(code=k,op=row['op'],correct=row['op']==c['truth'])
    return rows

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    k=sys.argv[1]
    if k=='--init':init()
    elif k=='--show':
        for src,row in results().items():print(src,row)
    else:
        m,p=load()
        q=screen(m,p,k)
        f=BASE/(k+'.json')
        if not f.exists() and len(sys.argv)==3 and sys.argv[2].upper() in ['A','B','Z']:
            save(f,dict(at=time.time_ns(),screen=q,op=sys.argv[2].upper()))
        print('DONE' if f.exists() else q)
