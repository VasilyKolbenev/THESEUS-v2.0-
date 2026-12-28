"""NOUS 04. Matched synthetic environments and causal ablations."""
import csv
import json
from pathlib import Path
from statistics import mean,median
from .freeworld import (make_world,initial,advance,continuation,story,calibration,
                        FORK,LENGTH,WIDTH,HEIGHT)
from .motives import BASELINES,BRANCHES

OUT=Path(__file__).resolve().parents[1]/"results"


def period(positions):
    if len(set(positions))<2:
        return None
    for p in range(2,min(250,len(positions)//2)+1):
        if positions[p:]==positions[:-p]:
            return p
    return None


def metrics(trace,start):
    points=[start]+[r.cell for r in trace]
    n=len(trace)
    moves=[x!=y for x,y in zip(points,points[1:])]
    hits=[r.observed for r in trace if r.observed]
    swaps=sum(a!=b for a,b in zip(hits,hits[1:]))
    tail=points[-1000:]
    return dict(steps=n,moves=sum(moves),stable=sum(r.charge>=25 and r.cooling>=25 for r in trace),
                visited=len(set(points)),switches=swaps,
                tail_moves=sum(moves[-1000:]),tail_cells=len(set(tail)),period=period(tail),
                first_charge=next((k for k,r in enumerate(trace,1) if r.observed==1),None),
                first_cool=next((k for k,r in enumerate(trace,1) if r.observed==2),None),
                both=1 in hits and 2 in hits)


def log_row(w,seed,policy,trace):
    all_steps=metrics(trace,w.start)
    second=metrics(trace[FORK:],trace[FORK-1].cell)
    return dict(seed=seed,condition=policy,**all_steps,late_moves=second["moves"],
                late_stable=second["stable"],late_switches=second["switches"],
                knew_charge=any(r.observed==1 for r in trace[:FORK]),
                charge_after=second["first_charge"])


def series(seed):
    w=make_world(seed)
    rows=[]
    for policy in BASELINES:
        if policy!="combined":
            rows.append(log_row(w,seed,policy,story(w,seed,policy)))
    state=initial(w,seed)
    prefix=advance(w,state,"combined",FORK)
    for policy in ("combined",*BRANCHES):
        history=prefix+continuation(w,state,policy)
        if history[:FORK]!=prefix:
            raise AssertionError("different pre-intervention trajectory")
        if policy=="combined" and history!=story(w,seed,"combined"):
            raise AssertionError("clone changes trajectory")
        rows.append(log_row(w,seed,policy,history))
    return rows


def summarize(rows):
    group={}
    for p in BASELINES+BRANCHES:
        items=[r for r in rows if r["condition"]==p]
        n=len(items)
        avg=lambda key:round(mean(r[key] for r in items),4)
        counts=lambda key:sum(bool(r[key]) for r in items)
        periods=[r["period"] for r in items if r["period"]]
        group[p]=dict(n=n,moves=avg("moves"),stable=avg("stable"),visited=avg("visited"),
                      switches=avg("switches"),both=counts("both"),
                      tail_moves=avg("tail_moves"),tail_cells=avg("tail_cells"),
                      periodic=len(periods),period_median=median(periods) if periods else None,
                      quiet=sum(not r["tail_moves"] for r in items),
                      late_moves=avg("late_moves"),late_stable=avg("late_stable"),
                      late_switches=avg("late_switches"),knew_charge=counts("knew_charge"),
                      discovered_after=counts("charge_after"),
                      known_then_found=sum(bool(r["knew_charge"] and r["charge_after"]) for r in items))
    return group


def example(seed=42):
    w=make_world(seed)
    return {p:log_row(w,seed,p,story(w,seed,p)) for p in BASELINES+BRANCHES}


def main():
    rows=[]
    for seed in range(50000,50050):
        rows.extend(series(seed))
        if (seed+1)%10==0:
            print("worlds",seed-49999,flush=True)
    stats=dict(protocol="PROTOCOL-04.md",seeds=[50000,50049],turns=LENGTH,fork=FORK,
               width=WIDTH,height=HEIGHT,axes=calibration()[0],strategies=summarize(rows),demo=example())
    OUT.mkdir(exist_ok=True)
    (OUT/"experiment-04.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf-8")
    with (OUT/"experiment-04.csv").open("w",encoding="utf-8-sig",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=rows[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


if __name__=="__main__":
    main()
