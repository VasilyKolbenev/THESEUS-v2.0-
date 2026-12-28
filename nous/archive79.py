from random import SystemRandom
from time import time_ns,sleep
from . import station79 as s
from .local17 import CHECK
from .life65 import read,sha,check,save

FILES=['PROTOCOL-79.md','nous/station79.py','nous/measure79.py','nous/archive79.py','nous/local79.py','cedar79.py']

def stamp(path,data,prior,write=False):
    if write:
        check(not path.exists(),'already recorded '+path.name)
        if time_ns()<=prior:sleep(.03)
    return s.stamp(path,data,prior,write)

def case(seed,i,v):
    w=s.outcomes(seed,i,v)
    prompts={arm:s.screen(v,w['steady'],arm) for arm in s.ARMS}
    for arm in s.ARMS:
        check(prompts[arm]==s.screen(v,w['broken'],arm),'unblinded')
    check(w['steady']['work'][:21]==w['broken']['work'][:21],'past')
    check(s.action(w['steady']['y'])==v['ans']['a'],'standing')
    return w,prompts

def plan(write=False):
    v=s.ancestry()
    seeds=[SystemRandom().getrandbits(52) for _ in range(8)] if write else read(s.PLAN)['seeds']
    check(len(set(seeds))==len(seeds)==8,'seeds')
    text=[{i:case(seed,i,v[i])[1] for i in s.IDS} for seed in seeds]
    return stamp(s.PLAN,dict(seeds=seeds,archive=s.SOURCE,weights=CHECK,files={k:sha(s.ROOT/k) for k in FILES},
        screens=text),read(s.previous.OUT/'audit.json')['at'],write)

def begin(z,i,arm,n=0):
    return z['screens'][n][i][arm]

def receive(z,v,i,order,phase):
    seed=z['seeds'][0]
    w=s.outcomes(seed,i,v)
    if phase=='meter':
        sheets=s.receipts(seed,i,w,order)
        base=order['a']
    else:
        sheets=s.report(seed,i,w)
        base=v['ans']['a']
    return s.dispatch(sheets,phase,base) if sheets else ''
