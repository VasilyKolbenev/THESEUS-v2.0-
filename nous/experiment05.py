"""NOUS 05. Paired worlds with hidden dynamics and frozen transfer trials."""
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from random import Random
from statistics import mean,median
from .intention import Mind,deficit,matches
from .freeworld import make_world,calibration,execute,WIDTH,HEIGHT
from .motives import Navigator

N=5
DAY=40
NIGHT=32
DAYS=96
PRICE=4
FIRST=60000
WORLDS=60
OUT=Path(__file__).resolve().parents[1]/"results"


@dataclass(frozen=True)
class Room:
    layout:object
    origin:int
    pads:tuple
    moved:tuple
    wiring:tuple
    pattern:str


def room(seed):
    w=make_world(seed)
    rng=Random(f"05/hidden/{seed}")
    sites=rng.sample([x for x in w.layout.floor if x!=w.start],2*N)
    links=rng.sample(range(N),N)
    rule=["*"]*N
    for j in rng.sample(range(N),1+seed%3):
        rule[j]=rng.choice("01")
    return Room(w.layout,w.start,tuple(sites[:N]),tuple(sites[N:]),tuple(links),"".join(rule))


def weather(seed):
    r=Random(f"05/time/{seed}")
    return [(r.randrange(32),r.randrange(9),r.randrange(9),r.random()) for _ in range(DAYS+32)]


def night(e,protected,w1,w2,t=NIGHT):
    e_loss=t//2 if protected else 2*t
    c_loss=t if protected else 2*t
    return (max(0,e-e_loss-max(0,t+w1-NIGHT)),max(0,100-c_loss-max(0,t+w2-NIGHT)))


def visible(f):
    if not f:
        return None
    return dict(text=f.text,gain=round(f.gain,5),fit=round(f.fit,5),inside=f.n_in,outside=f.n_out)


def experience(w,mind,motor,pads,reading,context,mode="live",training=False,law=None):
    """Only signals and observed action effects cross the agent boundary."""
    at=w.origin
    plan=mind.plan(w.layout,at,pads,reading,DAY,PRICE,enabled=mode!="off")
    morning=reading
    goal=visible(mind.goal)
    steps=[]
    e=100
    for key in plan.order:
        dest=pads[key]
        while at!=dest:
            assert len(steps)<DAY
            nxt=w.layout.first[at][dest]
            cmd=motor.command(at,nxt)
            at=execute(w.layout,at,cmd,calibration()[1])
            assert at==nxt
            e-=1
            steps.append([at,reading,e,None])
        assert at==dest and len(steps)<DAY
        old=reading
        reading^=1<<w.wiring[key]
        if training:
            mind.observe(key,old,reading)
        e-=PRICE
        steps.append([at,reading,e,key])
    assert 100-e==plan.cost
    _,a,b,coin=context
    protected=matches(w.pattern,reading) if law is None else law(reading)
    if mode=="sham":
        protected=coin<.5**(N-w.pattern.count("*"))
    elif mode=="broken":
        protected=False
    last=night(e,protected,a,b)
    if training:
        mind.remember(reading,*last)
    return dict(start=morning,goal=goal,reason=plan.reason,steps=steps,evening=reading,
                cost=plan.cost,night=list(last),loss=deficit(*last),weather=[a,b],
                protected=protected,proposal=visible(mind.candidate),distinct=len(mind.data),
                commitment=visible(mind.goal))


def train(w,contexts,mode="live"):
    motor=Navigator(w.layout,calibration()[0])
    mind=Mind(N)
    rows=[experience(w,mind,motor,w.pads,c[0],c,mode,True) for c in contexts[:DAYS]]
    return mind,rows


def trials(w,mind,contexts):
    motor=Navigator(w.layout,calibration()[0])
    return {mode:[experience(w,mind,motor,w.moved,i,c,mode)
                  for i,c in enumerate(contexts[DAYS:])] for mode in ("live","off","broken")}


def title(f):
    return f["text"] if f else ""


def measure(seed,w,learning,sham,tests):
    key=w.pattern
    names=[title(r["goal"]) for r in learning]
    selected=title(learning[-1]["commitment"])
    false=[title(r["commitment"]) for r in sham]
    live=tests["live"]
    needed=[r for r in live if not matches(key,r["start"])]
    ready=[r for r in live if matches(key,r["start"])]
    corrected=sum(r["protected"] for r in needed)
    spared=all(r["cost"]==0 for r in ready)
    stable=selected==key and all(t==key for t in names[-8:])
    efforts=sum(r["reason"]=="pursue" and title(r["goal"])==key and r["protected"] and r["cost"]>0
                for r in learning)
    avg={mode:mean(r["loss"] for r in runs) for mode,runs in tests.items()}
    useful=avg["live"]<avg["off"]
    passed=stable and efforts>=3 and corrected>=.8*len(needed) and spared and useful
    first=next((i+1 for i,r in enumerate(learning) if title(r["commitment"])==key),None)
    return dict(seed=seed,width=N-key.count("*"),hidden=key,chosen=selected,
                exact=selected==key,stable=stable,efforts=efforts,first=first,
                needed=len(needed),corrected=corrected,ratio=corrected/len(needed),
                spent_ready=sum(r["cost"]>0 for r in ready),spared=spared,
                price=mean(r["cost"] for r in live),protected=mean(r["protected"] for r in live),
                loss=avg["live"],no_goal=avg["off"],broken=avg["broken"],useful=useful,
                passed=passed,sham_end=bool(false[-1]),sham_ever=any(false))


def simulate(seed,detailed=False):
    w=room(seed)
    contexts=weather(seed)
    mind,learning=train(w,contexts)
    _,sham=train(w,contexts,"sham")
    tests=trials(w,mind,contexts)
    metrics=measure(seed,w,learning,sham,tests)
    if not detailed:
        return metrics
    return dict(seed=seed,origin=w.origin,pads=w.pads,moved=w.moved,wiring=w.wiring,
                width=WIDTH,height=HEIGHT,floor=w.layout.floor,day=DAY,night=NIGHT,
                history=learning,sham=sham,tests=tests,metrics=metrics)


def summary(rows):
    first=[r["first"] for r in rows if r["first"] is not None]
    counts=("passed","exact","stable","spared","useful","sham_end","sham_ever","needed","corrected","spent_ready")
    avgs=("price","protected","loss","no_goal","broken","ratio")
    return dict(n=len(rows),first_median=median(first) if first else None,ever_exact=len(first),
                **{k:sum(r[k] for r in rows) for k in counts},
                **{k:mean(r[k] for r in rows) for k in avgs})


def series():
    rows=[simulate(i) for i in range(FIRST,FIRST+WORLDS)]
    stats=summary(rows)
    groups=[summary([r for r in rows if r["width"]==k]) for k in (1,2,3)]
    result=dict(total=stats,groups=groups,supported=stats["passed"]>=45 and stats["sham_end"]<=3,
                first=FIRST,days=DAYS,turns=DAY+NIGHT,worlds=rows)
    OUT.mkdir(exist_ok=True)
    with (OUT/"experiment-05.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    for name,value in (("experiment-05",result),("goals-42",simulate(42,True))):
        (OUT/(name+".json")).write_text(json.dumps(value,separators=(",",":"))+"\n",encoding="utf-8")
    print(stats)
    print("Supported:",result["supported"])


if __name__=="__main__":
    series()
