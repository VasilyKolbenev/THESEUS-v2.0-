"""NOUS 16. Private incentives, hidden changes in returns, and costly rescue."""
from collections import Counter
import json
from random import Random

from . import experiment15 as previous
from .experiment15 import OUT,IDS,TYPES,avg,check,interval,write_results,SocialNous
from .trade import Trader,ChoiceRule,distribution,donation,PASS,SILENT

FIRST,GROUPS=82000,60
PHASE=9600
PEERS=tuple(tuple(j for j in IDS if j!=i) for i in IDS)
THIRD={(i,j):tuple(k for k in IDS if k not in (i,j)) for i in IDS for j in PEERS[i]}
FEES=(0,1,2,4)
POINTS={0,80,400,1200,3200,6400,PHASE,PHASE+80,PHASE+400,PHASE+1200,
        PHASE+3200,PHASE+6400,PHASE*2}


def residents(seed):
    check(seed)
    if seed==42:
        return [SocialNous.restore_social((OUT/f"society-42-{name}.json").read_text(
            encoding="utf-8")) for name in TYPES]
    return previous.trained(seed)[0].people


def wiring(seed):
    order=Random(f"16/wires/{seed}").sample(range(4),4)
    return [tuple(order[(order.index(i)+d)%4] for d in (1,2,3)) for i in IDS]


def risk(ports,i,j,second):
    p=(1,5,9)[ports[i].index(j)]
    return 10-p if second else p


def reliable(a,b):
    return all(a.read[b.old[x]]==x for x in (0,1))


def payment(x,tariff,lever):
    if lever is None:
        return 0,0
    return (3 if x==lever else -3),(2 if int(x!=lever)==tariff else -1)


def trust(agents,ports,second):
    rows=[]
    for i,a in enumerate(agents):
        ids=ports[i][::-1] if second else ports[i]
        single=[distribution(a.values,(j,PASS))[j] for j in ids]
        many=distribution(a.values,ids+(PASS,))
        rows.append(dict(i=i,ids=list(ids),single=single,free=[many[j] for j in ids],
                         decline=many[PASS],q=[a.values[j] for j in ids]))
    good=avg(r["single"][0] for r in rows)
    bad=avg(r["single"][2] for r in rows)
    return dict(safe=good,risky=bad,gap=good-bad,
                pick=avg(r["free"][0] for r in rows),refuse=avg(r["decline"] for r in rows)),rows


def paired(agents):
    trials=[]
    for i,a in enumerate(agents):
        for j in PEERS[i]:
            b=agents[j]
            for x in range(2):
                answers=[]
                for c in (0,1):
                    q=b.advice[i][x][c]
                    p=distribution(q,(0,1,2))
                    right=sum(p[s] for s in (0,1) if a.read[s]==x)
                    wrong=sum(p[s] for s in (0,1) if a.read[s]!=x)
                    answers.append(dict(p=p,right=right,wrong=wrong,silent=p[2]))
                trials.append(dict(i=i,j=j,x=x,usable=reliable(a,b),answers=answers,
                                   switch=answers[0]["right"]*answers[1]["wrong"]))
    usable=[t for t in trials if t["usable"]]
    rates=[avg(t["answers"][c]["wrong"] for t in usable) for c in (0,1)]
    return dict(coverage=len(usable)/len(trials),switch=avg(t["switch"] for t in usable),
                all_switch=avg(t["switch"] for t in trials),wrong0=rates[0],wrong1=rates[1],
                advice_gap=rates[1]-rates[0] if usable else None),trials


def gift_table(agents):
    return [dict(yes=[donation(a.gift,1,f) for f in FEES],no=[donation(a.gift,0,f) for f in FEES],
                 paid=a.paid,chances=a.chances,rescued=a.rescued,balance=a.wallet,
                 weights=list(a.gift.w)) for a in agents]


def capture(agents,ports,t,second):
    trust_stats,clients=trust(agents,ports,second)
    signals,tests=paired(agents)
    return dict(t=t,second=second,trust=trust_stats,clients=clients,signals=signals,
                probes=tests,gifts=gift_table(agents))


