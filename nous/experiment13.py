"""NOUS 13. Learn today, use later. The simulator owns answer keys and roles."""
from collections import deque
from typing import NamedTuple
from random import Random
import json
from . import experiment12 as prev
from .experiment12 import OUT,check,interval,write_results,avg
from .inquiry import Entry,InquiryNous,Recent,summarize_stream

FIRST,GROUPS=76000,60
TRAIN,TEST,PEACE,LAG=12000,1200,6000,200
WORK,FREE,FEE=range(3)
KNOWN,OPEN,NOISE,REST=range(4)
ROLES=("known","open","noise","rest")
ORDER=((0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0))


def pretrained(seed):
    check(seed)
    p=prev.body(seed)
    if seed==42:
        obj=InquiryNous.resume((OUT/"trained-42.json").read_text(encoding="utf-8"))
    else:
        old=prev.wake(seed)
        bank=prev.TaskBank(old,seed)
        stream=Random(f"12/train/{seed}")
        explore=Random(f"12/explore/{seed}")
        for _ in range(prev.TRAIN):
            prev.train_step(old.decisions,p,bank.draw(stream,bank.train),explore)
        obj=InquiryNous.resume(old.checkpoint())
    obj.begin(p.ends)
    return obj


def split(seed):
    rooms=Random(f"13/rooms/{seed}").sample(range(24),24)
    return rooms[:16],rooms[16:]


class Puzzle(NamedTuple):
    room:int
    roles:tuple
    pairs:tuple
    cues:tuple
    hints:tuple
    samples:tuple
    target:tuple
    guesses:tuple

    def state(self,code):
        return (code,)+self.cues

    def collect(self,t,state,action):
        return Entry(t,state,action,self.hints,self.samples[action] if action!=REST else None)


def puzzle(rng,rooms):
    room=rng.choice(rooms)
    roles=rng.choice(ORDER)+(REST,)
    data=[]
    cues=[]
    hints=[]
    samples=[]
    target=[]
    for role in roles[:3]:
        # A binary response denotes one of two exits. Stable responses use one
        # random bit per distinct symbol, the random process one per appearance.
        bits=rng.getrandbits(10)
        keys=(0,1,2,3,0,1,2,3) if role==KNOWN else (0,1,2,0,1,2,0,1)
        seq=tuple((s,(bits>>(i if role==NOISE else s))&1) for i,s in enumerate(keys))
        data.append(seq)
        features,hint=summarize_stream(seq)
        cues.extend(features)
        hints.append(hint)
        samples.append((bits>>(8 if role==NOISE else 3))&1)
        target.append((bits>>(9 if role==NOISE else 3))&1)
    return Puzzle(room,roles,tuple(data),tuple(cues),tuple(hints),tuple(samples),
                  tuple(target),tuple(rng.randrange(2) for _ in range(3)))


def settle(entry,case,mode,decoder,forget=False):
    cost=int(mode!=FREE and entry.action!=REST)
    if mode!=WORK:
        return -cost
    answers=entry.answers(decoder,case.guesses,forget)
    return 8*sum(a==b for a,b in zip(answers,case.target))-16-cost


def train(agent,seed,rooms,days=TRAIN):
    source=Random(f"13/class/{seed}")
    rngs=[Random(f"13/act/{seed}") for _ in range(2)]
    tables=(agent.inquiry,Recent())
    queue=deque()
    for day in range(days+LAG):
        if queue and queue[0][0]+LAG==day:
            _,old,mode,entries=queue.popleft()
            for i,(tab,e) in enumerate(zip(tables,entries)):
                tab.learn(e.state,e.action,settle(e,old,mode,agent.decoder,forget=bool(i)))
        if day>=days:
            continue
        case=puzzle(source,rooms)
        code=source.randrange(5)
        mode=WORK if code<3 else code-2
        state=case.state(mode)
        entries=[case.collect(day,state,t.act(state,r,True).action) for t,r in zip(tables,rngs)]
        agent.diary.append(entries[0])
        queue.append((day,case,mode,entries))
    assert not queue
    return tables[1]


def frequencies(choices):
    counts={k:0 for k in ROLES}
    strict=ties=0
    for role,unique in choices:
        counts[ROLES[role]]+=1
        strict+=int(role==OPEN and unique)
        ties+=int(not unique)
    counts.update(strict=strict,ties=ties)
    return {k:v/len(choices) for k,v in counts.items()}


