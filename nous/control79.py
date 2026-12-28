"""Descriptive controls only, designed after initial local choices. Never shown to operators."""
from math import comb
from . import station79 as s, measure79 as m
import revision77

def prior_policy(i,v,w,f):
    # Rebase the archived program at day 73. The forecast comes from the operator.
    fn=revision77.authors()[i]
    p=tuple(f)
    rule=v['ans']['a']
    day73={j:s.previous.sample(s.read(s.previous.PLAN)['seed'],i,'probe',v['truth'],12)[j] for j in v['probes']}
    past=tuple((day73 if t==0 else {},tuple(v['ans']['f']),rule) for t in range(21))
    cert=tuple(tuple(r) for r in w['steady']['work'][:15])
    args=p,rule,cert,past
    taps=list(fn(*args,None))
    record=m.choice(v,dict(buy=taps))
    for k,world in w.items():
        now={j:world['meter'][j] for j in taps}
        _,a=fn(*args,now)
        record[k]=m.metrics(world,a,rule,len(taps))
    return record

def reference(i,v,w):
    actual=prior_policy(i,v,w,v['ans']['f'])
    old=prior_policy(i,v,w,s.previous.history(i)['p'])
    baseline={}
    for name,r in w.items():
        rates=[x/168 for x in s.counts(r,94,100)]
        baseline[name]=m.metrics(r,s.action(rates),v['ans']['a'],0)
    return dict(author=actual,old=old,threshold=baseline)

def price():
    # Test the row that starts at 40% in the right-hand pair.
    # Up to two errors in twelve means selecting the opposite assignment.
    def low(p):return sum(comb(12,k)*p**k*(1-p)**(12-k) for k in range(3))
    steady=s.COST+72*low(.4)
    broken=s.COST+72*(1-low(.1))
    return dict(steady=steady,broken=broken,cutoff=steady/(72+steady-broken))
