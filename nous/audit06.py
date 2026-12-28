"""NOUS 06. Same-morning design controls and independent lucky outcomes."""
import csv
import json
from .experiment06 import (setup,branch,Executor,Navigator,calibration,drift,
                           experience,leading,posterior,matches,OUT)


def noise(env):
    w,_,k,change,_,schedule=env
    motor=Navigator(w.layout,calibration()[0])
    weights=k.belief
    wrong=0
    assists=0
    for t,context in enumerate(schedule,1):
        before=drift(weights)
        x=context[0]
        _,choice=k.choose(before,x)
        actor=Executor(choice.plan())
        lucky=t>=change and context[3]<.1
        day=experience(w,actor,motor,w.pads,x,context,
                       law=lambda v:lucky or matches(w.pattern,v))
        if lucky and not matches(w.pattern,day["evening"]):
            assists+=1
        weights=posterior(before,day["evening"],day["night"][1]>k.cut)
        if t>=change and leading(weights)[0]=="*****":
            wrong+=1
    return dict(assists=assists,ever_free=wrong>0,false_days=wrong,
                last_free=leading(weights)[0]=="*****",exact=leading(weights)[0]==w.pattern)


def check(seed):
    env=setup(seed)
    w,_,_,change,rules,_=env
    if "partial" not in rules:
        raise ValueError("two or three requirements needed")
    _,normal=branch(env,"normal","active",True)
    _,partial=branch(env,"partial","active",True)
    def splits(v):
        return matches(w.pattern,v)!=matches(rules["partial"],v)
    days=[r for r in normal[change-1:] if r["probe"]]
    hits=[r for r in days if splits(r["end"])]
    omitted=[r for r in days if splits(r["x"])]
    usual=[r for r in days if splits(r["plain"]["end"])]
    for left,right in zip(normal,partial):
        assert left["choice"]==right["choice"]
        if right["different"]:
            break
        assert left==right
    return dict(seed=seed,n=len(days),designed=bool(hits),wait=bool(omitted),
                plain=bool(usual),paid=bool(hits and hits[0]["cost"]>0),
                only_designed=bool(hits and not omitted),only_wait=bool(omitted and not hits),
                first=hits[0]["t"] if hits else None,**noise(env))


def summarize(rows):
    return dict(worlds=len(rows),**{k:sum(r[k] for r in rows) for k in
            ("n","designed","wait","plain","paid","only_designed","only_wait",
             "assists","ever_free","false_days","last_free","exact")})


def series():
    data=[check(i) for i in range(63000,63090) if i%3!=0]
    stats=summarize(data)
    with (OUT/"audit-06.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=data[0],delimiter=";")
        writer.writeheader()
        writer.writerows(data)
    (OUT/"audit-06.json").write_text(json.dumps(dict(total=stats,rows=data),
                                    separators=(",",":"))+"\n",encoding="utf-8")
    print(stats)


if __name__=="__main__":
    series()
