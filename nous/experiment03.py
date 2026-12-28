"""NOUS 03 paired batch. No interaction with the live database."""
import csv
import json
from pathlib import Path
from statistics import median
from .body import POLICIES
from .body_world import world,run,assess,paired,sense,N

OUT=Path(__file__).resolve().parents[1]/"results"


def summarize(rows):
    n=len(rows)
    counts={name:sum(r[name] for r in rows) for name in
            ("before","after","both","ready","false_loss","pre_nodes","post_nodes",
             "other_errors","uncertain","signed","owned")}
    lags=[r["delay"] for r in rows if r["delay"] is not None]
    return dict(n=n,**counts,by24=sum(k<=24 for k in lags),by64=len(lags),
                median_delay=median(lags) if lags else None)


def maps(start,n,noise):
    rows={p:[] for p in POLICIES}
    for seed in range(start,start+n):
        w=world(seed,noise)
        for p in POLICIES:
            base=run(w,p)
            moved=run(w,p,w.victim)
            info=assess(w,p,base,moved)
            rows[p].append(dict(seed=seed,noise=noise,policy=p,**info))
    return {p:summarize(r) for p,r in rows.items()},[r for group in rows.values() for r in group]


def mirrors(start,n):
    results=[]
    for seed in range(start,start+n):
        w=world(seed)
        left,site=paired(w,"active")
        right,other=paired(w,"active",True)
        if left!=right or site==other:
            raise AssertionError("mirror discrepancy")
        for history,src in ((left,site),(right,other)):
            row=dict(seed=seed,source=src+1)
            for name,null in (("feedback",False),("null",True)):
                pair,log,result=sense(seed,history,src,null)
                ok=pair is not None and set(pair)=={site,other}
                row["pair"]=ok
                row[name]="no_pair" if not ok else "unknown" if result is None else "correct" if result==src else "wrong"
                row[name+"_prob"]=None if not log else round(log[-1]["left"],8)
            results.append(row)
    summary=dict(n=2*n,identical_pairs=n,pairs_found=sum(r["pair"] for r in results))
    for name in ("feedback","null"):
        summary[name]={v:sum(r[name]==v for r in results) for v in ("correct","wrong","unknown","no_pair")}
    return summary,results


def save_csv(name,rows):
    with (OUT/name).open("w",encoding="utf-8-sig",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=rows[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    stats=dict(protocol="PROTOCOL-03.md",objects=N)
    rows=[]
    for label,first,n,noise in (("primary",40000,500,.10),("stress",41000,150,.20)):
        stats[label],block=maps(first,n,noise)
        rows+=block
        print(label,"complete",flush=True)
    stats["mirrors"],pair_rows=mirrors(42000,300)
    print("mirrors complete",flush=True)
    save_csv("experiment-03.csv",rows)
    save_csv("mirrors-03.csv",pair_rows)
    (OUT/"experiment-03.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
