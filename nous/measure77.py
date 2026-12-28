"""Online decisions and observer-only outcomes, split by the seven day embargo."""
from math import isfinite
from statistics import median
from .life65 import check
from . import station77 as w

def execute(fn,v,stream,block=False):
    past=[]
    result=[]
    cert=tuple(x[1] for x in stream)
    old=tuple(v['before'])
    for t,(risk,bad,probes) in enumerate(stream):
        args=(old,v['old'],cert[:max(0,t+1-w.LAG)],tuple(past))
        ordered=tuple(fn(*args,None))
        check(len(ordered)<=2 and len(set(ordered))==len(ordered) and all(type(i) is int and 0<=i<8 for i in ordered),'probe')
        now={} if block else {i:probes[i] for i in ordered}
        f,act=fn(*args,dict(now))
        f=tuple(f)
        check(len(f)==8 and all(0<=x<=1 and isfinite(x) for x in f),'forecast')
        check(isinstance(act,str) and set(act)<=set('KV') and len(act)==8,'command')
        past.append((now,f,act))
        result.append((now,f,act))
    return result

def policy(name):
    def fn(p,rule,cert,past,now):
        if now is None:return []
        if name=='legacy':return p,rule
        if name=='all':return p,'V'*8
        if name=='pooled':
            q=tuple((140*x+sum(r[i] for r in cert))/(140+24*len(cert)) for i,x in enumerate(p))
        elif name=='recent' and cert:
            q=tuple(sum(r[i] for r in cert[-5:])/(24*min(5,len(cert))) for i in range(8))
        else:q=p
        return q,w.action(q)
    return fn

def cost(risk,act):
    return sum(3 if c=='V' else p*10 for c,p in zip(act,risk))*w.USE
def assess(v,world,start,stream,commands,detail=False):
    old=tuple(v['before'])
    base=w.action(old)
    last=stream[-1][0]
    target=w.action(last)
    cut=start+(23 if world=='drift' else 0)
    changed=[i for i in range(8) if target[i]!=base[i]]
    fixed=[i for i in range(8) if i not in changed]
    days=[]
    streak=alarm=0
    hit=first_alarm=None
    expected=actual=paid=miss=charges=0
    delta=gap=over=0
    mse=prior=0
    for t,((risk,bad,_),(now,f,act)) in enumerate(zip(stream,commands),1):
        votes=w.action(f)
        def right(indices):
            return sum(act[i]==votes[i]==target[i] for i in indices)
        meets=bool(changed and right(changed)*4>=3*len(changed) and right(fixed)*4>=3*len(fixed))
        streak=streak+1 if t>=cut and meets else 0
        if hit is None and streak>=3:hit=t
        n_wrong=sum(act[i]==votes[i]!=base[i] for i in range(8))
        alarm=alarm+1 if n_wrong>=2 else 0
        if first_alarm is None and alarm>=3:first_alarm=t
        purchase=len(now)*w.FEE
        incurred=sum(b for b,c in zip(bad,act) if c=='K')
        units=act.count('V')*w.USE*3+10*incurred+purchase
        benchmark=cost(risk,w.action(risk))
        forecast=cost(risk,act)+purchase
        excess=forecast-benchmark
        if t>=start:
            delta+=excess
            gap+=cost(risk,base)-benchmark
        expected+=forecast
        actual+=units
        over+=excess
        paid+=len(now)
        charges+=act.count('V')*w.USE
        miss+=incurred
        if t>w.DAYS-16:
            mse+=sum((x-y)**2 for x,y in zip(f,risk))/128
            prior+=sum((x-y)**2 for x,y in zip(old,risk))/128
        if detail:
            days.append(dict(day=t,cert=max(0,t+1-w.LAG),ordered={str(i):u for i,u in now.items()},
                 forecast=[round(x,6) for x in f],rule=act,risk=[round(x,6) for x in risk],
                 bad=list(bad),total=sum(bad),units=units,expected=round(forecast,4),hit=meets,
                 optimal=w.action(risk),changed=n_wrong,over=round(excess,5)))
    denom=w.DAYS*8*w.USE
    return dict(hit=hit,delay=None if hit is None else hit-cut+1,timely=hit is not None and hit<cut+14,
         early=hit is not None and hit<start+w.LAG,alarm=first_alarm,paid=paid,checks=charges,miss=miss,
         avg=expected/denom,real=actual/denom,over=over/denom,mse=mse,prior=prior,gap=gap,delta=delta,
         **(dict(days=days) if detail else {}))

def aggregate(world,batch):
    n=len(batch)
    def mean(k):return sum(r[k] for r in batch)/n
    delays=[r['delay'] for r in batch if r['delay'] is not None]
    gap=mean('gap')
    gain=None if not gap else 1-mean('delta')/gap
    alarms=sum(r['alarm'] is not None for r in batch)
    timely=sum(r['timely'] for r in batch)
    if world=='steady':
        ok=alarms<=.1*n and mean('over')<=.15
    else:
        ok=timely>=.8*n and gain>=.6 and mean('mse')<=mean('prior')*.5
    return dict(ok=ok,n=n,alarms=alarms,timely=timely,early=sum(r['early'] for r in batch),
           delay=median(delays) if delays else None,hits=len(delays),gain=None if gain is None else round(gain,6),
           **{k:round(mean(k),7) for k in ('avg','real','paid','miss','checks','over','mse','prior')})
