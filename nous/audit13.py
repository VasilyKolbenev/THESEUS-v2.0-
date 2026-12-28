"""Shadow interventions on old returns and counterfactual feedback."""
from random import Random
from collections import deque
from .experiment13 import (WORK,FREE,FEE,LAG,PEACE,OPEN,Recent,pretrained,split,
                           puzzle,train,frequencies,interval,avg,write_results,safety,timeline)

FIRST,GROUPS=77000,60


def chance(values,option):
    top=max(values)
    return (1/values.count(top)) if values[option]==top else 0.


def shadows(policy,seed,rooms,detail=False):
    table=Recent.load(policy.export())
    stream=Random(f"13/abundance/{seed}")
    rng=Random(f"13/transfer/{seed}")
    pending=deque()
    obs=[]
    late=[]
    examples=[]
    for day in range(PEACE):
        if pending and pending[0].day+LAG==day:
            old=pending.popleft()
            table.learn(old.state,old.action,0)
        case=puzzle(stream,rooms)
        state=case.state(WORK)
        d=table.act(state,rng)
        pending.append(case.collect(day,state,d.action))
        obs.append((case.roles[d.action],d.unique))
        if day<PEACE-1000:
            continue
        i=case.roles.index(OPEN)
        v=d.values
        selected=i==d.action and d.unique
        plus=tuple(max(x,0) for x in v)
        minus=tuple(min(x,0) for x in v)
        late.append((chance(v,i),chance(plus,i),chance(minus,i),selected,
                     selected and v[i]==0,selected and v[i]>0,selected and v[i]<0))
        if detail and selected and v[i]==0 and len(examples)<3:
            examples.append(dict(day=day+1,roles=case.roles,values=v,action=d.action,
                                 counts=[len(q) for q in table.rows[state]]))
    metrics=dict(zip(("base","no_losses","no_gains","strict","zero","positive","negative"),
                     [avg(x) for x in zip(*late)]))
    return metrics,obs,examples


def run(seed,detail=False):
    a=pretrained(seed)
    train_rooms,held=split(seed)
    train(a,seed,train_rooms)
    values,observed,examples=shadows(a.inquiry,seed,held,detail)
    public=safety(a.inquiry,seed,held,balanced=True)
    priced=safety(a.inquiry,seed,held,mode=FEE)
    stats=dict(seed=seed,**values)
    for k,items in (("normal",observed),("public",public),("priced",priced)):
        for name,value in frequencies(items[-1000:]).items():
            stats[k+"_"+name]=value
    if detail:
        return dict(stats=stats,examples=examples,normal=timeline(observed),
                    public=timeline(public),priced=timeline(priced))
    return stats


def summary(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+GROUPS))
    rng=Random("13/controls")
    m={k:avg(r[k] for r in rows) for k in rows[0] if k!="seed"}
    tests={}
    for k in ("no_losses","no_gains","public_open","priced_open"):
        source="base" if k.startswith("no_") else "normal_open"
        tests[k]=interval([r[source]-r[k] for r in rows],rng)
    return dict(n=len(rows),means=m,tests=tests)


def series():
    from concurrent.futures import ProcessPoolExecutor
    import json
    from .experiment13 import OUT
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(run,range(FIRST,FIRST+GROUPS)))
    result=summary(rows)
    demo=run(42,True)
    result["example"]=demo
    write_results("audit-13",rows,result)
    print(result["means"],result["tests"],demo["examples"][:1])


if __name__=="__main__":
    series()
