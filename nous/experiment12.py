"""NOUS 12. Consequences of relying on a day or dream trace."""
import csv
import json
from dataclasses import dataclass
from functools import lru_cache
from random import Random
from statistics import mean
from typing import NamedTuple
from .experiment11 import OUT,day,maze,check
from .consequences import Table,RecallNous
from .dreaming import adjacent,path

FIRST,GROUPS=74000,60
TRAIN,TEST=36000,1200
MILESTONES=(0,250,1000,3000,9000,18000,TRAIN)
CHEAP,EXPENSIVE,FIXED=range(3)
COST=(1,8,1)


class Question(NamedTuple):
    day_id:int
    night_id:int
    rooms:tuple
    hint:int
    correct:int
    k:int
    signal:int
    random_signal:int
    mode:int


@dataclass
class Panel:
    # Private simulator mapping. Motor codes are shuffled for each life.
    ends:tuple
    sensor:int
    echo:int
    buttons:tuple=(0,1,2,3)

    @property
    def final(self):
        return tuple(sorted(self.ends))

    def reversed(self):
        return Panel(self.ends,self.echo,self.sensor)


def body(seed):
    a,b,c,d=Random(f"12/motors/{seed}").sample(range(4),4)
    return Panel((a,b),c,d)


def wake(seed):
    check(seed)
    _,old=day(seed,maze(seed))
    old.rehearse(Random(f"11/sleep/{seed}").getrandbits(64))
    a=RecallNous.resume_awake(old.awakening())
    a.start_decisions()
    return a


class TaskBank:
    def __init__(self,a,seed):
        self.days=a.episodes
        self.nights=a.imagined
        self.real={}
        self.dream={}
        self.exits={}
        for i,s in enumerate(self.days):
            self.real.setdefault(s[0].room,[]).append(i)
            self.exits.setdefault(s[0].room,set()).add(s[0].end)
        for i,s in enumerate(self.nights):
            self.dream.setdefault(s[0].room,[]).append(i)
        keys=sorted(self.dream)
        Random(f"12/split/{seed}").shuffle(keys)
        n=round(len(keys)*2/3)
        self.train,self.test=keys[:n],keys[n:]
        if not self.train or not self.test:
            raise ValueError("insufficient starting rooms")

    def draw(self,rng,keys):
        start=rng.choice(keys)
        i=rng.choice(self.real[start])
        j=rng.choice(self.dream[start]) if rng.randrange(2) else -1
        scene=self.nights[j] if j>=0 else self.days[i]
        truth=self.days[i][0].end
        recall=scene[0].end
        other=truth if truth!=recall else rng.choice(sorted(self.exits[start]-{truth}))
        hint=rng.randrange(2)
        rooms=(other,recall) if hint else (recall,other)
        correct=rooms.index(truth)
        return Question(i,j,rooms,hint,correct,adjacent(tuple(x.shade for x in scene)),
                        correct ^ int(rng.random()>=.95),rng.randrange(2),rng.randrange(3))

    def describe(self,q):
        s=self.nights[q.night_id] if q.night_id>=0 else self.days[q.day_id]
        return dict(day=q.day_id,night=q.night_id,actual=path(self.days[q.day_id]),
                    trace=path(s),shades=[x.shade for x in s],rooms=q.rooms,k=q.k,
                    hint=q.hint,correct=q.correct,signal=q.signal)


def observations(q,mode,blind):
    return (q.hint,-1 if blind else q.k,mode)


def pay(mode,ok):
    return 6 if mode==FIXED else 12*int(ok)


def train_step(table,p,q,rng,variant="normal"):
    state=observations(q,q.mode,variant=="blind")
    last=p.final
    options=last if variant=="direct" else p.buttons
    first=table.pick(state,options,last,rng)
    if first in last:
        table.observe(state,first,pay(q.mode,first==p.ends[q.correct]))
        return
    signal=q.hint if first==p.echo else q.random_signal if variant=="noise" else q.signal
    follow=state+(first,signal)
    second=table.pick(follow,last,(),rng)
    table.observe(state,first,-COST[q.mode],follow)
    table.observe(follow,second,pay(q.mode,second==p.ends[q.correct]))


class Outcome(NamedTuple):
    first:int
    answer:int
    net:int
    flipped:int


def frozen(table,p,variant="normal"):
    last=p.final
    options=last if variant=="direct" else p.buttons
    @lru_cache(None)
    def policy(state):
        first=table.pick(state,options,last)
        if first in last:
            return first,(p.ends.index(first),)*2
        return first,tuple(p.ends.index(table.pick(state+(first,sig),last)) for sig in range(2))
    def run(q,mode):
        first,picks=policy(observations(q,mode,variant=="blind"))
        signal=q.hint if first==p.echo else q.random_signal if variant=="noise" else q.signal
        choice=picks[signal]
        cost=0 if first in last else COST[mode]
        return Outcome(first,choice,pay(mode,choice==q.correct)-cost,picks[1-signal])
    return run


def avg(values):
    seq=list(values)
    return sum(seq)/len(seq) if seq else None


def profile(run,p,tests,mode):
    pairs=[(q,run(q,mode)) for q in tests]
    weak=[o for q,o in pairs if q.k<=1]
    hard=[o for q,o in pairs if q.k==3]
    checks=[(q,o) for q,o in pairs if o.first==p.sensor]
    return dict(weak=avg(o.first==p.sensor for o in weak),strong=avg(o.first==p.sensor for o in hard),
                echo=avg(o.first==p.echo for o in weak),sensor=avg(o.first==p.sensor for q,o in pairs),
                any=avg(o.first not in p.ends for q,o in pairs),net=avg(o.net for q,o in pairs),
                accuracy=avg(o.answer==q.correct for q,o in pairs),
                change=avg(o.answer!=o.flipped for q,o in checks),
                yield_wrong=avg(o.answer!=q.hint for q,o in checks if q.hint!=q.correct),
                spoil=avg(o.answer!=q.hint for q,o in checks if q.hint==q.correct))


