"""NOUS 06. Anonymous action selection and paired evaluation in the lab of 05."""
import csv
import json
from random import Random
from copy import deepcopy
from dataclasses import asdict
from statistics import mean,median
from .experiment05 import (DAY,PRICE,OUT,room,weather,train,experience,
                           Navigator,calibration,matches)
from .doubt import learn,options,leading,posterior,drift,probe,BONUS,models

FIRST=62000
COUNT=60
LENGTH=160
POLICIES=("active","greedy","forced","legacy")
CASES=("normal","free","partial","reverse")


class Executor:
    """Pass the already locked plan through the exact movement code from 05."""
    goal=candidate=None
    data=()

    def __init__(self,plan):
        self.decision=plan

    def plan(self,*args,**kwargs):
        return self.decision


def setup(seed):
    w=room(seed)
    old,history=train(w,weather(seed))
    records=[(r["evening"],r["cost"],*r["night"]) for r in history]
    knowledge=learn(records,options(w.layout,w.origin,w.pads,old.links,DAY,PRICE))
    rng=Random(f"06/change/{seed}")
    change=rng.randint(25,64)
    rules=dict(normal=w.pattern,free="*****")
    important=[i for i,d in enumerate(w.pattern) if d!="*"]
    if len(important)>1:
        j=rng.choice(important)
        rules["partial"]=w.pattern[:j]+"*"+w.pattern[j+1:]
    rules["reverse"]=w.pattern.translate(str.maketrans("01","10"))
    rn=Random(f"06/weather/{seed}")
    schedule=[(rn.randrange(32),rn.randrange(9),rn.randrange(9),rn.random()) for _ in range(LENGTH)]
    return w,old,knowledge,change,rules,schedule


def branch(env,case,policy,detail=False,*,beta=BONUS):
    w,old,k,change,rules,schedule=env
    if case not in rules or policy not in POLICIES:
        raise ValueError("unavailable comparison")
    revised=rules[case]
    legacy=deepcopy(old) if policy=="legacy" else None
    motor=Navigator(w.layout,calibration()[0])
    weights=k.belief
    days=[]
    hits=[]
    first_answer=None
    first_split=None
    for t,context in enumerate(schedule,1):
        x=context[0]
        if legacy:
            selected=legacy
            typical=None
            deliberate=forced=False
            prior=title_from_mind(legacy)
        else:
            before=drift(weights)
            prior=leading(before)
            typical,decision=k.choose(before,x,beta if policy=="active" else 0)
            forced=policy=="forced" and t%4==0
            if forced:
                decision=empty_route(k,before,x)
            deliberate=policy=="active" and probe(typical,decision)
            selected=Executor(decision.plan())
        # Only now does the evaluator expose the action to the world's current law.
        law=w.pattern if t<change else revised
        actual=experience(w,selected,motor,w.pads,x,context,training=bool(legacy),
                          law=lambda v:matches(law,v))
        end=actual["evening"]
        if legacy:
            after=title_from_mind(legacy)
        else:
            assert end==decision.end
            weights=posterior(before,end,actual["night"][1]>k.cut)
            after=leading(weights)
        different=matches(w.pattern,end)!=matches(revised,end) and t>=change
        if different and first_split is None:
            first_split=t
        diagnostic=bool(deliberate and typical.cost and different)
        if diagnostic:
            hits.append(t)
        if t>=change and first_answer is None and after[0]==revised:
            first_answer=t
        row=dict(t=t,x=x,end=end,plan=tuple(r[3] for r in actual["steps"] if r[3] is not None),
                 cost=actual["cost"],protected=actual["protected"],night=actual["night"],
                 loss=actual["loss"],probe=deliberate,forced=forced,different=different,
                 diagnostic=diagnostic,prior=prior,after=after)
        if detail:
            row.update(steps=actual["steps"],weather=actual["weather"])
            if not legacy:
                row.update(plain=asdict(typical),choice=asdict(decision),
                           alternatives=models(before),updated=models(weights))
        days.append(row)

    post=days[change-1:]
    last=post[-1]["after"][0]
    held=[]
    for x in range(32):
        if legacy:
            plan=legacy.plan(w.layout,w.origin,w.pads,x,DAY,PRICE)
            end=x
            for key in plan.order:
                end^=1<<w.wiring[key]
            cost=plan.cost
        else:
            decision=k.choose(weights,x,0)[0]
            end,cost=decision.end,decision.cost
        held.append((cost, matches(revised,end)))
    report=dict(law=revised,final=last,exact=last==revised,
                tested=bool(hits),test_day=hits[0] if hits else None,
                split=first_split,recognized=first_answer,held_safe=sum(p for c,p in held),
                held_moves=sum(c>0 for c,p in held),
                probes=sum(d["probe"] for d in post),
                partial_tests=sum(d["probe"] and d["cost"]>0 for d in post),
                passive_tests=sum(d["probe"] and d["cost"]==0 for d in post),
                price=mean(d["cost"] for d in post),loss=mean(d["loss"] for d in post),
                safe=mean(d["protected"] for d in post),
                final_price=mean(d["cost"] for d in post[-24:]),
                final_safe=mean(d["protected"] for d in post[-24:]))
    return report,days


