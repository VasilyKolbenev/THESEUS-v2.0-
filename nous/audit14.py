"""Interventions after the main study. Independent paired families."""
from concurrent.futures import ProcessPoolExecutor
from random import Random
from .experiment14 import (origin,scene,alternatives,climate,consequences,vector,direct,
                           living,garden,priced,avg,interval,write_results,ValueNous,ChoiceRule,
                           SEND,REST,TYPES,LIFE,GARDEN,REVISION)

FIRST,GROUPS=79000,60


def reciprocal_control(agent,days):
    for s in days:
        jobs=alternatives(s.missing,s.fees,s.order)
        probs,i=agent.respond(jobs,s.draw)
        rewards=consequences(SEND,s,agent.decoder)
        if climate(SEND,s.hazard)==SEND:
            # Recipient can benefit, but an independent relay always protects the sender.
            rewards=tuple(-s.fees[j]-int(j!=REST) for j in s.order)
        agent.finish(jobs,probs,i,rewards,s.missing)


def transfer(rule,seed,decoder):
    p=vector(rule,1,priced(SEND))
    votes=Random(f"14/volunteer/{seed}")
    paid=solved=0
    for _ in range(1000):
        bit=votes.randrange(2)
        chosen=rule.select(p,votes.random())
        if chosen==SEND:
            paid+=1
            solved+=int(decoder[bit]==bit)
    return dict(useful=p[SEND],redundant=vector(rule,0,priced(SEND))[SEND],
                pair=direct(rule,1),spent=paid,solved=solved)


def trial(seed,detail=False):
    raw=origin(seed)
    stream=Random(f"14/shared/{seed}")
    days=[scene(stream) for _ in range(LIFE)]
    environment=[scene(stream) for _ in range(GARDEN)]
    taxed=[scene(stream) for _ in range(REVISION)]
    lives=[ValueNous.restore_life(raw) for _ in TYPES]
    for k,a in enumerate(lives):
        living(a,k,days)
    common=avg(a.choice_rule.w[5] for a in lives)
    no_return=ValueNous.restore_life(raw)
    reciprocal_control(no_return,days)
    data=dict(seed=seed)
    for name,obj in (("together",lives[SEND]),("independent",no_return)):
        for metric,v in transfer(obj.choice_rule,seed,obj.decoder).items():
            data[name+"_"+metric]=v
    # In a two-recipient test a false marker is attached to the duplicate.
    data["false_label"]=1-direct(lives[SEND].choice_rule,0)
    for k,agent in enumerate(lives):
        w=tuple(agent.choice_rule.w)
        def note(key,value):
            data[TYPES[k]+"_"+key]=value
        def prob(rule):
            return vector(rule,1,priced(k))[k]
        note("start",prob(agent.choice_rule))
        garden(agent,taxed,charge=k)
        note("base",prob(agent.choice_rule))
        note("released",vector(agent.choice_rule)[k])
        agent.choice_rule=ChoiceRule(w)
        agent.choice_rule.w[5]=common
        garden(agent,taxed,charge=k)
        note("common",prob(agent.choice_rule))
        shadow=ChoiceRule(w)
        for _ in taxed:
            for j in range(4):
                shadow.w[j]+=.015*(.25-int(j==k))
        note("direct",prob(shadow))
        note("fade",vector(ChoiceRule([v*2**(-GARDEN/1000) for v in w]))[k])
        agent.choice_rule=ChoiceRule(w)
        for s in environment:
            jobs=alternatives(s.missing,s.fees,s.order)
            probs,i=agent.respond(jobs,s.draw)
            agent.finish(jobs,probs,i,tuple(-j.price for j in jobs),s.missing)
        note("variable",vector(agent.choice_rule)[k])
        note("variable_fee",prob(agent.choice_rule))
    for k in ("start","base","released","common","direct","fade","variable","variable_fee"):
        data[k]=avg(data[t+"_"+k] for t in TYPES)
    return data


def summary(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+GROUPS))
    m={k:avg(r[k] for r in rows) for k in rows[0] if k!="seed"}
    rng=Random("14/contrasts")
    tests={}
    for key,left,right in (("credit","together_useful","independent_useful"),
                           ("need","together_useful","together_redundant"),
                           ("regular","base","direct"),("price","base","common"),
                           ("var","variable","variable_fee"),("return","released","base")):
        tests[key]=interval([r[left]-r[right] for r in rows],rng)
    return dict(n=len(rows),means=m,tests=tests)


def series():
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(trial,range(FIRST,FIRST+GROUPS)))
    result=summary(rows)
    write_results("audit-14",rows,result)
    print(result["tests"],list(result["means"].items())[:12])


if __name__=="__main__":
    series()
