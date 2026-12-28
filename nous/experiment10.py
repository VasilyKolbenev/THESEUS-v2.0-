"""NOUS 10. Only the simulator and scorer have access to the source key or tape."""
import csv,json
from functools import lru_cache
from statistics import mean
from random import Random
from .experiment05 import OUT,night
from .experiment09 import trial,world
from .intention import matches,deficit
from .workspace import WorkspaceNous,CHANNELS,PORTS,GATES,SLOTS

FIRST=70000
COUNT=60
MODES=SLOTS+GATES[1:]
WINDOW=(240,336)
ROUNDS=400


@lru_cache(maxsize=3)
def tape(seed,null=False):
    rng=Random(f"10/context/{seed}")
    code=rng.sample(CHANNELS,6)
    maps=[rng.sample(PORTS,3) for _ in CHANNELS]
    body,_,wire,side,rule,old=world(seed)
    stream=[]
    for t in range(1,ROUNDS+1):
        if t%2: context=rng.randrange(2)
        else: context^=1
        target=code[(0 if t<=128 else 2 if t<=256 else 4)+context]
        y=rng.randrange(3)
        signals=[]
        for i in CHANNELS:
            noise=rng.randrange(3)
            v=(y+(0 if rng.random()<.9 else rng.choice([1,2])))%3
            x=maps[i][v] if i==target and not null else noise
            signals.append((x,rng.randrange(16)))
        setting=2*rng.randrange(8)+context
        lottery=rng.randrange(6)
        moves=old[t-1][5]
        weather=old[t-1][-1]
        stream.append((t,setting,signals,lottery,moves,weather,y,target))
    return stream


@lru_cache(maxsize=2)
def foundation(seed):
    return WorkspaceNous.continue_from(trial(seed,"null",until=224)[2]).snapshot()


def branch(seed,mode="trained",null=False,detail=False,start=None,stop=400):
    if (type(seed) is not int or not 0<=seed<=999999 or mode not in MODES
        or type(null) is not bool or not 1<=stop<=400):
        raise ValueError("invalid input")
    root=foundation(seed) if start is None else start[0]
    offset=0 if start is None else start[1]
    a=WorkspaceNous.load_snapshot(root)
    body,_,wire,sign,rule,prior=world(seed)
    fixed=body[1]
    sites=prior[223][1]
    data=[]
    for t,setting,signals,lottery,moves,weather,y,target in tape(seed,null)[offset:stop]:
        gate=mode if mode in GATES and 241<=t<=336 else "open"
        strategy=mode if mode in SLOTS else "trained"
        row=dict(t=t,context=setting&1,gate=gate,winner=None,issued=None,
                 error=None,loss=None,protected=0,probes=0,plan=None,act=None,local=None,
                 local_hit=None,hit=0,stored=0,focus=None,first_probe=None)
        if detail:
            row.update(target=None if null else target,y=y,signals=signals,
                       risks=None,scores=None,candidates=None,reading=None,next_focus=None)
        if gate!="pause":
            a.start_cycle(t,sites,setting,gate)
            for cue,slip in moves:
                cmd=a.motor(cue)
                motion=[slip[i]*sign[i]*(cmd if i==fixed else cue)[wire[i]] for i in PORTS]
                a.perceive(motion)
            local,scores,guesses=a.attend(signals,strategy,lottery)
            w=a.workspace
            msg=w.slot
            cue,cmd,_=a.day["observations"][0]
            row.update(local=local,local_hit=int(local==target),probes=a.paid,focus=a.forced,
                       first_probe=next((i for i in PORTS if cue[i]!=cmd[i]),None))
            if msg:
                row.update(winner=msg.source,issued=msg.symbol,hit=int(msg.source==target))
            gauges=None
            if a.turn is not None:
                p=a.turn
                protected=bool(p["action"]=="note" and p["port"]==y)
                ready=matches(rule,p["setting"])
                levels=[night(100-p["cost"],ready and (j!=y or protected),*weather[j]) for j in PORTS]
                gauges=[sum(v[j] for v in levels)/3 for j in (0,1)]
                row.update(error=sum((x-int(j==y))**2 for j,x in enumerate(p["p"]))/3,
                           protected=int(protected),loss=sum(deficit(*v) for v in levels)/3,
                           plan=p["port"],act=p["action"])
            if detail:
                row.update(scores=scores,candidates=guesses,risks=a.turn["p"] if a.turn else None,
                           reading=list(a.linked),next_focus=w.focus)
            a.finish_cycle(y,gauges)
        if detail: row.update(updates=a.workspace.steps,memories=len(a.workspace.archive))
        data.append(row)
    for r in data:
        source=r["winner"]
        if source is not None and source>=0:
            token=tape(seed,null)[r["t"]-1][2][source][1]
            r["stored"]=int(a.workspace.recall(r["t"],source)==token)
        if detail:
            r["recall"]=a.workspace.recall(r["t"],source) if source is not None else None
    return data,a


