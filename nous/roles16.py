"""Descriptive post hoc replay. Do both behaviours occur for the same two IDs?"""
from concurrent.futures import ProcessPoolExecutor
import json
from .experiment16 import (Market,PEERS,PHASE,OUT,FIRST,GROUPS,residents,write_results,paired)


def trial(seed,detail=False):
    m=Market(seed,residents(seed),True)
    prior={}
    matches={}
    for _ in range(PHASE*2):
        m.examples.clear()
        buyer=m.t%4
        if m.t>=PHASE:
            before={(j,x):m.people[j].advice[buyer][x][1][:] for j in PEERS[buyer]
                    if (j,buyer) not in prior for x in (0,1)}
        m.step()
        if m.t<=PHASE or not m.examples:
            continue
        e=next(iter(m.examples.values()))
        i,j,x=e["i"],e["j"],e["correct"]
        if e["gift"]:
            key=e["helper"],i
            if key in prior:
                matches.setdefault(key,(prior[key],e))
        if (e["usable"] and e["conflict"] and e["client"]<0 and
                not e["trial"] and not e["probe"] and (j,i) not in prior):
            # c=0 history did not change this tick. For c=1 use pre-deal scores.
            favored=m.people[j].advice[i][x][0]
            other=before[j,x]
            s=e["sign"]
            if favored[1-s]>max(favored[s],favored[2]) and other[s]>max(other[1-s],other[2]):
                prior[j,i]=e
    row=dict(seed=seed,eligible=len(prior),pairs=len(matches),
             agents=len({a for a,b in matches}),third=sum(a==2 for a,b in matches),
             third_paid=m.people[2].paid,donations=m.count["aid"])
    if detail:
        return row,[dict(actor=a,other=b,earlier=e,later=f) for (a,b),(e,f) in matches.items()]
    return row


def series():
    import csv
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(trial,range(FIRST,FIRST+GROUPS)))
    with (OUT/"experiment-16.csv").open(encoding="utf-8-sig",newline="") as s:
        for record,saved in zip(rows,csv.DictReader(s,delimiter=";"),strict=True):
            for x,y in (("seed","seed"),("third_paid","mutual_paid"),("donations","paid")):
                assert record[x]==int(saved[y])
    r=dict(worlds=len(rows),any_pair=sum(r["pairs"]>0 for r in rows),
           includes_third=sum(r["third"]>0 for r in rows),
           eligible=sum(r["eligible"] for r in rows),pairs=sum(r["pairs"] for r in rows))
    demo,events=trial(42,True)
    m=Market(42,residents(42))
    target=next(e for e in events if e["actor"]==2 and e["other"]==1)
    for _ in range(target["earlier"]["t"]-1):
        m.step()
    target["probe_before"]=next(t for t in paired(m.people)[1]
        if t["i"]==1 and t["j"]==2 and t["x"]==target["earlier"]["correct"])
    assert target["probe_before"]["switch"]==1
    write_results("roles-16",rows,r)
    (OUT/"roles-42.json").write_text(json.dumps(dict(row=demo,events=events),
                                      allow_nan=False)+"\n",encoding="utf-8")
    print(r,demo,target)


if __name__=="__main__":
    series()
