"""NOUS 07. Paired, prospective evaluation of a model of one's own future choices."""
import csv
import json
from dataclasses import dataclass,asdict
from random import Random
from statistics import mean
from .experiment05 import OUT,night,experience,Navigator,calibration
from .experiment06 import setup,Executor
from .doubt import PRIOR,matches,posterior,leading
from .foresight import Topic,outlook,plan_day

FIRST=64000
COUNT=80
RATES=(.02,.04,.06,.08,.30,.45,.80,.90)
POLICIES=("today","idle","own","pooled","swapped","present","notes","lessons","random")
BELIEFS=("own","pooled","swapped","present")


@dataclass(frozen=True)
class Case:
    topic:Topic
    rule:str


def make_cases(seed):
    rng=Random(f"07/topics/{seed}")
    sizes=[5,8,14,20]*2
    rng.shuffle(sizes)
    cases=[]
    for s in sizes:
        laws=["*"]*5
        for bit in rng.sample(range(5),rng.randint(1,3)):
            laws[bit]=rng.choice("01")
        rule="".join(laws)
        order=rng.sample(range(32),32)
        seen=tuple((x,night(100,matches(rule,x),0,rng.randrange(9))[1]) for x in order[:s])
        cases.append(Case(Topic(seen,tuple(order[-8:])),rule))
    return tuple(cases)


def profiles(seed):
    order=Random(f"07/traits/{seed}").sample(range(8),8)
    rates=[tuple(RATES[i] for i in order),tuple(RATES[7-i] for i in order)]
    rng=Random(f"07/past/{seed}")
    logs=[tuple(tuple(rng.random()<p for _ in range(48)) for p in person)
          for person in rates]
    return rates,logs


def random_plan(seed):
    rng=Random(f"07/benchmark/{seed}")
    actions=["none"]*8
    for i in rng.sample(range(8),2):
        actions[i]=rng.choice(("note","lesson"))
    return tuple(actions)


def predict(k,topics,logs,random_actions):
    views=tuple(outlook(k,t) for t in topics)
    locked=tuple(plan_day(views,logs[i],logs[1-i],random_actions) for i in (0,1))
    return views,locked


def exam(w,k,motor,rule,readings,weights,contexts):
    # This function gets neither a forecast nor which preparation was used.
    outcomes=[]
    for x,context in zip(readings,contexts):
        choice=k.choose(weights,x,0)[0]
        result=experience(w,Executor(choice.plan()),motor,w.pads,x,context,
                          law=lambda end:matches(rule,end))
        assert result["evening"]==choice.end
        outcomes.append(dict(mask=choice.mask,keys=choice.order,cost=choice.cost,
                             missed=not result["protected"],loss=result["loss"]))
    return outcomes


def evaluate_cases(seed,w,k,cases,views,rates):
    # Called only after both individuals' forecasts and all policies are locked.
    rng=Random(f"07/future/{seed}")
    motor=Navigator(w.layout,calibration()[0])
    exams=[]
    for i,(problem,view) in enumerate(zip(cases,views)):
        u=rng.random()
        missed=tuple(u<person[i] for person in rates)
        response=night(100,matches(problem.rule,view.question),0,rng.randrange(9))[1]
        updated=posterior(view.belief,view.question,response>k.cut)
        climates=tuple((x,rng.randrange(9),rng.randrange(9),0.) for x in problem.topic.mornings)
        # Counterfactual copies. No information passes between branches.
        samples={name:exam(w,k,motor,problem.rule,problem.topic.mornings,weights,climates)
                 for name,weights in (("current",view.belief),("lost",PRIOR),("studied",updated))}
        exams.append(dict(erased=missed,response=response,updated=leading(updated),**samples))
    return exams


def version(action,forgot,now=False):
    if now or action=="note":
        return "current"
    if forgot:
        return "lost"
    return "studied" if action=="lesson" else "current"


def difference(before,after):
    return sum(a["missed"] and not b["missed"] for a,b in zip(before,after))


def brier(probs,actual):
    return mean((v-y)**2 for v,y in zip(probs,actual,strict=True))


