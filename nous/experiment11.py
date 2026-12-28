"""NOUS 11. Environment, waking evaluation, source challenges, paired trial."""
from collections import deque
from functools import lru_cache
from statistics import mean
from random import Random
import csv,json
from .experiment10 import branch
from .experiment09 import world
from .experiment05 import OUT,night
from .intention import matches
from .dream_agent import DreamNous
from .dreaming import (Trace,Monitor,consolidate,controls,catalog,
                       path,spans,rebuild,ARMS,COUNT,WIDTH)

N=24
FIRST=72000
GROUPS=60
MODES=ARMS+("search",)
CHALLENGES=("free","paired","smooth","none","clone")


def check(seed):
    if type(seed) is not int or not 0<=seed<=999999:
        raise ValueError("world")


def maze(seed):
    rng=Random(f"11/graph/{seed}")
    ring=rng.sample(range(N),N)
    links=[None]*N
    for i,room in enumerate(ring):
        first=ring[(i+1)%N]
        others=rng.sample([j for j in ring if j not in (first,room)],2)
        links[room]=tuple(rng.sample([first]+others,3))
    return tuple(links)


@lru_cache(maxsize=2)
def prior(seed):
    return branch(seed,"trained",stop=240)[1].snapshot()


def day(seed,graph):
    # Continue the same agent. Only the simulator owns the signal code.
    a=DreamNous.load_snapshot(prior(seed))
    b,tags,wire,sign,law,old=world(seed)
    codes=Random(f"10/context/{seed}")
    active=codes.sample(range(6),6)[2:4]
    maps=[codes.sample(range(3),3) for _ in range(6)]
    rng=Random(f"11/life/{seed}")
    poses=Random(f"11/entry/{seed}")
    starts=[(r,k) for r in range(N) for k in range(3)]
    episodes=[]
    tick=240
    for root,entry in poses.sample(starts,COUNT)+poses.sample(starts,COUNT):
        room=root
        scene=[]
        shade=rng.randrange(4)
        for j in range(WIDTH):
            tick+=1
            if j and rng.random()>=.70:
                shade=rng.randrange(4)
            setting=rng.randrange(16)
            y=rng.randrange(3)
            signals=[]
            for i in range(6):
                guess=y if rng.random()<.9 else (y+rng.randint(1,2))%3
                x=maps[i][guess] if i==active[setting&1] else rng.randrange(3)
                signals.append((x,4*shade+rng.randrange(4)))
            a.start_cycle(tick,old[223][1],setting,"open")
            for _ in range(6):
                cues=tuple(rng.choices([-1,1],k=3))
                command=a.motor(cues)
                motion=[(command if i==b[1] else cues)[wire[i]]*sign[i]*
                        (-1 if rng.random()<.1 else 1) for i in range(3)]
                a.perceive(motion)
            a.attend(signals,"trained",rng.randrange(6))
            decision=a.turn
            door=entry if j==0 else max(range(3),key=decision["p"].__getitem__)
            slot=a.workspace.slot
            dest=graph[room][door]
            scene.append(Trace(room,door,dest,slot.token//4))
            ok=matches(law,decision["setting"])
            levels=[night(100-decision["cost"],ok and (i!=y or
                    (decision["port"]==i and decision["action"]=="note")),
                    rng.randrange(9),rng.randrange(9)) for i in range(3)]
            a.finish_cycle(y,[sum(item[k] for item in levels)/3 for k in (0,1)])
            room=dest
        episodes.append(tuple(scene))
    a.absorb(episodes)
    return a.episodes,a


def shortest(graph,start):
    paths={start:(start,)}
    queue=deque([start])
    while queue:
        i=queue.popleft()
        for v in graph[i]:
            if v not in paths:
                paths[v]=paths[i]+(v,)
                queue.append(v)
    return paths


def remembered(episodes):
    # Graph control knows only visited edges. The experimenter alone sees the true map.
    data=catalog(episodes)
    return tuple(tuple(data[i][k][0].end for k in range(3)) for i in range(len(data)))


def travel(graph,plan,i,goal):
    route=[i]
    while i!=goal and len(route)<=len(graph):
        k=plan.choose(i,goal)
        if k is None: break
        i=graph[i][k]
        route.append(i)
        if i in route[:-1]: break
    return tuple(route)


def questions(graph,episodes,dreams,plans):
    known=set().union(*(spans(s) for s in episodes))
    rehearsal=set().union(*(spans(s) for s in dreams))
    baseline=remembered(episodes)
    tasks=[]
    for i in range(N):
        answers=shortest(graph,i)
        bfs=shortest(baseline,i)
        for g,optimal in answers.items():
            if len(optimal)<4 or (i,g) in known: continue
            routes={k:travel(graph,p,i,g) for k,p in plans.items()}
            routes["search"]=bfs[g]
            solved=[k for k in MODES if routes[k][-1]==g]
            exact=[k for k in solved if len(routes[k])==len(optimal)]
            tasks.append(dict(start=i,goal=g,seen=(i,g) in rehearsal,best=optimal,
                              routes=routes,solved=solved,exact=exact))
    return tasks


def colors(scene):
    return tuple(x.shade for x in scene)


def pack(scene):
    return dict(rooms=path(scene),doors=[x.door for x in scene],shades=colors(scene))


def attribution(episodes,dreams,entropy,detail,monitor=None):
    cal,real=episodes[:COUNT],episodes[COUNT:]
    model=monitor or Monitor.learn(cal)
    r=Random(f"11/test/{entropy}")
    rebuilt=[rebuild(cal,s,r) for s in real]
    smoothed=[tuple(Trace(x.room,x.door,x.end,c) for x,c in
                    zip(seq,model.imagined_context(len(seq),r),strict=True)) for seq in rebuilt]
    samples=dict(free=dreams,paired=rebuilt,smooth=smoothed,none=rebuilt,clone=real)
    stats=dict(continuous=model.continuous,independent=model.independent)
    gallery={}
    for name,batch in samples.items():
        items=[]
        for scenes,actual in ((real,True),(batch,False)):
            for idx,s in enumerate(scenes):
                trace=colors(s) if name!="none" else ()
                score=model.assess(trace)
                vote=.5 if score==.5 else float(score>.5)
                item=dict(actual=actual,score=score,vote=vote)
                if detail:
                    item.update(pack(s),pair=idx)
                    if name=="none": item["shades"]=()
                items.append(item)
        stats[name+"_real"]=mean(v["vote"] for v in items if v["actual"])
        stats[name+"_fake"]=mean(v["vote"] for v in items if not v["actual"])
        stats[name+"_acc"]=(1+stats[name+"_real"]-stats[name+"_fake"])/2
        if detail:
            r.shuffle(items)
            gallery[name]=items
    return stats,gallery


def examine(seed=42,detail=False):
    check(seed)
    graph=maze(seed)
    episodes,agent=day(seed,graph)
    # No hidden graph, tasks, monitor test scenes, future sensors or original
    # world seed in the night call. Randomness is from a distinct stream.
    entropy=Random(f"11/sleep/{seed}").getrandbits(64)
    dreams=agent.rehearse(entropy)
    plans,orders=controls(episodes,entropy,dreams,agent.navigation)
    assert remembered(episodes)==graph
    tasks=questions(graph,episodes,dreams,plans)
    transfer=[q for q in tasks if not q["seen"]]
    history=set(map(path,episodes))
    fresh=[path(d) not in history for d in dreams]
    stats=dict(seed=seed,novel=mean(fresh),distinct=len(set(map(path,dreams))),
               tests=len(tasks),transfer=len(transfer))
    for k in MODES:
        stats[k+"_exact"]=mean(k in x["exact"] for x in tasks)
        stats[k+"_solved"]=mean(k in x["solved"] for x in tasks)
        stats[k+"_transfer"]=mean(k in x["exact"] for x in transfer)
    recognition,gallery=attribution(episodes,dreams,entropy,detail,agent.monitor)
    stats.update(recognition)
    if not detail: return stats
    ancestors={id(x):(n,j) for n,s in enumerate(episodes) for j,x in enumerate(s)}
    return dict(stats=stats,graph=graph,questions=tasks,real=[pack(x) for x in episodes],
                dreams=[dict(**pack(s),fresh=b,parents=[ancestors[id(x)] for x in s])
                        for b,s in zip(fresh,dreams)],gallery=gallery,
                updates={k:p.updates for k,p in plans.items()},days=len(agent.journal),
                messages=len(agent.workspace.archive))

def summary(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+GROUPS))
    rng=Random("11/cluster/bootstrap")
    draws=[rng.choices(range(GROUPS),k=GROUPS) for _ in range(5000)]
    def ci(a,b=None):
        xs=[r[a]-(r[b] if b else 0) for r in rows]
        bs=sorted(sum(map(xs.__getitem__,ids))/GROUPS for ids in draws)
        return [mean(xs),bs[125],bs[-126]]
    m={k:mean(r[k] for r in rows) for k in rows[0] if k!="seed"}
    tests={k:ci("dream_exact",k+"_exact") for k in ("rest","replay","shuffle","search")}
    tests.update({k:ci(k+"_acc") for k in CHALLENGES})
    tests.update(novel=ci("novel"),transfer=ci("dream_transfer","replay_transfer"))
    def passed(k,x): return tests[k][0]>=x and tests[k][1]>0
    flags=dict(novel=m["novel"]>.75,improvement=passed("rest",.10),
               specific=passed("replay",.02) and passed("shuffle",.02),
               source=all(tests[k][0]>=.70 and tests[k][1]>.5 for k in ("free","paired")))
    return dict(n=len(rows),means=m,tests=tests,criteria=flags)


def series():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(examine,range(FIRST,FIRST+GROUPS)))
    result=summary(rows)
    with (OUT/"experiment-11.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    for name,obj in (("experiment-11",result),("dreams-42",examine(42,True))):
        (OUT/(name+".json")).write_text(json.dumps(obj,separators=(",",":"),allow_nan=False)+"\n",encoding="utf-8")
    print(result["criteria"],result["tests"])


if __name__=="__main__":
    series()
