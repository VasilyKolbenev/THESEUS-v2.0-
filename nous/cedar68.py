"""Protocol lock and adapter. The live policy receives five positional arguments only."""
from pathlib import Path
from random import SystemRandom
from time import time_ns
from .life65 import sha,read,save,digest,check
from . import plant68 as world
old=world.old
core=old.core
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar68'
PLAN=OUT/'plan.json'
STOP=OUT/'closed.json'
LOCK=OUT/'locked.json'
ORIGIN='087c541d5919d6fe8aec1f6781e40c3694332562edeb0b3ad8831bb3ddc5a011'
FILES=['nous/plant68.py','nous/cedar68.py','author68.py','BRIEF-68.txt','PROTOCOL-68.md']
def origin():
    old.plan()
    f=old.snapshot(472)
    s=read(f)
    check(sha(f)==ORIGIN==read(old.STOP)['snapshots']['472'],'origin')
    check(sha(old.frame(472))==read(old.STOP)['head']==s['parent'],'history')
    check(digest(s['state'])==read(old.frame(472))['state'],'state')
    return s
def config(seed):
    return dict(seed=seed,files={k:sha(ROOT/k) for k in FILES},previous=sha(old.STOP),origin=ORIGIN,
         cases=digest(world.schedule(seed)),replicas=[(seed+n*2654435761)%(2**52) for n in range(1,17)])
def prepare():
    check(not PLAN.exists() and not list((old.ROOT/'runtime/cedar67').glob('tick-*.json')),'existing history')
    old.replay()
    origin()
    save(PLAN,dict(at=time_ns(),**config(SystemRandom().getrandbits(52))))
    print('Plan',sha(PLAN))
def plan():
    x=read(PLAN)
    check(x==dict(at=x['at'],**config(x['seed'])),'plan')
    return x
def programs(write=False):
    import author68
    p=plan()
    entries={}
    for k in ('sol','terra'):
        f=OUT/(k+'.json')
        row=read(f)
        check(row==dict(name=k,source=author68.inspect(k),at=row['at'],plan=sha(PLAN)) and row['at']>p['at'],'source')
        entries[k]=row
    files={k:sha(ROOT/k) for k in ['nous/measure68.py','cedar68.py']}
    return old.stamp(LOCK,dict(entries=entries,files=files,parent=origin()['parent']),write,max(r['at'] for r in entries.values()))

def args(history,panel,t):
    slots=32-(t-1)%32
    left=8-sum(r[1] for r in history[len(history)-(32-slots):])
    check(left>=0,'quota')
    return tuple(panel),tuple((tuple(x),u,g,e,b) for x,u,g,e,b in history),left,slots,t
def decision(fn,history,panel,t):
    a=args(history,panel,t)
    action=fn(*a)
    check(type(action) in (bool,int) and action in (0,1) and action<=a[2],'invalid policy output')
    return int(action)
def memory(panel,u,score):
    return [panel,u,score['net'],score['errors'],score['bench']]
def advance(history,r):
    history.append(r)
    del history[:-160]
def station(s,case):
    route=s['lab']['route']
    return [world.bench(route,case,bool(i)) for i in [0,1]]
def tally(bench):
    obs=bench['observed']
    return dict(net=-bench['fee'],errors=0,bench=int(len(obs)==2) if obs else -1,fees=bench['fee'])
def evaluate(s,spec,pub,key,h,bench,total):
    out=world.process(s,pub,key,spec,bench['route'],h)
    total['net']=round(total['net']+out['net'],6)
    total['fees']=round(total['fees']+out['fee'],6)
    total['errors']+=1-out['perfect']
    return out

def batch(s,case,parent,receipt,choose,commit=None,full=True):
    history=s['monitor']['history']
    t=s['monitor']['t']+1
    x=case['panel']
    u=decision(choose,history,x,t)
    left,slots=args(history,x,t)[2:4]
    before=digest(s)
    intent=dict(parent=parent,t=t,prior=before,x=x,left=left,slots=slots,action=u,first=s['age']+1)
    if commit:commit(t,intent)
    # From here on only: reference readout and actual work.
    benches={str(d):station(s,dict(case,depth=d)) for d in ([2,3] if full else [case['depth']])}
    totals={k:[tally(z) for z in v] for k,v in benches.items()}
    active=str(case['depth'])
    s['credits']-=benches[active][u]['fee']
    items=[]
    for spec in world.packets(case):
        pulse=core.pulse(s)
        pub,key=old.world.apparatus(spec,pulse)
        h=old.world.hidden(spec,key,pub,spec['live'])
        # Truth and calibration of packets do not depend on memory depth.
        alternatives={}
        for d in benches:
            alt=dict(spec,depth=int(d))
            alternatives[d]=[evaluate(s,alt,pub,key,h,bench,totals[d][j]) for j,bench in enumerate(benches[d])]
        out=alternatives[active][u]
        feedback=dict(cal=h['cal'],miss=h['miss'],hit=out['hit'],brier=out['brier'],receipt=receipt)
        core.advance(s,s['model'],pub,out,feedback,train=False)
        s['credits']-=out['fee']
        receipt=h['truth'][2*out['keep']+1]
        items.append(dict(i=s['age'],pulse=pulse,station=out['station'],owner=h['owner'],hit=out['hit'],
                          other=alternatives[active][1-u]['hit'],reply=out['reply'],credits=round(s['credits'],5)))
    advance(history,memory(x,u,totals[active][u]))
    s['monitor']['t']=t
    return dict(intent=intent,case=case,checks=benches[active][u]['observed'],prices=totals,items=items,
        credits=s['credits'],state=digest(s)),receipt
