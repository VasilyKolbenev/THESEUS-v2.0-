"""NOUS 10. Causal isolation of off-line replay vs supervised local observations."""
import csv,json
from statistics import mean
from random import Random
from .experiment10 import OUT,branch,tape,WorkspaceNous

ARMS=("pause","replay","scrambled","feedback")
FIRST=71000
COUNT=60


def consolidate(w,journal):
    # This path deliberately has no tape, world, seed or current outcome argument.
    for t in range(145,241):
        source,x,_=w.archive[t]
        d=journal[224+t-1]
        ctx=d["setting"]&1
        y=d["outcomes"].index(1)
        for k in (ctx,2):
            r=w.readers[k][source]
            r.update(x,r.predict(x),y)


def prepare(raw,arm,seed):
    a=WorkspaceNous.load_snapshot(raw)
    w=a.workspace
    if arm=="pause": return raw
    if arm=="replay":
        consolidate(w,a.journal)
    elif arm in ("scrambled","feedback"):
        r=Random(f"10/wrong/{seed}")
        for t,setting,signals,lottery,_,_,y,_ in tape(seed)[240:336]:
            w.offer(t,setting&1,signals,"trained","sleep",lottery)
            w.update(y if arm=="feedback" else r.randrange(3))
    else: raise ValueError(arm)
    # Only the readers are transplanted, all remaining launch state is held fixed.
    b=WorkspaceNous.load_snapshot(raw)
    b.workspace.readers=w.readers
    return b.snapshot()


def check(seed):
    sample=branch(seed,stop=240)[1].snapshot()
    record=dict(seed=seed)
    for k in ARMS:
        brain=prepare(sample,k,seed)
        days,_=branch(seed,start=(brain,336),stop=368)
        for v in ("error","hit","protected"):
            record[k+"_"+v]=mean(d[v] for d in days)
    return record


def summarize(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+COUNT))
    rng=Random("10/replay/bootstrap")
    draws=[rng.choices(range(COUNT),k=COUNT) for _ in range(5000)]
    def ci(a,b):
        x=[r[a+"_error"]-r[b+"_error"] for r in rows]
        bs=sorted(sum(map(x.__getitem__,ids))/COUNT for ids in draws)
        return [mean(x),bs[125],bs[-126]]
    return dict(n=len(rows),means={k:mean(r[k] for r in rows) for k in rows[0] if k!="seed"},
                replay_vs_pause=ci("replay","pause"),pause_vs_fresh=ci("pause","feedback"),
                shuffled_vs_fresh=ci("scrambled","feedback"))


def series():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(check,range(FIRST,FIRST+COUNT)))
    summary=summarize(rows)
    with (OUT/"audit-10.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    (OUT/"audit-10.json").write_text(json.dumps(summary,allow_nan=False)+"\n",encoding="utf-8")
    print(summary)


if __name__=="__main__":
    series()