def demo(seed=42,mode="sleep",null=False):
    data,a=branch(seed,mode,null,True)
    return dict(seed=seed,mode=mode,null=null,rows=data,goal=a.purpose.goal.text,
                episodes=len(a.workspace.archive),updates=a.workspace.steps)


def measures(seed):
    runs={k:branch(seed,k)[0] for k in MODES}
    nulls={k:branch(seed,k,True)[0] for k in ("trained","random")}
    def mature(x): return x[80:128]+x[192:240]
    def get(x,metric): return mean(v[metric] for v in x)
    result=dict(seed=seed)
    x=runs["trained"]
    for j,k in enumerate((80,192)):
        for ctx in (0,1):
            part=[v for v in x[k:k+48] if v["context"]==ctx]
            result[f"hit_{j}_{ctx}"]=get(part,"hit")
    for mode in SLOTS:
        m=mature(runs[mode])
        for metric in ("hit","error","protected","loss"):
            result[mode+"_"+metric]=get(m,metric)
    for k in nulls:
        result[k+"_null"]=get(mature(nulls[k]),"error")
    for name in ("trained","sleep","pause","closed","amnesia","record"):
        sub=runs[name][240:336]
        result[name+"_broadcast"]=sum(v["winner"] is not None for v in sub)
        result[name+"_recall"]=sum(v["stored"] for v in sub)
        result[name+"_deliberate"]=sum(v["act"] is not None for v in sub)
        result[name+"_probes"]=sum(v["probes"] for v in sub)
        result[name+"_match"]=mean((v["plan"],v["act"])==(u["plan"],u["act"])
                                  for v,u in zip(sub,x[240:336]))
        result[name+"_covered"]=get(sub,"protected")
        if name!="pause": result[name+"_local"]=get(sub[-32:],"local_hit")
        for key,window in (("early",runs[name][336:368]),("late",runs[name][368:400])):
            for metric in ("error","hit","protected","loss"):
                result[name+"_"+key+"_"+metric]=get(window,metric)
    result["motor_diff"]=mean(u["first_probe"]!=v["first_probe"]
                              for u,v in zip(x[241:336],runs["closed"][241:336]))
    return result

def summarize(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+COUNT))
    rng=Random("10/ci")
    ids=[rng.choices(range(COUNT),k=COUNT) for _ in range(5000)]
    def ci(a,b):
        x=[r[a]-r[b] for r in rows]
        bs=sorted(sum(map(x.__getitem__,block))/COUNT for block in ids)
        return [mean(x),bs[125],bs[-126]]
    means={k:mean(r[k] for r in rows) for k in rows[0] if k!="seed"}
    tests=dict(random=ci("random_error","trained_error"),blind=ci("blind_error","trained_error"),
               mean=ci("mean_error","trained_error"),null=ci("random_null","trained_null"),
               wake=ci("pause_early_error","sleep_early_error"),
               end=ci("pause_late_error","sleep_late_error"),
               awake=ci("trained_early_error","sleep_early_error"))
    flags=dict(focus=all(means[f"hit_{j}_{i}"]>.65 for j in (0,1) for i in (0,1)),
               quality=all(tests[k][0]>=.02 and tests[k][1]>0 for k in ("random","blind")),
               null=abs(tests["null"][0])<.015,
               wake=tests["wake"][0]>=.02 and tests["wake"][1]>0,
               sleep=not any(means["sleep_"+k] for k in ("broadcast","recall","deliberate","probes")),
               write=means["amnesia_match"]==1 and means["amnesia_recall"]==0 and means["record_recall"]==96)
    return dict(n=len(rows),means=means,tests=tests,criteria=flags)


def series():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(measures,range(FIRST,FIRST+COUNT)))
    result=summarize(rows)
    with (OUT/"experiment-10.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    for name,obj in (("experiment-10",result),("sleep-42",demo())):
        (OUT/(name+".json")).write_text(json.dumps(obj,separators=(",",":"),allow_nan=False)+"\n",encoding="utf-8")
    print(result["criteria"],result["tests"])


if __name__=="__main__":
    series()