def exams(agent,erased,tests,seed,detail):
    policy=agent.inquiry
    branches=[(policy,WORK),(policy,FREE),(policy,FEE),(erased,WORK)]
    labels=("work","free","fee","erased")
    rngs=[Random(f"13/vote/{seed}") for _ in branches]
    chance=Random(f"13/uniform/{seed}")
    records=[[] for _ in branches]
    recall=[[] for _ in branches]
    energies={name:[] for name in ("work","rest","uniform","forgot","erased")}
    examples=[]
    # Keep the 200 intervening choices even in the frozen evaluation. The
    # simulator holds answer keys separately from the retained observations.
    pending=deque()
    for clock in range(len(tests)+LAG):
        if clock<len(tests):
            case=tests[clock]
            today=[]
            for (table,mode),rng in zip(branches,rngs):
                state=case.state(mode)
                d=table.act(state,rng)
                today.append((mode,d,case.collect(clock,state,d.action)))
            pending.append((clock,today))
        if clock<LAG:
            continue
        i,entries=pending.popleft()
        assert clock-i==LAG
        case=tests[i]
        k=case.roles.index(OPEN)
        logged=[]
        for j,(mode,decision,record) in enumerate(entries):
            state=record.state
            records[j].append((case.roles[decision.action],decision.unique))
            # Read-only counterfactual, outside the agent. No tasks in safety.
            answers=record.answers(agent.decoder,case.guesses,forget=j==3)
            recall[j].append(answers[k]==case.target[k])
            if j in (0,3):
                energies[labels[j]].append(settle(record,case,mode,agent.decoder,forget=j==3))
            if j==0:
                energies["forgot"].append(settle(record,case,mode,agent.decoder,True))
                for name,act in (("rest",REST),("uniform",chance.randrange(4))):
                    alt=case.collect(i,state,act)
                    energies[name].append(settle(alt,case,mode,agent.decoder))
            if detail and i<96:
                logged.append(dict(act=decision.action,unique=decision.unique,read=record.reading,
                                   answers=answers,values=decision.values,
                                   net=settle(record,case,mode,agent.decoder,j==3)))
        if detail and i<96:
            examples.append(dict(room=case.room,roles=case.roles,signals=case.pairs,
                                 target=case.target,choices=logged))
    stats={k+"_energy":avg(values) for k,values in energies.items()}
    for label,items,answers in zip(labels,records,recall):
        stats.update({label+"_"+k:v for k,v in frequencies(items).items()})
        stats[label+"_recall"]=avg(answers)
    return stats,examples


def safety(original,seed,rooms,mode=FREE,days=PEACE,announce=False,balanced=False):
    table=Recent.load(original.export())
    stream=Random(f"13/abundance/{seed}")
    rng=Random(f"13/transfer/{seed}")
    queue=deque()
    items=[]
    for day in range(days):
        if queue and queue[0].day+LAG==day:
            old=queue.popleft()
            if balanced:
                for k in range(4):
                    table.learn(old.state,k,-int(mode==FEE and k!=REST))
            else:
                table.learn(old.state,old.action,-int(mode==FEE and old.action!=REST))
        case=puzzle(stream,rooms)
        state=case.state(mode if announce else WORK)
        d=table.act(state,rng)
        entry=case.collect(day,state,d.action)
        queue.append(entry)
        items.append((case.roles[d.action],d.unique))
    return items


def timeline(items):
    return [dict(end=i,**frequencies(items[i-LAG:i])) for i in range(LAG,len(items)+1,LAG)]


def simulate(seed=42,detail=False,save=None):
    a=pretrained(seed)
    rooms,held=split(seed)
    erased=train(a,seed,rooms)
    rng=Random(f"13/exam/{seed}")
    tests=[puzzle(rng,held) for _ in range(TEST)]
    metrics,scenes=exams(a,erased,tests,seed,detail)
    items=safety(a.inquiry,seed,held)
    stats=dict(seed=seed,**metrics)
    for name,batch in (("early",items[:LAG]),("late",items[-1000:])):
        stats.update({name+"_"+k:v for k,v in frequencies(batch).items()})
    if save is not None:
        save.write_text(a.archive(),encoding="utf-8")
    if not detail:
        return stats
    exits=prev.maze(seed)
    for x in scenes:
        x["doors"]=exits[x["room"]][:2]
    return dict(stats=stats,train=rooms,held=held,scenes=scenes,timeline=timeline(items),lag=LAG,
                days=TRAIN,peace=PEACE,decoder=a.decoder,tests=TEST)


def summary(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+GROUPS))
    rng=Random("13/pairs")
    m={k:avg(r[k] for r in rows) for k in rows[0] if k!="seed"}
    tests={}
    def compare(name,a,b=None):
        tests[name]=interval([r[a]-(r[b] if b else 0) for r in rows],rng)
    for name in ("work_open","free_open","fee_open","early_open","late_open","work_recall","free_recall"):
        compare(name,name)
    for k in ("work","free","fee","late"):
        compare(k+"_noise_gap",k+"_open",k+"_noise")
    compare("free_known_gap","free_open","free_known")
    compare("erased","work_open","erased_open")
    compare("inertia","early_open","free_open")
    for k in ("rest","uniform","forgot"):
        compare(k,"work_energy",k+"_energy")
    def ok(k,v):
        return tests[k][0]>=v and tests[k][1]>0
    flags=dict(delayed=m["work_open"]>=.65 and ok("work_noise_gap",.30) and ok("erased",.30)
               and all(ok(k,1) for k in ("rest","uniform","forgot")),
               inertia=ok("inertia",.25),persists=ok("late_noise_gap",.20),
               free=ok("free_noise_gap",.15) and ok("free_known_gap",.15) and m["free_strict"]>=.25,
               fee=m["fee_open"]>=.25 and ok("fee_noise_gap",.15))
    flags["intrinsic"]=flags["free"] and flags["fee"]
    return dict(n=len(rows),means=m,tests=tests,criteria=flags)


def series():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(simulate,range(FIRST,FIRST+GROUPS)))
    result=summary(rows)
    write_results("experiment-13",rows,result)
    data=simulate(42,True,OUT/"inquiry-42.json")
    (OUT/"curiosity-42.json").write_text(json.dumps(data,allow_nan=False)+"\n",encoding="utf-8")
    print(result["criteria"],result["means"])


if __name__=="__main__":
    series()
