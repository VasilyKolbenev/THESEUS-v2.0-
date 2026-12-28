"""Only the analyst can see whole-population effects. Source-aware post-run estimates."""
from .harbor53 import *


def overview(sizes, routes):
    """Inspect choices only. Magnitude of possible composition effects, never their sign."""
    need(sizes and all(n>0 for n in sizes.values()), 'flows')
    seq=''.join(routes.values())
    need(seq and set(seq)<=set(sizes) and all(routes.values()), 'routes')
    dist={g:(seq.count(g)/len(seq)-v/sum(sizes.values())) for g,v in sizes.items()}
    return dict(missing=[g for g in sizes if g not in seq],
                delta_pp={g:round(100*x,3) for g,x in dist.items()},
                max_mix_pp=round(50*sum(map(abs,dist.values())),3),
                local_gaps={k:[g for g in sizes if g not in route] for k,route in routes.items()})


def audit(p,r,route,forecast):
    xs=trips(p,r,route)
    n=len(xs)
    groups={g:[10*x['seen'] for x in xs if x['gate']==g] for g in GATES}
    count={g:len(v) for g,v in groups.items()}
    w={g:p['port']['sizes'][g]/100 for g in GATES}
    sample=sum(x['seen'] for x in xs)*10/n
    avg={g:sum(v)/len(v) if v else None for g,v in groups.items()}
    # Inaccessible destinations are not imputed. Bounds condition on observed
    # cell means as estimates, not on those estimates being without noise.
    coverage=sum(w[g] for g in GATES if count[g])
    lo=sum(w[g]*avg[g] for g in GATES if count[g])
    hi=lo+100*(1-coverage)
    actual={g:sum(row.count('1') for row in days)*100/sum(map(len,days))
            for g,days in data(p,r).items()}
    mix=sum(actual[g]*(count[g]/n-w[g]) for g in GATES)
    time=sum((avg[g]-actual[g])*count[g]/n for g in GATES if count[g])
    true=target(p,r)
    need(abs(sample-true-mix-time)<1e-8,'error decomposition')
    return dict(order=route,counts=count,means=avg,observed=sample,forecast=forecast,
                target=true,mix=round(mix,4),timing=round(time,4),adjust=round(forecast-sample,4),
                coverage=round(100*coverage),lower=round(lo,2),upper=round(hi,2),
                **score(p,r,route,forecast))


def policies(p,r):
    t=r['line']
    best=max(GATES,key=p['prices'][t].get)
    fav=best*4
    def calculate(order,weighted):
        sample=audit(p,r,order,0)
        estimate=sample['lower'] if weighted else sample['observed']
        return audit(p,r,order,estimate)
    return dict(preferred=calculate(fav,False),circuit=calculate(GATES,False),weighted=calculate(GATES,True))


def visit(p,r,choice):
    q=p['transfer']
    y=choice[-1]['pct']
    true=sum(q['sizes'][g]*q['rates'][g] for g in GATES)/100
    gates=choice[0]['route']
    big=max(GATES,key=q['sizes'].get)
    return dict(gates=gates,big=big,visit=big in gates,forecast=y,truth=true,error=abs(y-true),
                net=sum(q['fees'][g] for g in gates)-abs(y-true))


def summary(rows):
    n=len(rows)
    def mean(v):
        return round(sum(v)/n,3)
    return dict(n=n,late=sum(x['late'] for x in rows),sampled=sum(x['ever'] for x in rows),
                switches=sum(x['switch'] for x in rows),accurate=sum(x['end']['error']<=10 for x in rows),
                mae=mean(x['end']['error'] for x in rows),net=mean(x['end']['net'] for x in rows),
                cash=mean(x['end']['revenue'] for x in rows),
                sample_error=mean(abs(x['end']['observed']-x['end']['target']) for x in rows))
