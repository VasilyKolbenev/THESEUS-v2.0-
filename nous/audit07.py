"""NOUS 07. New maps with an external automatic memory checkpoint."""
import csv
import json
from random import Random
from statistics import mean
from .experiment07 import (setup,make_cases,profiles,random_plan,predict,evaluate_cases,
                           person_result,calibration,Navigator,exam,difference,OUT,night,matches)
from .foresight import success,mix
from .doubt import entropy,ERROR,posterior,leading

FIRST=65000
COUNT=80
METHODS=("fixed","random","information","previous","lookahead")


def candidates(k,topic,view):
    weights=view.belief
    unused=sorted(set(range(32))-set(topic.mornings)-{v for v,_ in topic.seen})
    now=mean(f.now_error for f in view.futures)
    result=[]
    for q in unused:
        chance=ERROR+(1-2*ERROR)*success(weights,q)
        costs=[]
        for high in (False,True):
            update=posterior(weights,q,high)
            costs.append(mean(max(0.,1-k.choose(update,x,0)[0].p) for x in topic.mornings))
        gain=now-mix(costs[0],costs[1],chance)
        result.append(dict(q=q,chance=chance,info=entropy(chance)-entropy(ERROR),
                           gain=gain,if_low=costs[0],if_high=costs[1]))
    return result


def decide(k,topics,views,random_seed):
    options=[candidates(k,t,v) for t,v in zip(topics,views)]
    def pick(values,metric):
        ordered=sorted(range(len(values)),key=lambda i:-values[i][metric])
        return {i:values[i]["q"] for i in ordered[:2] if values[i][metric]>1e-12}
    by_info=[max(menu,key=lambda r:r["info"]) for menu in options]
    by_gain=[max(menu,key=lambda r:r["gain"]) for menu in options]
    rng=Random(random_seed)
    random={i:rng.choice(options[i])["q"] for i in rng.sample(range(8),2)}
    plans=dict(fixed={},random=random,information=pick(by_info,"info"),
               previous=pick(by_info,"gain"),lookahead=pick(by_gain,"gain"))
    return plans,options


def test(seed,detailed=False):
    w,_,k,_,_,_=setup(seed)
    cases=make_cases(seed)
    topics=tuple(c.topic for c in cases)
    rates,logs=profiles(seed)
    views,locked=predict(k,topics,logs,random_plan(seed))
    ordinary=evaluate_cases(seed,w,k,cases,views,rates)
    repeat=[person_result(seed,i,f,p,ordinary) for i,(f,p) in enumerate(locked)]
    plans,options=decide(k,topics,views,f"07/random-lesson/{seed}")
    # Reproduce original zero-forgetting policy, allowing for ties in float arithmetic.
    original=locked[0][1]["present"]
    previous={i:v.question for i,v in enumerate(views) if original[i]=="lesson"}
    plans["previous"]=previous
    motor=Navigator(w.layout,calibration()[0])
    rng=Random(f"07/audit/{seed}")
    completed=[]
    raw={name:[] for name in METHODS}
    for i,(case,v) in enumerate(zip(cases,views)):
        morning=case.topic.mornings
        weather=[(x,rng.randrange(9),rng.randrange(9),0.) for x in morning]
        cache={}
        for name in METHODS:
            q=plans[name].get(i)
            if q not in cache:
                c=None
                weights=v.belief
                if q is not None:
                    # The observation is independent of test weather and method.
                    noise=Random(f"07/gauge/{seed}/{i}/{q}").randrange(9)
                    c=night(100,matches(case.rule,q),0,noise)[1]
                    weights=posterior(weights,q,c>k.cut)
                outcomes=exam(w,k,motor,case.rule,morning,weights,weather)
                cache[q]=dict(response=c,after=leading(weights),scores=outcomes)
            raw[name].extend(cache[q]["scores"])
        if detailed:
            completed.append(dict(inputs=morning,examples=case.topic.seen,leading=leading(v.belief),
                                  law=case.rule,menu=options[i],
                                  results={name:cache[plans[name].get(i)] for name in METHODS}))
    row=dict(seed=seed,repeat_idle=mean(r["idle_errors"] for r in repeat),
             repeat_own=mean(r["own_errors"] for r in repeat),
             repeat_notes=sum(r["notes"] for r in repeat))
    for name in METHODS:
        row[name+"_n"]=len(plans[name])
        row[name+"_errors"]=sum(r["missed"] for r in raw[name])
        row[name+"_loss"]=mean(r["loss"] for r in raw[name])
        row[name+"_fixed"]=difference(raw["fixed"],raw[name])
        row[name+"_harm"]=difference(raw[name],raw["fixed"])
    assert row["fixed_errors"]==repeat[0]["today_errors"]
    if detailed:
        return dict(seed=seed,metrics=row,plans=plans,topics=completed)
    return row


def summarize(rows):
    n=len(rows)
    rates={}
    for m in METHODS:
        rates[m]=dict(rate=mean(r[m+"_errors"] for r in rows)/64,
                      loss=mean(r[m+"_loss"] for r in rows),
                      better=sum(r[m+"_errors"]<r["fixed_errors"] for r in rows),
                      worse=sum(r[m+"_errors"]>r["fixed_errors"] for r in rows),
                      **{k:sum(r[m+"_"+k] for r in rows) for k in ("errors","fixed","harm","n")})
    rng=Random("07/bootstrap/audit")
    samples=[rng.choices(range(n),k=n) for _ in range(5000)]
    intervals={}
    for ref,model in [("fixed","previous")]+[(m,"lookahead") for m in METHODS[:-1]]:
        values=[(r[ref+"_errors"]-r[model+"_errors"])*100/64 for r in rows]
        bs=sorted(sum(map(values.__getitem__,ids))/n for ids in samples)
        intervals[ref+"_"+model]=[mean(values),bs[125],bs[-126]]
    return dict(n=n,methods=rates,intervals=intervals,
                repeat_idle=mean(r["repeat_idle"] for r in rows)/64,
                repeat_own=mean(r["repeat_own"] for r in rows)/64,
                repeat_notes=sum(r["repeat_notes"] for r in rows))


def series():
    data=[test(i) for i in range(FIRST,FIRST+COUNT)]
    stats=summarize(data)
    with (OUT/"audit-07.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=data[0],delimiter=";")
        writer.writeheader()
        writer.writerows(data)
    (OUT/"audit-07.json").write_text(json.dumps(stats,separators=(",",":"))+"\n",encoding="utf-8")
    print(stats["intervals"])
    print({k:(p["rate"],p["fixed"],p["harm"]) for k,p in stats["methods"].items()})


if __name__=="__main__":
    series()
