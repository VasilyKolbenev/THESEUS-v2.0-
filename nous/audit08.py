"""NOUS 08. Matched observation masks and a single historical intervention."""
import json
from random import Random
from statistics import mean
from .individual import Memory,compare,compressed,GOOD,BAD
from .experiment08 import (batteries,event,live,answer,signature,evaluate,mismatch,
                           N,TOTAL,OUT,write_data)

FIRST=67000
COUNT=40
ARMS=("full","active","yoked")


class Learner:
    def __init__(self,m):
        self.beliefs=m.beliefs.copy()
        self.tallies=[[n,a,n,b] for n,a,b in m.counts]

    action=Memory.action

    def observe(self,j,need,failed,seen):
        n,a,k,b=self.tallies[j]
        n+=1
        a+=need
        if seen:
            k+=1
            b+=failed
        self.tallies[j]=[n,a,k,b]
        self.beliefs[j]=((1+a)/(2+n),(1+b)/(2+k))


def run(m,tape,arm,provided=None):
    if arm not in ARMS or (arm=="yoked" and (provided is None or len(provided)!=len(tape))):
        raise ValueError("invalid arm")
    agent=Learner(m)
    mask=bytearray()
    for i,(p,need,failed) in enumerate(tape):
        j=i%8
        decision=agent.action(j,p)
        if arm=="full":
            exposed=True
        elif arm=="active":
            exposed=decision==1 or (decision==3 and need)
        else:
            exposed=provided[i]
        mask.append(exposed)
        agent.observe(j,need,failed,exposed)
    return agent,mask


def check(seed):
    gallery,exam,used=batteries(seed)
    minds=[Memory() for _ in range(N)]
    for j,m in enumerate(minds):
        r=Random(f"08/life/{seed}/{j}")
        live(m,[event(r,used) for _ in range(256)])
    known=[answer(m,gallery) for m in minds]
    galleries=[[signature(z,hidden) for z in known] for hidden in (False,True)]
    rng=Random(f"08/shared/{seed}")
    tape=[event(rng,used) for _ in range(8192)]
    pairing=Random(f"08/yoke/{seed}").sample(range(N),N)
    links=[None]*N
    for i,j in zip(pairing[::2],pairing[1::2]):
        links[i],links[j]=j,i
    histories=minds[0].episodes.copy()
    u,v,f=histories[-1]
    histories[-1]=(u,v,not f)
    twin=Memory.from_episodes(histories)
    result=dict(seed=seed,early=mismatch(answer(minds[0],exam),answer(twin,exam))/TOTAL)
    masks=None
    for arm in ARMS:
        outputs=[run(m,tape,arm,masks[links[j]] if arm=="yoked" else None)
                 for j,m in enumerate(minds)]
        if arm=="active":
            masks=[x[1] for x in outputs]
        answers=[answer(z,exam) for z,_ in outputs]
        ev=evaluate(galleries,answers)
        for key in ("id","spread","style"):
            result[arm+"_"+key]=ev[key]
        result[arm+"_exposures"]=sum(sum(mask) for m,mask in outputs)
        if arm!="yoked":
            other,_=run(twin,tape,arm)
            identical,_=run(Memory.from_episodes(minds[0].episodes),tape,arm)
            assert answers[0]==answer(identical,exam)
            result[arm+"_twin"]=mismatch(answers[0],answer(other,exam))/TOTAL
    assert result["active_exposures"]==result["yoked_exposures"]
    return result


def numeric():
    failed=[]
    total=exact_errors=rounded_errors=0
    for seed in range(66000,66040):
        _,exam,used=batteries(seed)
        for j in range(N):
            m=Memory()
            r=Random(f"08/life/{seed}/{j}")
            live(m,[event(r,used) for _ in range(256)])
            counts=compressed(m.episodes)
            for k,(q,risk) in enumerate(counts):
                for i,(c,b,s) in enumerate(exam):
                    primary=compare(*m.beliefs[k],(c,b,s))
                    same=(GOOD[0]+q*(BAD[0]-GOOD[0]),GOOD[c]+q*risk*(BAD[c]-GOOD[c]),
                          GOOD[c+b],(1-q)*GOOD[s]+q*((1-risk)*GOOD[s+c]+risk*BAD[s+c]))
                    rearranged=((1-q)*GOOD[0]+q*BAD[0],
                                (1-q*risk)*GOOD[c]+q*risk*BAD[c],GOOD[c+b],
                                (1-q)*GOOD[s]+q*(1-risk)*GOOD[s+c]+q*risk*BAD[s+c])
                    act=primary.index(min(primary))
                    total+=1
                    exact_errors+=act!=same.index(min(same))
                    if act!=rearranged.index(min(rearranged)):
                        failed.append(dict(seed=seed,agent=j,slot=k,question=i,
                                      difference=sorted(primary)[1]-min(primary)))
                    best=lambda values:min(range(4),key=lambda a:round(values[a],12))
                    rounded_errors+=best(primary)!=best(rearranged)
    return dict(total=total,exact_errors=exact_errors,rounded_errors=rounded_errors,failed=failed)


def summarize(rows):
    n=len(rows)
    rng=Random("08/audit/ci")
    samples=[rng.choices(range(n),k=n) for _ in range(5000)]
    def ci(xs):
        bs=sorted(sum(map(xs.__getitem__,ids))/n for ids in samples)
        return [mean(xs),bs[125],bs[-126]]
    result=dict(n=n,means={k:mean(r[k] for r in rows) for k in rows[0] if k!="seed"})
    for alt in ("full","yoked"):
        for measure in ("id","spread","style"):
            result["vs_"+alt+"_"+measure]=ci([r["active_"+measure]-r[alt+"_"+measure] for r in rows])
    result["twins"]={k:sum(r[k]>0 for r in rows) for k in ("early","active_twin","full_twin")}
    return result


def series():
    data=[check(seed) for seed in range(FIRST,FIRST+COUNT)]
    stats=summarize(data)
    stats["numeric"]=numeric()
    write_data("audit-08",data)
    (OUT/"audit-08.json").write_text(json.dumps(stats,separators=(",",":"))+"\n",encoding="utf-8")
    print(stats["means"],stats["vs_yoked_spread"],stats["twins"],stats["numeric"])


if __name__=="__main__":
    series()
