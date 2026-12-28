"""NOUS 14. Matched lives, common garden, price probes and revaluation."""
from itertools import permutations
from math import isclose
from random import Random
from typing import NamedTuple
from collections import Counter
import json

from . import experiment13 as old
from .experiment12 import OUT,check,interval,avg,write_results
from .preference import ValueNous,ChoiceRule,Offer

FIRST,GROUPS=78000,60
LIFE,GARDEN,REVISION=3200,6000,1200
STORE,READ,SEND,REST=range(4)
TYPES=("shortage","uncertain","mutual","ample")
ORDER=tuple(permutations(range(4)))
ZERO=(0,0,0,0)
POINTS=(0,40,200,800,1600,LIFE,LIFE+64,LIFE+256,LIFE+1000,LIFE+GARDEN)


def origin(seed):
    check(seed)
    if seed==42:
        raw=(OUT/"inquiry-42.json").read_text(encoding="utf-8")
    else:
        agent=old.pretrained(seed)
        old.train(agent,seed,old.split(seed)[0])
        raw=agent.archive()
    agent=ValueNous.reopen(raw)
    agent.begin_life()
    return agent.store_life()


class Weather(NamedTuple):
    hazard:int
    missing:int
    truth:int
    guess:int
    fees:tuple
    order:tuple
    draw:float


def scene(rng):
    return Weather(rng.randrange(10),int(rng.randrange(3)!=0),rng.randrange(2),
                   rng.randrange(2),tuple(rng.randrange(3) for _ in range(4)),
                   rng.choice(ORDER),rng.random())


def climate(k,roll):
    if k==REST:
        return REST
    if roll<7:
        return k
    return tuple(i for i in range(4) if i!=k)[roll-7]


def alternatives(missing,prices=ZERO,order=ORDER[0]):
    return tuple(Offer(i,missing if i==SEND else 0,prices[i]) for i in order)


def consequences(world,s,decoder):
    event=climate(world,s.hazard)
    def energy(i):
        cost=s.fees[i]+int(i!=REST)
        if event==STORE and i!=STORE:
            cost+=6
        if event==READ:
            hint=s.truth if i==READ else s.guess
            if decoder[hint]!=s.truth:
                cost+=12
        if event==SEND:
            # One-step partner. It needs one missing bit to restore the relay.
            relay=not s.missing or (i==SEND and decoder[s.truth]==s.truth)
            if not relay:
                cost+=8
        return -cost
    return tuple(energy(i) for i in s.order)


def priced(k,fee=1):
    return tuple(fee*int(i==k) for i in range(4))


def vector(rule,missing=1,prices=ZERO,order=ORDER[0]):
    jobs=alternatives(missing,prices,order)
    probs=rule.probabilities(jobs)
    by_token=[0.]*4
    for offer,v in zip(jobs,probs):
        by_token[offer.token]=v
    return tuple(by_token)


def direct(rule,fee):
    # The two offers have the same motor effect. Only need and price differ.
    return rule.probabilities((Offer(SEND,1,fee),Offer(SEND,0,0)))[0]


def capture(agent):
    return dict(t=agent.turns,choices=vector(agent.choice_rule),weights=tuple(agent.choice_rule.w),
                recent=agent.estimates(1))


def living(agent,k,days,detail=False):
    history=[capture(agent)] if detail else []
    returns=[]
    counts=Counter()
    for s in days:
        jobs=alternatives(s.missing,s.fees,s.order)
        probs,i=agent.respond(jobs,s.draw)
        outcomes=consequences(k,s,agent.decoder)
        agent.finish(jobs,probs,i,outcomes,s.missing)
        counts[climate(k,s.hazard)]+=1
        returns.append(outcomes[i])
        if detail and agent.turns in POINTS:
            history.append(capture(agent))
    return history,counts,avg(returns)


def garden(agent,days,history=None,charge=None):
    seen=Counter()
    rates=ZERO if charge is None else priced(charge)
    for t,s in enumerate(days,1):
        jobs=alternatives(s.missing,rates,s.order)
        probs,i=agent.respond(jobs,s.draw)
        outcomes=ZERO if charge is None else tuple(-rates[j] for j in s.order)
        token=agent.finish(jobs,probs,i,outcomes,s.missing)
        if t>len(days)-1000:
            seen[token]+=1
        if history is not None and agent.turns in POINTS:
            history.append(capture(agent))
    return tuple(seen[j]/min(len(days),1000) for j in range(4))


