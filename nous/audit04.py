"""Separate, fresh paired worlds for the working-memory review rule."""
import csv
import json
from statistics import mean,median
from .experiment04 import OUT,metrics
from .freeworld import FORK,LENGTH,initial,advance,make_world


def violations(w,trace):
    known={w.start:0}
    steps=[]
    for i,r in enumerate(trace,1):
        if r.cell in known and known[r.cell]!=r.observed:
            steps.append(i)
            known.clear()
        known[r.cell]=r.observed
    return steps


def compare(seed):
    w=make_world(seed)
    snap=initial(w,seed)
    prefix=advance(w,snap,"combined",FORK,review=True)
    if violations(w,prefix):
        raise AssertionError("violation during familiarization")
    result=dict(seed=seed,knew=any(r.observed==1 for r in prefix))
    n=LENGTH-FORK
    control=advance(w,snap.clone(),"combined",n)
    if control!=advance(w,snap.clone(),"combined",n,review=True) or violations(w,prefix+control):
        raise AssertionError("unexpected review on an unchanged map")
    old=advance(w,snap.clone(),"combined",n,w.replacement)
    new=advance(w,snap.clone(),"combined",n,w.replacement,review=True)
    triggers=violations(w,prefix+new)
    stop=triggers[0]-FORK if triggers else n
    if old[:stop]!=new[:stop]:
        raise AssertionError("premature divergence")
    result["trigger"]=triggers[0] if triggers else None
    for name,trace in (("base",old),("review",new)):
        m=metrics(trace,snap.at)
        result[name+"_found"]=m["first_charge"]
        result[name+"_stable"]=m["stable"]
    return result


def summarize(rows):
    result=dict(n=len(rows),known=sum(r["knew"] for r in rows),
                triggers=sum(bool(r["trigger"]) for r in rows))
    for name in ("base","review"):
        visits=[r[name+"_found"] for r in rows if r[name+"_found"] is not None]
        result[name]=dict(found=len(visits),median_delay=median(visits) if visits else None,
                          stable=mean(r[name+"_stable"] for r in rows))
    result["better"]=sum(r["review_stable"]>r["base_stable"] for r in rows)
    result["worse"]=sum(r["review_stable"]<r["base_stable"] for r in rows)
    return result


if __name__=="__main__":
    rows=[compare(seed) for seed in range(51000,51050)]
    stats=dict(first=51000,last=51049,**summarize(rows),demo=compare(42))
    s=json.dumps(stats,indent=2)
    OUT.mkdir(exist_ok=True)
    (OUT/"audit-04.json").write_text(s+"\n",encoding="utf-8")
    with (OUT/"audit-04.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    print(s)
