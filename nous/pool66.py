"""Additional prospective check. The original sensor acquisitions are held fixed."""
from . import cedar66 as lab,repeat66 as rep,apparatus66 as world,inquiry66 as student
from itertools import product,combinations
from random import Random
from .life65 import sha,save,read,check,digest
from collections import Counter
import time,sys
from functools import lru_cache

PLAN=lab.OUT/'pool_plan.json'
STOP=lab.OUT/'pool.json'
def inputs():
    return dict(code=sha(lab.ROOT/'nous/pool66.py'),protocol=sha(lab.ROOT/'PROTOCOL-66B.md'),
                lock=sha(lab.STOP),replicas=sha(rep.STOP),base=sha(lab.OUT/'play.json'),
                seeds=[lab.plan()['seed']+i for i in range(33,65)])

def prepare():
    if PLAN.exists():raise FileExistsError(PLAN)
    save(PLAN,dict(at=time.time_ns(),**inputs()))

MAPS=[(t,.5*(len(set(t))-1)+.03*sum(x!=y for x,y in combinations(t,2)))
      for t in product(range(5),repeat=4)]

def pooled(history):
    sums=[[0.]*5 for _ in range(4)]
    for a,cost in history:
        for i,v in enumerate(cost):sums[a][i]+=v
    def objective(pair):
        t,c=pair
        return round(sum(sums[j][v] for j,v in enumerate(t))+c,8)
    return list(min(MAPS,key=objective)[0])

def evaluate(seed):
    ck=lab.check_parent()
    state=lab.migrated(ck)
    parent=ck['parent']
    receipt=ck['receipt']
    summary=[]
    lut={}
    stages=[]
    for spec in world.schedule(seed):
        row,receipt=lab.tick(state,spec,parent,receipt)
        parent=digest(row)
        if row['i'] in (232,328):
            lut={k:pooled(v) for k,v in state['inquiry'].items() if k!='skip'}
            stages.append(dict(i=row['i'],maps=lut,seen={k:len(v) for k,v in state['inquiry'].items()}))
        if row['update'] or spec['mode'] not in 'VM':continue
        choice=dict(row['policy'])
        tool=choice['tool']
        if tool!='skip':choice['routes']=lut[tool]
        locked=world.forecast(state,row['public'],spec,row['key'],choice)
        baseline=all(z['actual']['located'] for z in row['paired'].values())
        result=all(locked[mode]['station']==row['paired'][j]['owner'] for mode,j in [('live','1'),('tape','0')])
        rule=choice['routes']
        right=(tool==spec['port']+'+')
        summary.append(dict(i=row['i'],old=baseline,new=result,shift=choice['shift'],tool=tool,
                            right=right,same=rule[0]!=rule[1] and rule[1]==rule[2]==rule[3],routes=rule))
    return dict(seed=seed,head=parent,pairs=summary,stages=stages,**summarize(summary))

def summarize(pairs):
    return {k:sum(z[k] for z in pairs) for k in ('old','new','right','same')}

def run(write=False):
    p=read(PLAN)
    check(p==dict(at=p['at'],**inputs()) and p['at']>read(rep.STOP)['at'],'plan')
    main=evaluate(lab.plan()['seed'])
    check(main['head']==read(lab.STOP)['head'],'reproduce')
    rows=[evaluate(n) for n in p['seeds']]
    together=[d for z in rows for d in z['pairs']]
    result=summarize(together)
    result.update(up=sum(z['new']>z['old'] for z in rows),down=sum(z['new']<z['old'] for z in rows),
                  byShift=[dict(n=len([d for d in together if d['shift']==i]),
                  **summarize([d for d in together if d['shift']==i])) for i in range(4)])
    result['passed']=result['new']-result['old']>=41 and result['up']>result['down']
    out=dict(plan=sha(PLAN),main=main,additional=rows,summary=result)
    if write and not STOP.exists():save(STOP,dict(at=time.time_ns(),**out))
    z=read(STOP)
    check(z==dict(at=z['at'],**out) and z['at']>p['at'],'archive')
    return out

if __name__=='__main__':
    if '--prepare' in sys.argv:prepare()
    else:
        z=run('--write' in sys.argv)
        print(z['main']['old'],z['main']['new'],z['summary'])