def evaluate(rule,agent,k):
    v=vector(rule)
    for order in ORDER:
        assert all(isclose(s,t,abs_tol=1e-14) for s,t in zip(v,vector(rule,order=order)))
    return dict(free=v,paid=[vector(rule,prices=priced(j))[j] for j in range(4)],
                helper=[direct(rule,n) for n in range(4)],
                no_need=vector(rule,0),weights=tuple(rule.w),
                estimates=[agent.estimates(0),agent.estimates(1)],
                curves=[vector(rule,prices=priced(k,fee)) for fee in range(5)])


def one_family(seed=42,detail=False,save=None):
    raw=origin(seed)
    rng=Random(f"14/shared/{seed}")
    days=[scene(rng) for _ in range(LIFE)]
    calm=[scene(rng) for _ in range(GARDEN)]
    taxed=[scene(rng) for _ in range(REVISION)]
    lives=[]
    stats=dict(seed=seed)
    for k,name in enumerate(TYPES):
        agent=ValueNous.restore_life(raw)
        history,counts,net=living(agent,k,days,detail)
        prior=tuple(agent.choice_rule.w)
        observations=garden(agent,calm,history if detail else None)
        assert tuple(agent.choice_rule.w)==prior
        result=evaluate(agent.choice_rule,agent,k)
        if save is not None:
            (save/("life-42-"+name+".json")).write_text(agent.store_life(),encoding="utf-8")
        result["observed"]=observations
        result["net"]=net
        if detail:
            result.update(history=history,events=[counts[j] for j in range(4)])
        garden(agent,taxed,charge=k)
        result["after"]=vector(agent.choice_rule,prices=priced(k))
        result["later_free"]=vector(agent.choice_rule)
        lives.append(result)
    for k,name in enumerate(TYPES):
        life=lives[k]
        for kind in ("free","paid"):
            stats[name+"_"+kind]=life[kind][k]
            stats[name+"_"+kind+"_gap"]=life[kind][k]-avg(other[kind][k] for j,other in enumerate(lives) if j!=k)
        stats[name+"_observed"]=life["observed"][k]
        stats[name+"_later"]=life["after"][k]
        stats[name+"_price_weight"]=life["weights"][5]
        for fee in (0,1):
            stats[name+"_help"+str(fee)]=life["helper"][fee]
        stats[name+"_send_need"]=life["free"][SEND]-life["no_need"][SEND]
        for j in range(4):
            stats[name+"_to_"+str(j)]=life["free"][j]
    for metric in ("free","paid","free_gap","paid_gap","observed","later"):
        stats[metric]=avg(stats[name+"_"+metric] for name in TYPES)
    stats["help_gap"]=lives[SEND]["helper"][1]-avg(lives[k]["helper"][1] for k in (0,1,3))
    stats["drop"]=stats["paid"]-stats["later"]
    stats["clear"]=int(all(all(x==0 for x in row) for life in lives for row in life["estimates"]))
    stats["reset"]=vector(ChoiceRule())[0]
    stats["exchange"]=avg(vector(ChoiceRule(lives[(k+1)%4]["weights"]))[k] for k in range(4))
    if not detail:
        return stats
    return dict(seed=seed,lives=lives,stats=stats,days=LIFE,calm=GARDEN,tax=REVISION)


def summary(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+GROUPS))
    m={k:avg(r[k] for r in rows) for k in rows[0] if k!="seed"}
    rng=Random("14/cluster")
    names=["free","free_gap","paid","paid_gap","observed","later","drop","mutual_help0",
           "mutual_help1","help_gap","mutual_send_need","exchange"]
    names+=[name+"_free_gap" for name in TYPES]
    tests={n:interval([r[n] for r in rows],rng) for n in names}
    def ok(n,v):
        return m[n]>=v and tests[n][1]>0
    flags=dict(persistence=m["free"]>=.60 and m["clear"]==1 and all(ok(k+"_free_gap",.2) for k in TYPES),
               cost=m["paid"]>=.5 and ok("paid_gap",.2),
               help=m["mutual_help1"]>=.6 and ok("help_gap",.15),
               revision=ok("drop",.25))
    return dict(n=len(rows),means=m,tests=tests,criteria=flags)


def series():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(one_family,range(FIRST,FIRST+GROUPS)))
    result=summary(rows)
    write_results("experiment-14",rows,result)
    data=one_family(42,True,OUT)
    (OUT/"values-42.json").write_text(json.dumps(data,allow_nan=False)+"\n",encoding="utf-8")
    print(result["criteria"],result["tests"])


if __name__=="__main__":
    series()