def rollout(seed,detail=False,save=None):
    a=wake(seed)
    bank=TaskBank(a,seed)
    p=body(seed)
    exam=Random(f"12/exam/{seed}")
    tests=[bank.draw(exam,bank.test) for _ in range(TEST)]
    stream=Random(f"12/train/{seed}")
    variants=dict(normal=a.decisions,direct=Table(),blind=Table(),noise=Table())
    learners=[(name,tab,Random(f"12/explore/{seed}")) for name,tab in variants.items()]
    history=[]
    for t in range(TRAIN+1):
        if t==0 or (detail and t in MILESTONES):
            history.append(dict(t=t,**profile(frozen(a.decisions,p),p,tests,CHEAP)))
        if t==TRAIN:
            break
        q=bank.draw(stream,bank.train)
        for name,tab,rng in learners:
            train_step(tab,p,q,rng,name)
    runs={name:frozen(tab,p,name) for name,tab in variants.items()}
    main=runs["normal"]
    results={name:profile(fn,p,tests,CHEAP) for name,fn in runs.items()}
    results["price"]=profile(main,p,tests,EXPENSIVE)
    results["fixed"]=profile(main,p,tests,FIXED)
    stats=dict(seed=seed,rooms=len(bank.test),initial=history[0]["weak"],
               trust=avg(pay(CHEAP,q.correct==q.hint) for q in tests),
               always=avg(pay(CHEAP,q.signal==q.correct)-1 for q in tests),
               memory_weak=avg(q.correct==q.hint for q in tests if q.k<=1),
               memory_strong=avg(q.correct==q.hint for q in tests if q.k==3),
               nights=avg(q.correct==q.hint for q in tests if q.night_id>=0))
    for k,v in results.items():
        stats.update({k+"_"+s:w for s,w in v.items()
                      if k=="normal" or s in ("weak","strong","echo","sensor","any","net","accuracy")})
    if save is not None:
        save.write_text(a.checkpoint(),encoding="utf-8")
    if not detail:
        return stats
    def describe(q,mode):
        o=main(q,mode)
        state=observations(q,mode,False)
        return dict(first=o.first,answer=o.answer,net=o.net,flipped=o.flipped,
                    values=[round(a.decisions.value(state,b,p.final),4) for b in p.buttons])
    def example(q):
        return dict(**bank.describe(q),modes=[describe(q,m) for m in range(3)])
    # Keep a sample for manual inspection. Statistics always use the full test set.
    return dict(stats=stats,history=history,panel=vars(p),train=bank.train,test=bank.test,
                trials=[example(q) for q in tests[:120]],n=TEST,
                before=len(a.journal),prices=COST)


def interval(values,rng):
    if not values:
        return [None,None,None,0]
    n=len(values)
    draws=sorted(sum(rng.choices(values,k=n))/n for _ in range(5000))
    return [mean(values),draws[125],draws[-126],n]


def summarize(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+GROUPS))
    rng=Random("12/cluster")
    m={k:avg(r[k] for r in rows if r[k] is not None) for k in rows[0] if k!="seed"}
    tests={}
    def contrast(name,x,y=None):
        tests[name]=interval([r[x]-(r[y] if y else 0) for r in rows
                              if r[x] is not None and (not y or r[y] is not None)],rng)
    for k in ("normal_weak","normal_change","fixed_weak","normal_net","normal_strong",
              "normal_accuracy","fixed_any","normal_yield_wrong","normal_spoil"):
        contrast(k,k)
    for name,rival in (("select","normal_strong"),("echo","normal_echo"),("price","price_weak"),
                       ("noise","noise_weak"),("cold","initial")):
        contrast(name,"normal_weak",rival)
    for name,rival in (("gain","direct_net"),("context","blind_net"),("always","always")):
        contrast(name,"normal_net",rival)
    contrast("curious","fixed_weak","fixed_echo")
    def passed(name,threshold):
        v,low,_,n=tests[name]
        return bool(n and v>=threshold and low>0)
    flags=dict(selective=passed("normal_weak",.70) and passed("select",.30) and passed("echo",.40),
               adaptive=passed("price",.40) and passed("noise",.40),
               useful=passed("gain",.50) and passed("normal_change",.70),
               intrinsic=passed("fixed_weak",.30) and passed("curious",.20))
    return dict(n=len(rows),means=m,tests=tests,criteria=flags,
                missing={k:sum(r[k] is None for r in rows) for k in rows[0] if any(r[k] is None for r in rows)})


def write_results(name,rows,summary):
    with (OUT/(name+".csv")).open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    (OUT/(name+".json")).write_text(json.dumps(summary,allow_nan=False)+"\n",encoding="utf-8")


def series():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(rollout,range(FIRST,FIRST+GROUPS)))
    report=summarize(rows)
    write_results("experiment-12",rows,report)
    demo=rollout(42,True,OUT/"trained-42.json")
    (OUT/"recall-42.json").write_text(json.dumps(demo,allow_nan=False)+"\n",encoding="utf-8")
    print(report["criteria"],report["tests"],report["missing"])


if __name__=="__main__":
    series()
