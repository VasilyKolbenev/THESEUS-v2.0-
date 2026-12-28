"""External plant. Only hints and completed observations cross into the decision API."""
from random import Random
from . import vault69 as past,cedar68 as old
from .life65 import sha,read,save,digest,check
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar70'
PLAN=OUT/'plan.json'
STOP=OUT/'closed.json'
LOCK=OUT/'selection.json'
IDS=('h7','k2','n4')
BASE='8c77a514efffd65efcc9f64fe1fefe116523f0eb4ccb1f74b6682795b04ce4b8'
stamp=old.old.stamp
record=past.record
def origin():
    from . import review69
    review69.plan()
    f=past.snapshot(10456)
    c=read(f)
    z=read(past.STOP)
    check(BASE==sha(f)==z['snapshots']['10456'],'origin')
    check(c['parent']==z['head']==sha(past.frame(1248)),'parent')
    check(digest(c['state'])==read(past.frame(1248))['state'],'state')
    check(c['state']['revision']['balance']==0,'bank')
    return c
def past_records():
    return [[x,u,e,b] for x,u,net,e,b in origin()['state']['monitor']['history']]
def script(seed,n):
    env=Random(seed+113)
    errors=Random(seed+151)
    panels=Random(seed+731)
    packets=Random(seed+923)
    seq=[]
    ports=env.sample(range(4),4)
    for i in range(n):
        pos=i%256
        j=pos//64
        x=[int(panels.random()<.25) for _ in range(4)]
        channel=ports[(j+i//256)%4]
        p=[.015,.22,(.87 if x[channel] else .02),(.58 if x[channel] else .08)][j]
        depth=3 if errors.random()<p else 2
        seq.append(dict(phase=j,depth=depth,panel=x,seed=packets.getrandbits(52),
                        reset=bool(i>0 and i%128==0)))
    return seq

def for_policy(h):
    return tuple((tuple(x),u,e,b) for x,u,e,b in h)
def begin(h=()):
    return dict(h=for_policy(h),p=(),left=0)
def intent(fn,k,m,case,t):
    h=() if case['reset'] else m['h']
    stock=m['left']+(8 if (t-1)%32==0 else 0)
    x=tuple(case['panel'])
    a=fn(k,x,h,m['p'],stock,32-(t-1)%32,t) if k is not None else 0
    check(type(a) in (int,bool) and 0<=a<=3,'invalid action')
    u=int(a) if (a&1)+(a>>1)<=stock else 0
    return dict(t=t,x=list(x),left=stock,action=u,requested=int(a),reset=case['reset'])
def update(m,i,e,b):
    if i['reset']:m['h']=()
    a=i['action']
    x=tuple(i['x'])
    row=(x,a,e,b)
    m['h']=(m['h']+(row,))[-160:]
    if a&2:m['p']=(m['p']+(row,))[-32:]
    m['left']=i['left']-(a&1)-(a>>1)
    return dict(**i,errors=e,bench=b,stock=m['left'])
def longest(bits):
    a=b=0
    for bit in bits:
        a=(a+1) if bit else 0
        b=max(a,b)
    return b
def board(rows):
    return dict(n=len(rows),tests=sum(a['action']&1 for a in rows),
        matches=sum(a['bench']==1 for a in rows),copies=sum(a['action']>>1 for a in rows),
        kinds=len({tuple(a['x']) for a in rows if a['action']&2}),
        gaps=longest(not a['action']&1 for a in rows),
        misses=sum(a['errors'] for a in rows),streak=longest(a['errors']>0 for a in rows),
        flips=sum(a['action']!=b['action'] for a,b in zip(rows,rows[1:])),
        spare=rows[-1]['stock'],empty=sum(a['stock']==0 for a in rows))
def run(fn,k,cases,h=()):
    # Each batch contains one V and one M packet on Y. Confirmed against full paired physics.
    m=begin(h)
    rows=[]
    for t,c in enumerate(cases,1):
        choice=intent(fn,k,m,c,t)
        test=choice['action']&1
        fault=c['depth']==3
        rows.append(update(m,choice,2*int(fault and not test),int(fault) if test else -1))
    return rows
def result(rows):
    return dict(card=board(rows),actions=digest([r['action'] for r in rows]),
                skipped=sum(r['action']!=r['requested'] for r in rows))
