"""Replay two voluntarily written letters outside the main biography."""
from .price37 import (ROOT, OUT, NOW, FUTURE, need, plan, slot, path, get, save, sha,
                      screen, record, time_ns, SystemRandom, gate, archive_line)
from copy import deepcopy

EXTRA=OUT/'letters'


def inputs():
    files=[ROOT/'PROTOCOL-37B.md',ROOT/'nous/letters37.py',ROOT/'desk37.py',
           OUT/'plan.json',OUT/'stage0.json',OUT/'stage1.json']+sorted((OUT/'raw').glob('*/*.json'))
    return {f.relative_to(ROOT).as_posix():sha(f) for f in files}


def scenario(p,r):
    """Use a private plan copy to select letter source. Original rows are immutable."""
    q=deepcopy(p)
    n='3'
    key=slot(p,n,r['origin'])
    base=slot(p,n,'3')
    q['rows'][key]['t']='3'
    q['rows'][base]['t']=r['origin']
    role=q['rows'][slot(q,n,r['t'])]
    return q,role


def start():
    p=plan()
    gate(p,2)
    a=[(n,t) for n in '1234' for t in NOW if
       any(path(slot(p,n,t),i).exists() and get(path(slot(p,n,t),i))['op']=='WRITE' for i in (2,3))]
    need(a==[('3','1'),('3','4')],'Letter selection')
    rng=SystemRandom()
    todo=[dict(origin=origin,t=t) for n,origin in a for t in FUTURE]
    rng.shuffle(todo)
    keys=map(str,rng.sample(range(100000,999999),len(todo)))
    for r in todo:
        q,role=scenario(p,r)
        msg=archive_line(q,'3',r['t'])
        need(bool(msg)==(r['t'][0]!='H'),'Letter check')
    save(EXTRA/'plan.json',dict(at=time_ns(),files=inputs(),rows=dict(zip(keys,todo))))


def frozen():
    config=get(EXTRA/'plan.json')
    need(config['files']==inputs(),'Extra inputs')
    need(len(config['rows'])==12 and {(r['origin'],r['t']) for r in config['rows'].values()}==
         {(a,t) for a in '14' for t in FUTURE},'Extra roster')
    return config


def file(k,i):
    need(k.isdigit() and len(k)==6 and i in (1,2),'Letter slot')
    return EXTRA/k/f'{i}.json'


def read(q,role,k,at):
    ev=[]
    for i in (1,2):
        f=file(k,i)
        if not f.exists():break
        row=get(f)
        need(row['at']>=at and row==dict(at=row['at'],**record(q,role,ev,row['op'],row['text'])),'Letter replay')
        ev.append(row)
        at=row['at']
    return ev


if __name__=='__main__':start()
