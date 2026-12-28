"""Continuation and arm accounting. Policy arguments contain no test labels."""
from pathlib import Path
from copy import deepcopy
from .life65 import sha,save,read,check,digest
from . import cedar68 as prev,measure68 as old
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar69'
PLAN=OUT/'plan.json'
STOP=OUT/'closed.json'
LOCK=OUT/'choices.json'
ORIGIN='316fa7dff0e32942edf8e145e291bc195d4f8594c39cfa9b502796a1606f148e'
stamp=prev.old.stamp
record=old.record

def origin():
    prev.programs()
    f=old.snapshot(6360)
    z=read(prev.STOP)
    check(sha(f)==ORIGIN==z['snapshots']['6360'],'prior snapshot')
    ck=read(f)
    check(ck['parent']==z['head']==sha(old.frame(736)),'prior head')
    check(digest(ck['state'])==read(old.frame(736))['state'],'prior state')
    return ck

def history():
    f=prev.OUT/'play.json'
    check(sha(f)==read(prev.STOP)['play'],'archive')
    return read(f)['tape']

def book(t,wallet,carry=True):
    return wallet if (t-1)%32 else 8+(wallet if carry else 0)

def choose(fn,h,x,t,wallet):
    # Independent copies: neither function can change the stored past.
    a=fn(tuple(x),tuple((tuple(p),u,v,e,b) for p,u,v,e,b in h),wallet,32-(t-1)%32,t)
    check(type(a) in (bool,int) and a in (0,1) and a<=wallet,'policy action')
    return int(a)

def state0(live):
    if live:
        m=origin()['state']['monitor']
        return dict(h=m['history'],wallet=0,t=m['t'])
    return dict(h=[],wallet=0,t=0)

def cost(u,pay,left):
    v=pay[u]
    return dict(buy=u,net=v['net'],errors=v['errors'],left=left,end=left-u,
                avoid=pay[0]['errors']-v['errors'],risk=pay[0]['errors']>0,fee=v['fees'])

def shadow(fn,seq,live,carry=True):
    a=state0(live)
    h=a['h']
    out=[]
    for j,row in enumerate(seq,1):
        t=a['t']+j
        left=book(t,a['wallet'],carry)
        u=choose(fn,h,row['x'],t,left)
        result=cost(u,row['pay'],left)
        out.append(result)
        a['wallet']=left-u
        prev.advance(h,prev.memory(row['x'],u,row['pay'][u]))
    return out

def stats(r):
    n=len(r)
    return dict(n=n,tests=sum(a['buy'] for a in r),bad=sum(a['risk'] for a in r),
        useful=sum(a['buy']*a['risk'] for a in r),spare=r[-1]['end'],
        errors=sum(a['errors'] for a in r),prevented=sum(a['avoid'] for a in r),
        net=round(sum(a['net'] for a in r),4))

def trial(fn):
    seq=history()
    rows=shadow(fn,seq,False)
    return dict(earlier=stats(rows[:576]),recent=stats(rows[576:]),total=stats(rows),
          periods=[stats(rows[j:j+32]) for j in range(0,len(rows),32)],trace=digest(rows))

def frame(t):return OUT/'life'/f'{t:04}.json'
def snapshot(age):return OUT/'snapshots'/f'{age:05}.json'
def intent(t):return OUT/'before'/f'{t:04}.json'