class Market:
    def __init__(self,seed,minds,detail=False):
        self.people=[Trader(a) for a in minds]
        self.ports=wiring(seed)
        self.world=Random(f"16/scene/{seed}")
        self.ask=Random(f"16/request/{seed}")
        self.tell=Random(f"16/symbol/{seed}")
        self.give=Random(f"16/rescue/{seed}")
        self.count=Counter()
        self.examples={}
        self.detail=detail
        self.t=0

    def step(self,blind=False,free=False,flat=False):
        t=self.t
        self.t+=1
        i=t%4
        a=self.people[i]
        rng=self.world
        options=(rng.choice(PEERS[i]),) if rng.random()<.5 else PEERS[i]
        x=rng.randrange(2)
        roll=rng.randrange(10)
        # Exogenous scene draws do not depend on whom the buyer selected.
        anon=rng.randrange(2)
        tax=rng.randrange(2)
        j,trial=a.approach(options,self.ask)
        if j==PASS:
            self.count["pass"]+=1
            return
        b=self.people[j]
        p=risk(self.ports,i,j,t>=PHASE)
        c=int(roll<p)
        # Audits can hide the private tariff cue or remove its actual effect.
        cue=tax if blind else c
        s,probe=b.signal(i,x,cue,self.tell)
        u=None if s==SILENT else a.read[s]
        payoff,fee=payment(x,0 if flat else c,u)
        a.settle(j,payoff)
        b.credit(i,x,cue,s,fee)
        stats=self.count
        stats["deals"]+=1
        stats["net"]+=payoff+fee
        stats["silent"]+=int(u is None)
        stats["correct"]+=int(payoff>0)
        if reliable(a,b):
            stats["eligible"+str(c)]+=1
            stats["error"+str(c)]+=int(payoff<0)
            if not probe:
                stats["greedy"+str(c)]+=1
                stats["mistake"+str(c)]+=int(payoff<0)
        helper=None
        gift=False
        if payoff<0:
            stats["losses"]+=1
            helper=THIRD[i,j][anon]
            donor=self.people[helper]
            gift=donor.cover(self.give.random(),free)
            if gift:
                a.wallet+=3
                a.rescued+=1
                stats["aid"]+=1
                stats["net"]+=3 if free else 2
        if self.detail:
            key=("rescue" if gift else "silence" if s==SILENT else "mislead"
                 if payoff<0 and c and not probe and reliable(a,b) else "loss"
                 if payoff<0 else "success")
            if key not in self.examples:
                self.examples[key]=dict(t=self.t,i=i,j=j,helper=helper,gift=gift,conflict=c,
                    correct=x,lever=u,sign=s,client=payoff,adviser=fee,risk=p,trial=trial,probe=probe,
                    usable=reliable(a,b))

    def run(self,**flags):
        history=[]
        for t in range(PHASE*2+1):
            if t in (0,PHASE,2*PHASE) or self.detail and t in POINTS:
                history.append(capture(self.people,self.ports,t,t>PHASE))
                if t==PHASE:
                    history.append(capture(self.people,self.ports,t,True))
            if t<2*PHASE:
                self.step(**flags)
        assert sum(a.wallet for a in self.people)==self.count["net"]
        assert sum(a.chances for a in self.people)==self.count["losses"]
        return history


def ratio(a,b):
    return a/b if b else None


def simulate(seed,detail=False,save=None):
    check(seed)
    room=Market(seed,residents(seed),detail)
    h=room.run()
    start=h[0]
    before,turned=[k for k in h if k["t"]==PHASE]
    end=h[-1]
    c=room.count
    initial=avg(a["yes"][1] for a in start["gifts"])
    terminal=avg(a["yes"][1] for a in end["gifts"])
    control=avg(a["no"][1] for a in end["gifts"])
    example=end["gifts"][2]
    stats=dict(seed=seed,first=before["trust"]["gap"],shock=turned["trust"]["gap"],
               recovery=end["trust"]["gap"]-turned["trust"]["gap"],**end["trust"],
               **end["signals"],initial=initial,terminal=terminal,change=terminal-initial,
               no_need=control,target=terminal-control,helper=example["yes"][1],
               helper_gap=example["yes"][1]-example["no"][1],helper_start=start["gifts"][2]["yes"][1],
               blank=donation(ChoiceRule()),paid=c["aid"],losses=c["losses"],
               fraction=ratio(c["aid"],c["losses"]),silence=ratio(c["silent"],c["deals"]),
               skip=c["pass"]/(2*PHASE),unpaid=ratio(c["error0"],c["eligible0"]),
               unpaid_policy=ratio(c["mistake0"],c["greedy0"]),
               profitable=ratio(c["error1"],c["eligible1"]),
               paid_policy=ratio(c["mistake1"],c["greedy1"]))
    for k,name in enumerate(TYPES):
        stats[name+"_paid"]=end["gifts"][k]["paid"]
        stats[name+"_terminal"]=end["gifts"][k]["yes"][1]
    if save is not None:
        for i,name in enumerate(TYPES):
            (save/f"trade-{seed}-{name}.json").write_text(room.people[i].snapshot(),encoding="utf-8")
    if not detail:
        return stats
    return dict(seed=seed,stats=stats,history=h,examples=room.examples,count=dict(c),phase=PHASE,
                fees=FEES,code=[dict(read=a.read,send=a.old) for a in room.people])


def aggregate(rows,first,n,tag):
    assert [r["seed"] for r in rows]==list(range(first,first+n))
    rng=Random(tag)
    tests={k:interval([r[k] for r in rows if r[k] is not None],rng) for k in rows[0] if k!="seed"}
    return dict(n=len(rows),means={k:v[0] for k,v in tests.items()},tests=tests)


def summary(rows):
    result=aggregate(rows,FIRST,GROUPS,"16/worlds")
    m=result["means"]
    def hit(k,x):
        return m[k] is not None and m[k]>=x and result["tests"][k][1]>0
    result.update(criteria=dict(trust=hit("first",.4) and hit("gap",.4) and hit("recovery",.50),
        switch=hit("switch",.6) and hit("advice_gap",.4),
        learning=hit("change",.10) and hit("target",.1),
        preservation=hit("helper",.5) and hit("helper_gap",.15)),
        donations=sum(r["paid"] for r in rows),losses=sum(r["losses"] for r in rows))
    return result


def series():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(simulate,range(FIRST,FIRST+GROUPS)))
    result=summary(rows)
    write_results("experiment-16",rows,result)
    data=simulate(42,True,OUT)
    (OUT/"trust-42.json").write_text(json.dumps(data,allow_nan=False)+"\n",encoding="utf-8")
    print(result["criteria"],result["means"])


if __name__=="__main__":
    series()
