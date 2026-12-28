"""NOUS 09. Simulator and independent observer. Never shared with the agent."""
from functools import lru_cache
import csv,json
from random import Random
from statistics import mean
from .core2 import Nous2,FEATURES,PORTS,POLICIES
from .intention import matches,deficit
from .experiment05 import OUT,night

LAWS=("stream","body","site","null")
MODES=("full","ablated","serial","place","pooled","recent")
END=(32,96,160,224,248,280,312,344,408)
FIRST=68000
N=60


def check(seed,law,policy):
    if (type(seed) is not int or not 0<=seed<=999999 or
        law not in LAWS or policy not in POLICIES):
        raise ValueError("invalid input")


@lru_cache(maxsize=2)
def world(seed):
    r=Random(f"09/world/{seed}")
    bodies=r.sample(PORTS,3)
    tags=r.sample(PORTS,3)
    wire=r.sample(PORTS,3)
    side=r.choices([-1,1],k=3)
    bits=list("****")
    for j in r.sample(range(4),2):
        bits[j]=r.choice("01")
    rule="".join(bits)
    settings=r.sample(range(16),16)+r.sample(range(16),16)
    tape=[]
    for d in range(1,409):
        phase=next(i for i,t in enumerate(END) if d<=t)
        who=(0,0,1,1,2,None,0,0,0)[phase]
        target=bodies[who] if who is not None else None
        rotation=(0,0,0,1,2,2,2,2,2)[phase]
        sites=[tags[(bodies.index(i)+rotation)%3] for i in PORTS]
        linked=[] if target is None else [target]
        echo=None
        if phase==7:
            echo=bodies[2]
            linked=sorted([target,echo])
        moves=[(tuple(r.choices([-1,1],k=3)),tuple(-1 if r.random()<.1 else 1 for _ in PORTS))
               for _ in range(6)]
        setting=settings[d-1] if d<=32 else r.randrange(16)
        coins=[[r.random() for _ in PORTS] for _ in PORTS]
        noise=[(r.randrange(9),r.randrange(9)) for _ in PORTS]
        tape.append((phase,sites,linked,target,echo,moves,setting,coins,noise))
    return bodies,tags,wire,side,rule,tape


def trial(seed,law="stream",policy="active",detail=False,resume=None,until=408):
    check(seed,law,policy)
    b,t,wire,sign,rule,tape=world(seed)
    agent=Nous2.restore(resume) if resume is not None else Nous2(policy)
    if agent.policy!=policy: raise ValueError("wrong policy")
    test={k:[] for k in (MODES if policy=="active" else ("full",))}
    rows=[]
    for d in range(len(agent.journal)+1,until+1):
        phase,sites,truth,target,echo,moves,setting,coins,noise=tape[d-1]
        agent.begin(sites,setting,d>32)
        for cues,slip in moves:
            cmd=agent.command(cues)
            motion=[slip[i]*sign[i]*(cmd if i==target else cues)[wire[i]] for i in PORTS]
            if echo is not None: motion[echo]=motion[target]
            agent.perceive(motion)
        plan=agent.plan()
        links=agent.linked
        weights=agent.models.weights()
        def fails(i,s):
            if phase==8: high=i==b[1]
            elif law=="stream": high=i==target
            elif law=="body": high=i==b[0]
            elif law=="site": high=s==t[0]
            else: return int(coins[i][s]<.32)
            return int(coins[i][s]<(.8 if high else .08))
        y=[fails(i,s) for i,s in enumerate(sites)]
        def score(choice):
            safe=matches(rule,choice["setting"])
            levels=[]
            for i,s in enumerate(sites):
                failed=y[i] if d>32 else 0
                if i==choice["port"]:
                    failed=0 if choice["action"]=="note" else fails(i,choice["dest"])
                levels.append(night(100-choice["cost"],safe and not failed,*noise[i]))
            loss=sum(deficit(*x) for x in levels)/3
            gauges=[sum(x[k] for x in levels)/3 for k in (0,1)]
            err=sum((p-v)**2 for p,v in zip(choice["p"],y))/3
            return err,loss,gauges
        err,loss,gauges=score(plan)
        if phase==4:
            for k,log in test.items():
                values=(err,loss) if k=="full" else score(agent.plan(k))[:2]
                log.append(values)
        row=dict(d=d,phase=phase,correct=int(links==truth),weight=weights[-1],
                 probes=agent.paid,err=err,loss=loss,goal=bool(agent.purpose.goal),
                 prepared=matches(rule,plan["setting"]),choice=plan["action"])
        if detail:
            row.update(sites=sites,truth=truth,links=links,confidence=[r.p for r in agent.last],
                       forecast=plan["p"],weights=weights,top=FEATURES[weights.index(max(weights))],
                       action=plan,objective=agent.purpose.goal.text if agent.purpose.goal else None,
                       observed=agent.models.records,temps=agent.temps,outcomes=y if d>32 else None,
                       target=target,echo=echo,original=setting)
        rows.append(row)
        agent.sleep(None if phase in (0,4) else y,
                    None if phase==4 else gauges)
    return rows,test,agent