def person_result(seed,person,forecast,plans,exams):
    actual={name:[result for i,action in enumerate(plans[name])
                  for result in exams[i][version(action,exams[i]["erased"][person],name=="today")]]
            for name in POLICIES}
    idle,own,today=actual["idle"],actual["own"],actual["today"]
    err=[v["missed"] for v in idle]
    moved=[a["mask"]!=b["mask"] for a,b in zip(idle,today)]
    row=dict(seed=seed,person="AB"[person],forgot=sum(z["erased"][person] for z in exams),
             notes=plans["own"].count("note"),lessons=plans["own"].count("lesson"),
             prevented=difference(idle,own),introduced=difference(own,idle),
             learned=difference(today,own),regressed=difference(own,today),
             changed=sum(moved))
    for name in POLICIES:
        row[name+"_errors"]=sum(v["missed"] for v in actual[name])
        row[name+"_loss"]=mean(v["loss"] for v in actual[name])
    for name in BELIEFS:
        row[name+"_brier"]=brier((x for e in forecast[name] for x in e["errors"]),err)
        row[name+"_shift"]=brier((x for e in forecast[name] for x in e["changes"]),moved)
    order=sorted(range(8),key=lambda i:forecast["own"][i]["base"])
    for key,ids in (("bottom",order[:2]),("top",order[-2:])):
        row[key]=sum(sum(err[i*8:i*8+8]) for i in ids)
    row["predicted"]=sum(e["base"] for e in forecast["own"])/8
    row["expected_gain"]=sum(forecast["own"][i][action+"_gain"]
                             for i,action in enumerate(plans["own"]) if action!="none")/8
    return row


def simulate(seed,detailed=False):
    w,_,k,_,_,_=setup(seed)
    cases=make_cases(seed)
    rates,logs=profiles(seed)
    views,locked=predict(k,tuple(c.topic for c in cases),logs,random_plan(seed))
    exams=evaluate_cases(seed,w,k,cases,views,rates)
    rows=[person_result(seed,i,f,p,exams) for i,(f,p) in enumerate(locked)]
    if not detailed:
        return rows
    return dict(seed=seed,metrics=rows,policy=POLICIES,cut=k.cut,wiring=w.wiring,
                students=[dict(history=logs[i],forecast=f,plans=p) for i,(f,p) in enumerate(locked)],
                topics=[dict(inputs=case.topic.mornings,examples=case.topic.seen,law=case.rule,
                             leading=leading(view.belief),question=view.question,
                             chance=view.answer_chance,possibilities=[asdict(v) for v in view.futures],
                             **exams[i]) for i,(case,view) in enumerate(zip(cases,views))])


def intervals(rows,comparisons,draws=5000):
    # Resample entire maps, keeping both people and their paired alternatives.
    pairs=[rows[i:i+2] for i in range(0,len(rows),2)]
    assert all(a["seed"]==b["seed"] for a,b in pairs)
    rng=Random("07/bootstrap")
    samples=[rng.choices(range(len(pairs)),k=len(pairs)) for _ in range(draws)]
    result={}
    for key,baseline,new,scale in comparisons:
        values=[sum((r[baseline]-r[new])*scale for r in pair)/2 for pair in pairs]
        replicates=sorted(sum(map(values.__getitem__,ids))/len(pairs) for ids in samples)
        result[key]=[mean(values),replicates[int(draws*.025)],replicates[int(draws*.975)-1]]
    return result


def summarize(rows):
    avg=lambda k:mean(r[k] for r in rows)
    total=lambda k:sum(r[k] for r in rows)
    policies={name:dict(errors=total(name+"_errors"),rate=avg(name+"_errors")/64,
                        loss=avg(name+"_loss")) for name in POLICIES}
    forecasts={name:dict(error=avg(name+"_brier"),shift=avg(name+"_shift")) for name in BELIEFS}
    ci=intervals(rows,[(name,name+"_errors","own_errors",100/64)
                       for name in POLICIES if name!="own"]+
                 [(name+metric,name+metric,"own"+metric,1.)
                  for metric in ("_brier","_shift") for name in ("pooled","swapped")])
    criteria=dict(personal=all(ci[n+s][0]>0 for n in ("pooled","swapped") for s in ("_brier","_shift")),
                  preparation=ci["idle"][0]>=5 and min(ci[k][0] for k in ("pooled","swapped"))>0,
                  above_today=ci["today"][0]>0)
    return dict(maps=len(rows)//2,people=len(rows),outcomes=len(rows)*64,policies=policies,
                forecasts=forecasts,criteria=criteria,intervals=ci,
                predicted=avg("predicted"),expected_gain=avg("expected_gain"),
                top=avg("top")/16,bottom=avg("bottom")/16,
                **{name:total(name) for name in
                   ("prevented","introduced","learned","regressed","notes","lessons","changed","forgot")})


def export(rows,stem):
    with (OUT/(stem+".csv")).open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    stats=summarize(rows)
    (OUT/(stem+".json")).write_text(json.dumps(stats,separators=(",",":"))+"\n",encoding="utf-8")
    print(stats["criteria"])
    print({k:round(p["rate"],4) for k,p in stats["policies"].items()})
    return stats


def series():
    data=[r for i in range(FIRST,FIRST+COUNT) for r in simulate(i)]
    export(data,"experiment-07")
    (OUT/"future-42.json").write_text(json.dumps(simulate(42,True),separators=(",",":"))+"\n",
                                      encoding="utf-8")


if __name__=="__main__":
    series()
