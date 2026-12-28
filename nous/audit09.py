"""NOUS 2.0: timing, matched commands, and process continuity."""
import sys
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from random import Random
from statistics import mean
from .experiment09 import trial,OUT
from .body import BodyMap,Decision
from .core2 import Nous2

POINT=OUT/"checkpoint-09.json"


def freeze():
    a=trial(42,until=224)[2]
    POINT.write_text(a.save(),encoding="utf-8")
    print("checkpoint",len(a.journal))


def same_trace(days):
    quick,slow=BodyMap(3),BodyMap(3)
    compared=0
    for d in days:
        later=[]
        for c,cmd,y in d["observations"]:
            step=(tuple(c),Decision(tuple(cmd),None,(),()),tuple(y))
            quick.observe(*step)
            later.append(step)
        for step in later: slow.observe(*step)
        assert quick.rows==slow.rows and quick.detectors==slow.detectors
        compared+=1
    return compared


def continuity():
    raw=POINT.read_text(encoding="utf-8")
    _,_,a=trial(42)
    rows,_,b=trial(42,resume=raw)
    assert a.save()==b.save() and b.body.rows==a.body.rows
    assert a.models.scores==b.models.scores and a.purpose.goal==b.purpose.goal
    assert Nous2.restore(raw).save()==raw
    return dict(boundaries=same_trace(a.journal),resumed=len(rows),same=True)


def repeats(a):
    repeat=0
    total=0
    for d in a.journal[32:]:
        seen=set()
        for c,cmd,y in d["observations"]:
            if c==cmd: continue
            j=next(j for j in range(3) if c[j]!=cmd[j])
            repeat+=int(j in seen)
            total+=1
            seen.add(j)
    return repeat/total


def pair(seed):
    stats=dict(seed=seed)
    for k in ("active","batch"):
        rows,_,a=trial(seed,"stream",k)
        for key in ("err","loss"):
            stats[k+"_"+key]=mean(r[key] for r in rows[224:248])
        stats[k+"_repeat"]=repeats(a)
        stats[k+"_probes"]=sum(r["probes"] for r in rows)
        stats[k+"_hit"]=mean(r["correct"] for r in rows[236:248])
    return stats


def summarize(rows):
    rng=Random("09/timing")
    n=len(rows)
    draws=[rng.choices(range(n),k=n) for _ in range(5000)]
    res=dict(n=n,means={k:mean(r[k] for r in rows) for k in rows[0] if k!="seed"})
    for key in ("err","loss","repeat","probes"):
        delta=[r["batch_"+key]-r["active_"+key] for r in rows]
        bs=sorted(sum(map(delta.__getitem__,idx))/n for idx in draws)
        res[key]=[mean(delta),bs[125],bs[-126]]
    return res


def series():
    outcome=continuity()
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(pair,range(69000,69060)))
    stats=summarize(rows)
    stats["continuity"]=outcome
    with (OUT/"audit-09.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    (OUT/"audit-09.json").write_text(json.dumps(stats,allow_nan=False)+"\n",encoding="utf-8")
    print(stats)


if __name__=="__main__":
    if sys.argv[1:]==["freeze"]: freeze()
    else: series()
