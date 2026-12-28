"""Paired follow-ups. All evaluations are frozen, with no test rewards fed back."""
from random import Random
from concurrent.futures import ProcessPoolExecutor
from .experiment12 import (wake,body,TaskBank,Table,TRAIN,TEST,CHEAP,profile,avg,
                           frozen,train_step,interval,write_results)

FIRST,GROUPS=75000,60


def invert(q):
    return q._replace(k=3-q.k)


def audit(seed):
    a=wake(seed)
    bank=TaskBank(a,seed)
    p=body(seed)
    exam=Random(f"12/exam/{seed}")
    tests=[bank.draw(exam,bank.test) for _ in range(TEST)]
    stream=Random(f"12/train/{seed}")
    normal=a.decisions
    greedy,recoded=Table(),Table()
    explore=Random(f"12/explore/{seed}")
    mirror=Random(f"12/explore/{seed}")
    for _ in range(TRAIN):
        q=bank.draw(stream,bank.train)
        train_step(normal,p,q,explore)
        train_step(greedy,p,q,None)
        train_step(recoded,p,invert(q),mirror)
    # A bijection on input state labels should preserve the whole policy.
    regular=frozen(normal,p)
    changed=frozen(recoded,p)
    assert all(regular(q,CHEAP)==changed(invert(q),CHEAP) for q in tests)
    swapped=p.reversed()
    runs=dict(regular=regular,greedy=frozen(greedy,p),
              glitch=lambda q,m:regular(invert(q),m),recoded=lambda q,m:changed(invert(q),m),
              swap=frozen(normal,swapped))
    result=dict(seed=seed,first="sensor" if p.sensor==0 else "echo" if p.echo==0 else "room")
    for name,run in runs.items():
        stats=profile(run,p,tests,CHEAP)
        for k in ("weak","strong","accuracy","net"):
            result[name+"_"+k]=stats[k]
    result["follow"]=avg(o.answer==q.signal for q in tests if q.hint!=q.signal
                         for o in [regular(q,CHEAP)] if o.first==p.sensor)
    return result


def summarize(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+GROUPS))
    rng=Random("12/controls")
    m={k:avg(r[k] for r in rows if r[k] is not None) for k in rows[0] if k not in ("seed","first")}
    tests={k:interval([r["regular_net"]-r[k+"_net"] for r in rows],rng)
           for k in ("greedy","glitch","recoded","swap")}
    def select(k,group):
        return sum(r[k+"_weak"]>=.7 and r[k+"_weak"]-r[k+"_strong"]>=.3 for r in group)
    groups={}
    for role in ("sensor","room","echo"):
        group=[r for r in rows if r["first"]==role]
        groups[role]=dict(n=len(group),selective=select("greedy",group),
                          energy=avg(r["greedy_net"] for r in group))
    return dict(n=len(rows),means=m,tests=tests,groups=groups,
                regular=select("regular",rows),greedy=select("greedy",rows))


def series():
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(audit,range(FIRST,FIRST+GROUPS)))
    result=summarize(rows)
    write_results("audit-12",rows,result)
    print(result)


if __name__=="__main__":
    series()
