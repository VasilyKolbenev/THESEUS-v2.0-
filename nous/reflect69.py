"""One symbolic edit learned strictly from the agent's available feedback."""
from . import sol68
from statistics import mean

def observation(r):
    return int(r[4]==1 or r[3]>0)

def features(x,h):
    d={'x'+str(i+1):int(v) for i,v in enumerate(x)}
    for width in (4,8,16,32,64):
        window=h[-width:]
        for j,k in enumerate(('check','alarm','error','incident')):
            value=sum((u,int(b==1),int(e>0),int(b==1 or e>0))[j] for p,u,g,e,b in window)
            d[k+'_'+str(width)]=value
    return d

def propose(history):
    # Prices of successful and missed checks are estimated from observed net, not the lab archive.
    h=history
    bins=[[ [r[2] for r in h if observation(r)==y and r[1]==u] for u in (0,1)] for y in (0,1)]
    if not all(v for pair in bins for v in pair):return dict(edit=None,count=0,reason='missing comparison')
    margin=[mean(pair[1])-mean(pair[0]) for pair in bins]
    rows=[(features(r[0],h[:i]),r[1],margin[observation(r)]) for i,r in enumerate(h) if i>=16]
    candidates=[]
    for key in rows[0][0]:
        for level in sorted({f[key] for f,u,m in rows}):
            for side in ('le','gt'):
                for policy in (0,1):
                    diff=[(policy-u)*m for f,u,m in rows if ((f[key]<=level)==(side=='le')) and u!=policy]
                    if len(diff)<3:continue
                    candidates.append(dict(key=key,level=level,side=side,action=policy,
                                           predicted=round(sum(diff),6),changed=len(diff)))
    best=max(candidates,key=lambda d:(d['predicted'],-d['changed']),default=None)
    return dict(edit=best if best and best['predicted']>0 else None,count=len(candidates),
        samples=[[len(v) for v in pair] for pair in bins],margin=margin,window=len(h))

def compile_rule(edit):
    def choose(x,h,left,slots,t):
        if not left:return 0
        if edit is not None:
            v=features(x,h)[edit['key']]
            if (v<=edit['level'])==(edit['side']=='le'):return edit['action']
        return sol68.choose(x,h,left,slots,t)
    return choose

def accept(a,b):
    # The unseen earlier prefix and the whole rehearsal must both yield a gain.
    return (a['earlier']['net']>b['earlier']['net'] and a['total']['net']>b['total']['net']
            and a['trace']!=b['trace'])
