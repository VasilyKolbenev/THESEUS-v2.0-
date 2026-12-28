"""Descriptive follow-up on new worlds, with matched prefixes."""
from concurrent.futures import ProcessPoolExecutor
from random import Random
from statistics import mean
import json,csv
from .experiment11 import maze,day,consolidate,questions,travel,attribution,OUT
from .dreaming import Routes,Monitor

LIMITS=(24,48,96,144,288)
FIRST=73000
GROUPS=60
METHODS=("dream","replay","shuffle","cycle")


def audit(seed):
    graph=maze(seed)
    episodes,agent=day(seed,graph)
    entropy=Random(f"11/sleep/{seed}").getrandbits(64)
    dreams,plans,orders=consolidate(episodes,entropy)
    tasks=questions(graph,episodes,dreams,plans)
    result=dict(seed=seed)
    every={(x.room,x.door):x for scene in episodes for x in scene}
    cycle=[every[k] for k in sorted(every)]
    Random(f"11/cycle/{seed}").shuffle(cycle)
    for n in LIMITS:
        prefix=orders["dream"][:n]
        perm=prefix.copy()
        Random(f"11/perm/{seed}/{n}").shuffle(perm)
        sequences=dict(dream=prefix,replay=orders["replay"][:n],shuffle=perm,cycle=(cycle*4)[:n])
        for k,seq in sequences.items():
            learner=Routes(episodes)
            for x in seq: learner.revise(x)
            good=0
            for q in tasks:
                route=travel(graph,learner,q["start"],q["goal"])
                good+=int(route[-1]==q["goal"] and len(route)==len(q["best"]))
            result[f"{k}{n}"]=good/len(tasks)
    _,samples=attribution(episodes,dreams,entropy,True)
    monitor=Monitor.learn(episodes[:72])
    rng=Random(f"11/null/{seed}")
    key=rng.sample(range(4),4)
    for k in ("paired","smooth"):
        rows=samples[k]
        result[k+"_valid"]=mean(all(graph[v["rooms"][j]][door]==v["rooms"][j+1]
                                       for j,door in enumerate(v["doors"])) for v in rows)
        assert all(monitor.assess(tuple(key[x] for x in v["shades"]))==v["score"] for v in rows)
    def null_vote(actual):
        p=monitor.assess(tuple(rng.randrange(4) for _ in range(4)))
        return .5 if p==.5 else int((p>.5)==actual)
    result["null"]=mean(null_vote(v["actual"]) for v in samples["paired"])
    return result


def summarize(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+GROUPS))
    rng=Random("11/audit/bootstrap")
    draws=[rng.choices(range(GROUPS),k=GROUPS) for _ in range(5000)]
    def ci(a,b=None):
        values=[r[a]-(r[b] if b else 0) for r in rows]
        bs=sorted(sum(map(values.__getitem__,ids))/GROUPS for ids in draws)
        return [mean(values),bs[125],bs[-126]]
    result={}
    for n in LIMITS:
        tests={k:ci(f"dream{n}",k+str(n)) for k in ("shuffle","cycle")}
        result[str(n)]=dict(means={k:mean(r[k+str(n)] for r in rows) for k in METHODS},tests=tests)
    return dict(n=len(rows),limits=result,null=ci("null"),
                valid=min(min(r["paired_valid"],r["smooth_valid"]) for r in rows))


def series():
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(audit,range(FIRST,FIRST+GROUPS)))
    stats=summarize(rows)
    with (OUT/"audit-11.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    (OUT/"audit-11.json").write_text(json.dumps(stats,allow_nan=False)+"\n",encoding="utf-8")
    print([x["means"] for x in stats["limits"].values()],stats["null"],stats["valid"])


if __name__=="__main__":
    series()
