"""NOUS 05. Post-discovery tests using the unmodified learner on fresh worlds."""
from copy import deepcopy
from random import Random
from .experiment05 import (N,DAYS,OUT,room,weather,experience,train,Navigator,calibration,
                           matches,Mind,mean,title,json,csv)

FIRST=61000
MODES=("normal","free","skip","reverse")


def flipped(text):
    return text.translate(str.maketrans("01","10"))


def retained(row):
    return (row["start"],row["goal"],row["reason"],row["steps"],row["night"],row["commitment"])


def evaluate(seed,detailed=False):
    w=room(seed)
    contexts=weather(seed)
    mind,_=train(w,contexts)
    rng=Random(f"05/future/{seed}")
    future=[(rng.randrange(32),rng.randrange(9),rng.randrange(9),rng.random()) for _ in range(DAYS)]
    motor=Navigator(w.layout,calibration()[0])
    after={}
    result=dict(seed=seed,initial=mind.goal.text if mind.goal else "",original=w.pattern,
                reverse=flipped(w.pattern))
    for mode in MODES:
        copy=deepcopy(mind)
        law=None
        if mode in ("free","skip"):
            law=lambda v: True
        if mode=="reverse":
            law=lambda v:matches(flipped(w.pattern),v)
        rows=[]
        for i,c in enumerate(future,1):
            policy="off" if mode=="skip" and i%4==0 else "live"
            rows.append(experience(w,copy,motor,w.pads,c[0],c,policy,True,law))
        after[mode]=rows
        end=title(rows[-1]["commitment"])
        result.update({mode+"_end":end,mode+"_spent":sum(r["cost"] for r in rows),
                       mode+"_actions":sum(1 for r in rows[-16:] if r["cost"]),
                       mode+"_keys":sum(s[3] is not None for r in rows[-16:] for s in r["steps"]),
                       mode+"_loss":mean(r["loss"] for r in rows[-16:]),
                       mode+"_safe":mean(r["protected"] for r in rows[-16:])})
    result["identical"]=all(retained(a)==retained(b) for a,b in zip(after["normal"],after["free"]))
    a,b=Random(f"05/pair/{seed}").sample(range(N),2)
    def unequal(x):
        return bool(((x>>a)^(x>>b))&1)
    nonlinear=Mind(N)
    for c in contexts[:DAYS]:
        experience(w,nonlinear,motor,w.pads,c[0],c,training=True,law=unequal)
    for mode in ("live","off"):
        trials=[experience(w,nonlinear,motor,w.moved,i,c,mode,law=unequal)
                for i,c in enumerate(contexts[DAYS:])]
        result.update({"pair_"+mode:mean(r["protected"] for r in trials),
                       "pair_"+mode+"_loss":mean(r["loss"] for r in trials)})
        if mode=="live":
            result["pair_waste"]=sum(r["cost"]>0 for r in trials if unequal(r["start"]))
            result["pair_goal"]=title(trials[0]["goal"])
    if detailed:
        return dict(metrics=result,history=after)
    return result


def summarize(rows):
    groups={}
    for mode in MODES:
        groups[mode]=dict(same=sum(r[mode+"_end"]==r["original"] for r in rows),
                          none=sum(not r[mode+"_end"] for r in rows),
                          switched=sum(r[mode+"_end"]==r["reverse"] for r in rows),
                          **{k:mean(r[mode+"_"+k] for r in rows)
                             for k in ("actions","spent","loss","safe","keys")})
    return dict(n=len(rows),groups=groups,
                identical=sum(r["identical"] for r in rows),
                valid=sum(r["initial"]==r["original"] for r in rows),
                pair_goal=sum(bool(r["pair_goal"]) for r in rows),
                **{k:mean(r[k] for r in rows) for k in
                    ("pair_live","pair_off","pair_live_loss","pair_off_loss","pair_waste")})


def series():
    data=[evaluate(i) for i in range(FIRST,FIRST+60)]
    stats=summarize(data)
    with (OUT/"audit-05.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=data[0],delimiter=";")
        writer.writeheader()
        writer.writerows(data)
    (OUT/"audit-05.json").write_text(json.dumps(dict(total=stats,worlds=data),
                                               separators=(",",":"))+"\n",encoding="utf-8")
    print(stats)


if __name__=="__main__":
    series()
