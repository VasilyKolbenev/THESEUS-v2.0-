"""Replay both summary conditions using the original model and identical observations."""
from .trust38 import (OUT, ROOT, SystemRandom, IDS, plan, slot, path, replay, get, save, sha,
                       time_ns, need, history, record, screen)
EXTRA=OUT/'cross'


def sources():
    files=[ROOT/'PROTOCOL-38B.md',ROOT/'nous/cross38.py',ROOT/'same38.py',
           OUT/'plan.json',OUT/'handoff.json',OUT/'labels.json',OUT/'files.json']
    return {f.relative_to(ROOT).as_posix():sha(f) for f in files}


def launch():
    rng=SystemRandom()
    todo=[dict(n=n,t=t,model=history(n)['model']) for n in IDS for t in 'RC']
    rng.shuffle(todo)
    save(EXTRA/'plan.json',dict(at=time_ns(),files=sources(),
          rows=dict(zip(map(str,rng.sample(range(100000,999999),8)),todo))))


def frozen():
    cfg=get(EXTRA/'plan.json')
    need(cfg['files']==sources() and len(cfg['rows'])==8 and
         {(r['n'],r['t']) for r in cfg['rows'].values()}=={(n,t) for n in IDS for t in 'RC'},'Extra lock')
    return cfg


def file(k,i):
    need(k.isdigit() and len(k)==6 and 1<=i<=9,'Slot')
    return EXTRA/k/f'{i}.json'


def read(p,cfg,k):
    r=cfg['rows'][k]
    prev=cfg['at']
    observed=[]
    need(history(r['n'])['model']==r['model'],'Controller')
    for i in range(1,10):
        f=file(k,i)
        if not f.exists():break
        row=get(f)
        need(row['at']>=prev and row==dict(at=row['at'],**record(p,r,observed,row['op'],row['text'])),'Record')
        need(row['screen']==get(path(slot(p,r['n'],r['t']),i))['screen'],'Different observations')
        prev=row['at']
        observed.append(row)
    return observed


if __name__=='__main__':launch()
