"""Post-hoc identifiability check for the original 60 worlds, no new training rules."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from random import Random
from .experiment13 import (pretrained,split,train,puzzle,TEST,FIRST,GROUPS,WORK,
                           NOISE,OPEN,ROLES,OUT,summarize_stream,write_results)
import csv


def indistinguishable():
    keys=(0,1,2,0,1,2,0,1)
    return sum(summarize_stream(tuple(zip(keys,bits)))[0]==(False,False)
               for bits in product(range(2),repeat=len(keys)))


def measure(seed):
    a=pretrained(seed)
    seen,held=split(seed)
    train(a,seed,seen)
    source=Random(f"13/exam/{seed}")
    voter=Random(f"13/vote/{seed}")
    count=Counter()
    for _ in range(TEST):
        q=puzzle(source,held)
        state=q.state(WORK)
        take=a.inquiry.act(state,voter).action
        i,j=q.roles.index(OPEN),q.roles.index(NOISE)
        ambiguous=q.cues[2*i:2*i+2]==q.cues[2*j:2*j+2]
        prefix="ambiguous" if ambiguous else "distinct"
        count[prefix+"_"+ROLES[q.roles[take]]]+=1
    return dict(seed=seed,**{g+"_"+r:count[g+"_"+r] for g in ("ambiguous","distinct") for r in ROLES})


def verify(rows):
    with (OUT/"experiment-13.csv").open(encoding="utf-8-sig",newline="") as stream:
        original=list(csv.DictReader(stream,delimiter=";"))
    for row,ref in zip(rows,original,strict=True):
        assert row["seed"]==int(ref["seed"])
        for role in ROLES:
            assert row["ambiguous_"+role]+row["distinct_"+role]==round(TEST*float(ref["work_"+role]))
    n=indistinguishable()
    assert n==8
    return dict(matches=n,patterns=256,optimal=1-n/512,
                counts={k:sum(r[k] for r in rows) for k in rows[0] if k!="seed"})


if __name__=="__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(measure,range(FIRST,FIRST+GROUPS)))
    result=verify(rows)
    write_results("bound-13",rows,result)
    print(result)
