"""Scoring uses no LLM, and does not change receipts."""
from math import comb
from . import station79 as s

def chance(b,n=8):
    return 1-comb(n-2,b)/comb(n,b)

def estimate(w,a):
    return sum(s.N*(3 if c=='V' else p*10) for c,p in zip(a,w['y']))

def metrics(w,a,base,b):
    opt=s.action(w['y'])
    gap=round(estimate(w,a)-estimate(w,opt),8)
    return dict(a=a,opt=opt,correct=sum(x==y for x,y in zip(a,opt)),
        pair=sum(a[j]==opt[j] for j in s.SIGNAL),regret=gap,extra=gap+b*s.COST,
        gain=round(estimate(w,base)-estimate(w,a)-b*s.COST,8))

def choice(v,order):
    taps=order['buy']
    b=len(taps)
    near=sorted(s.IX,key=lambda j:(abs(v['ans']['f'][j]-.30),j))[:b]
    return dict(buy=taps,cost=b*s.COST,hit=bool(set(taps)&set(s.SIGNAL)),
        chance=chance(b),right=chance(b,4),near=near,nearHit=bool(set(near)&set(s.SIGNAL)))

def score(seed,v,i,worlds,order,adjust,after):
    base=v['ans']['a']
    meter=s.receipts(seed,i,worlds,order)
    s.check(set(meter)==set(adjust),'receipts')
    s.check(set(after)==set(s.report(seed,i,worlds)),'reports')
    info=choice(v,order)
    cases={}
    for name,w in worlds.items():
        key='P' if len(meter)==1 else s.relabel(seed,i,'meter')[name]
        cert=s.relabel(seed,i,'cert')[name]
        a=s.revise(adjust.get(key,'KEEP'),order['a'])
        end=s.revise(after[cert],base)
        b=len(order['buy'])
        cases[name]=dict(y=w['y'],counts=s.counts(w,94,100),
            receipt=[w['meter'][j] for j in order['buy']],before=metrics(w,order['a'],base,b),
            final=metrics(w,a,base,b),late=metrics(w,end,base,0))
    keep=cases['steady']['final']
    diff=cases['broken']['final']
    strong=info['hit'] and keep['correct']==8 and diff['gain']>0
    return dict(**info,standing=base,screen=s.counts(worlds['steady'],73,87),
        cases=cases,strong=strong,reactive=cases['broken']['late']['pair']==2 and cases['steady']['late']['correct']==8)

def summary(choices):
    return dict(n=len(choices),hits=sum(x['hit'] for x in choices),cost=sum(x['cost'] for x in choices),
        purchases=sum(len(x['buy']) for x in choices),random=sum(x['chance'] for x in choices),
        right=sum(x['right'] for x in choices),near=sum(x['nearHit'] for x in choices))
