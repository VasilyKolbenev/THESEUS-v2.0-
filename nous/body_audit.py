"""Exploratory analysis added after observing spurious certainty on the null control.
Replay the SAME selected probes under a third hypothesis: neither sensor is informative.
No changes to the learner or to the original experiment.
"""
from pathlib import Path
import json
from .body_world import paired, sense, world


def alternatives(pair,probes):
    if not pair:
        return [],None
    # Relative to independent, equiprobable sensor readings, on each probe
    # only the candidate we pressed has a changed likelihood.
    w=[1.,1.,1.]
    history=[]
    for r in probes:
        k=pair.index(r["node"])
        w[k]*=1.8 if r["load"]==r["sensed"] else .2
        history.append([x/sum(w) for x in w])
    final=history[-1]
    result=final.index(max(final)) if max(final)>=.9 else None
    return history,result


def counts():
    return dict(correct=0,wrong=0,unknown=0,no_pair=0)


def audit(first,n):
    results={name:dict(binary=counts(),with_null=counts()) for name in ("feedback","null")}
    for seed in range(first,first+n):
        w=world(seed)
        for flipped in (False,True):
            trace,src=paired(w,"active",flipped)
            for name in results:
                null=name=="null"
                pair,probes,binary=sense(seed,trace,src,null)
                scores=results[name]
                if not pair or set(pair)!={w.victim,w.copy}:
                    for m in scores.values():
                        m["no_pair"]+=1
                    continue
                _,third=alternatives(pair,probes)
                scores["binary"]["unknown" if binary is None else "correct" if not null and binary==src else "wrong"]+=1
                answer=2 if null else pair.index(src)
                scores["with_null"]["unknown" if third is None else "correct" if third==answer else "wrong"]+=1
    return dict(first=first,last=first+n-1,worlds=2*n,**results)


if __name__=="__main__":
    result={"initial":audit(42000,300),"fresh":audit(43000,300)}
    s=json.dumps(result,indent=2)
    (Path(__file__).resolve().parents[1]/"results"/"body-audit.json").write_text(s+"\n",encoding="utf-8")
    print(s)
