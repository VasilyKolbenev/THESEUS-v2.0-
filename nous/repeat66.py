"""One fixed series of thirty-two alternate worlds from the original history."""
from . import cedar66 as lab
from . import inquiry66 as student
from .life65 import digest,save,read,sha,check
import time

STOP=lab.OUT/'replicas.json'

def seeds():
    s=lab.plan()['seed']
    return [s+i for i in range(1,33)]

def fork(seed):
    ck=lab.check_parent()
    state=lab.migrated(ck)
    parent=ck['parent']
    receipt=ck['receipt']
    rows=[]
    for spec in lab.world.schedule(seed):
        row,receipt=lab.tick(state,spec,parent,receipt)
        parent=digest(row)
        rows.append(row)
    report=lab.report(rows)
    return dict(seed=seed,criteria=report['criteria'],passed=report['passed'],head=parent,
                stats=report['combined'],evals=report['blocks'][1::2])

def repeat(write=False):
    base=read(lab.STOP)
    runs=[]
    for seed in seeds():
        runs.append(fork(seed))
    count=sum(x['passed'] for x in runs)
    total=dict(parent=sha(lab.STOP),runs=runs,n=len(runs),count=count,robust=count>=24,
               counts={k:sum(s['criteria'][k] for s in runs) for k in runs[0]['criteria']})
    if write and not STOP.exists():save(STOP,dict(at=time.time_ns(),**total))
    old=read(STOP)
    check(old==dict(at=old['at'],**total) and old['at']>base['at'],'replication')
    return total

if __name__=='__main__':
    import sys
    z=repeat('--write' in sys.argv)
    print(z['count'],z['counts'])