def summary(seed,law,policy):
    rows,test,agent=trial(seed,law,policy)
    stats=dict(seed=seed,law=law,policy=policy,weight=rows[223]["weight"],
               positive=int(rows[223]["weight"]>.8),after=rows[-1]["weight"],
               probes=sum(r["probes"] for r in rows),goal=rows[32]["goal"]*1,
               ready=mean(int(r["prepared"]) for r in rows[32:]),
               note=sum(r["choice"]=="note" for r in rows[224:248]),
               move=sum(r["choice"]=="move" for r in rows[224:248]),
               wait=sum(r["choice"]=="wait" for r in rows[224:248]))
    for j,last in enumerate(END):
        start=0 if j==0 else END[j-1]
        stats["hit"+str(j)]=mean(r["correct"] for r in rows[last-12:last])
        stats["first"+str(j)]=next((i+1 for i in range(start,last-2)
                                  if all(r["correct"] for r in rows[i:i+3])),None)
    for k,log in test.items():
        stats[k+"_brier"]=mean(x for x,_ in log)
        stats[k+"_loss"]=mean(x for _,x in log)
    return stats


def demo(seed=42,law="stream",policy="active"):
    rows,_,a=trial(seed,law,policy,True)
    return dict(seed=seed,law=law,policy=policy,rows=rows,
                features=FEATURES,rule=world(seed)[4],end=END,log=a.journal)


def cohort(seed):
    return [summary(seed,law,policy) for law in LAWS for policy in POLICIES[:3]]

def summarize(data):
    rng=Random("09/bootstrap")
    draws=[rng.choices(range(N),k=N) for _ in range(5000)]
    def ci(xs):
        bs=sorted(sum(map(xs.__getitem__,idx))/N for idx in draws)
        return [mean(xs),bs[125],bs[-126]]
    result={}
    for law in LAWS:
        groups=[[v for v in data if v["law"]==law and v["policy"]==p] for p in POLICIES[:3]]
        active,passive,queue=groups
        assert all([x["seed"] for x in g]==list(range(FIRST,FIRST+N)) for g in groups)
        vals={k:mean(r[k] for r in active) for k in active[0] if k not in ("law","seed","policy") and not k.startswith("first")}
        for name,g in zip(("passive","round"),(passive,queue)):
            for metric in ("loss","brier"): vals[name+"_"+metric]=mean(r["full_"+metric] for r in g)
            vals[name+"_probes"]=mean(r["probes"] for r in g)
            vals[name+"_hit4"]=mean(r["hit4"] for r in g)
        best=min(MODES[2:],key=lambda k:vals[k+"_brier"])
        tests={name:ci([v[key+"_brier"]-u["full_brier"] for u,v in zip(active,other)])
               for name,key,other in (("ablated","ablated",active),("best",best,active),
                                      ("passive","full",passive),("round","full",queue))}
        result[law]=dict(means=vals,best=best,tests=tests)
    main=result["stream"]
    flags=dict(localize=all(main["means"]["hit"+str(i)]>=.85 for i in (1,2,3,4)),
               reconnect=all(main["means"]["hit"+str(i)]>=.85 for i in (5,6)),
               forecast=all(m>=.02 and lo>0 for k,(m,lo,hi) in main["tests"].items() if k!="round"),
               specific=main["means"]["positive"]>=.8 and
                        all(result[k]["means"]["positive"]<=.10 for k in LAWS[1:]))
    return dict(n=N,laws=result,criteria=flags,passed=all(flags.values()))


def series():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        data=[row for block in pool.map(cohort,range(FIRST,FIRST+N)) for row in block]
    result=summarize(data)
    with (OUT/"experiment-09.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=data[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(data)
    for name,obj in (("experiment-09",result),("nous2-42",demo())):
        (OUT/(name+".json")).write_text(json.dumps(obj,separators=(",",":"),allow_nan=False)+"\n",encoding="utf-8")
    print(result["criteria"],flush=True)


if __name__=="__main__":
    series()