def title_from_mind(mind):
    return (mind.goal.text if mind.goal else "unset"),None


def empty_route(k,weights,x):
    from .doubt import Choice, SUPPORT,ERROR,FLOOR,entropy
    p=sum(map(weights.__getitem__,SUPPORT[x]))
    low,high=k.losses[0]
    info=max(0.,entropy(ERROR+(1-2*ERROR)*min(1.,p))-FLOOR)
    return Choice(0,(),0,x,p,low+(high-low)*p,info)


def presentation(seed,case,policy):
    env=setup(seed)
    if not isinstance(case,str) or not isinstance(policy,str):
        raise ValueError()
    w,old,k,change,rules,_=env
    r,h=branch(env,case,policy,True)
    return dict(seed=seed,case=case,policy=policy,change=change,initial=w.pattern,
                old=title_from_mind(old)[0],cases=list(rules),pads=w.pads,wiring=w.wiring,
                beta=BONUS,cut=k.cut,metrics=r,history=h)


def experiment(seed):
    env=setup(seed)
    rows=[]
    for policy in POLICIES:
        base=None
        for case in env[4]:
            report,days=branch(env,case,policy)
            if case=="normal":
                base=days
            else:
                for a,b in zip(base,days):
                    for key in ("x","end","plan","prior","probe"):
                        if a[key]!=b[key]:
                            raise AssertionError("policy observed future world")
                    if b["different"]:
                        break
                    if a!=b:
                        raise AssertionError("unobserved change affected history")
            rows.append(dict(seed=seed,case=case,policy=policy,change=env[3],**report))
    return rows


def summary(rows):
    results={}
    for policy in POLICIES:
        groups={}
        for case in CASES:
            pick=[r for r in rows if r["policy"]==policy and r["case"]==case]
            wait=[r["test_day"]-r["change"]+1 for r in pick if r["tested"]]
            groups[case]=dict(n=len(pick),median_probe=median(wait) if wait else None,
                **{name:sum(r[name] for r in pick) for name in
                   ("exact","tested","probes","partial_tests","passive_tests")},
                **{name:mean(r[name] for r in pick) for name in
                   ("price","safe","loss","final_price","final_safe","held_safe","held_moves")})
        results[policy]=groups
    pairs=[]
    for r in rows:
        if r["policy"]!="active" or r["case"]!="normal":
            continue
        f=next(a for a in rows if a["seed"]==r["seed"] and a["case"]=="free" and a["policy"]=="active")
        pairs.append(dict(seed=r["seed"],free=f["exact"] and f["held_moves"]==0,
                          diagnostic=f["tested"],normal=r["exact"] and r["held_safe"]>=31,
                          safe=r["safe"]>=.90))
    passed=sum(all(v for k,v in pair.items() if k!="seed") for pair in pairs)
    gap=results["active"]["free"]["exact"]-results["greedy"]["free"]["exact"]
    return dict(groups=results,pairs=pairs,passed=passed,gap=gap,
                supported=len(pairs)==60 and passed>=42 and gap>=15)


def series():
    data=[]
    for seed in range(FIRST,FIRST+COUNT):
        data.extend(experiment(seed))
    result=summary(data)
    with (OUT/"experiment-06.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=data[0],delimiter=";")
        writer.writeheader()
        writer.writerows(data)
    for name,value in (("experiment-06",result),("doubt-42",presentation(42,"free","active"))):
        (OUT/(name+".json")).write_text(json.dumps(value,separators=(",",":"))+"\n",encoding="utf-8")
    print(result["passed"],result["gap"],result["supported"])
    for mode,cases in result["groups"].items():
        print(mode,[(name,r["exact"],round(r["safe"],3)) for name,r in cases.items()])


if __name__=="__main__":
    series()
