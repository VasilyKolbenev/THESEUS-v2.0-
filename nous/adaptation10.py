"""Descriptive post-hoc time course. No new threshold in the main study."""
from statistics import median
import json
from concurrent.futures import ProcessPoolExecutor
from .experiment10 import FIRST,COUNT,OUT,branch


def timecourse(seed):
    rows=branch(seed,"trained",detail=True)[0]
    hits=[r["hit"] for r in rows[:240]]
    i=next((k-127 for k in range(128,236) if all(hits[k:k+5])),None)
    context=rows[128]["context"]
    previous=next(v["target"] for v in rows[127::-1] if v["context"]==context)
    return dict(seed=seed,first=i,old=previous==rows[128]["winner"],hits=hits)


def aggregate(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+COUNT))
    starts=[r["first"] for r in rows if r["first"] is not None]
    windows=[]
    for start in range(0,240,8):
        windows.append(sum(sum(r["hits"][start:start+8]) for r in rows)/(8*COUNT))
    return dict(n=COUNT,windows=windows,median=median(starts),minimum=min(starts),
                maximum=max(starts),qualified=len(starts),old=sum(r["old"] for r in rows))


if __name__=="__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        data=aggregate(list(pool.map(timecourse,range(FIRST,FIRST+COUNT))))
    (OUT/"adaptation-10.json").write_text(json.dumps(data,allow_nan=False)+"\n",encoding="utf-8")
    print(data)
