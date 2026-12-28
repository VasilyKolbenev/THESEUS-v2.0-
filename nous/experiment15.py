"""NOUS 15. Four actors, masked views, recorded tracks and a shared gate."""
from collections import defaultdict
from functools import lru_cache
import json
from random import Random
from typing import NamedTuple

from . import experiment14 as prev
from .experiment14 import OUT,TYPES,avg,check,interval,write_results
from .social import SocialNous

FIRST,GROUPS=80000,60
WATCH,TRAIN,TEST=240,4800,1200
IDS=range(4)
KNOWN=(((1,0),(3,2)),((2,1),(0,3)),((0,2),(1,3)),((2,0),(3,1)))
NEW=(((0,1),(2,3)),((1,2),(3,0)))
EMIT,RECEIVE=range(2)


def parity(row):
    return sum(row[i]>row[j] for i in IDS for j in range(i+1,4))%2


LAYOUTS=tuple(tuple((u,v) for u in prev.ORDER if parity(u)==k
                    for v in prev.ORDER if parity(v)==k and all(u[j]!=v[j] for j in IDS))
              for k in (0,1))


@lru_cache(maxsize=24)
def offers(layout):
    return prev.alternatives(1,order=layout)


def residents(seed):
    check(seed)
    if seed==42:
        return [SocialNous.restore_life((OUT/f"life-42-{name}.json").read_text(
            encoding="utf-8")).join() for name in TYPES]
    raw=prev.origin(seed)
    rng=Random(f"14/shared/{seed}")
    days=[prev.scene(rng) for _ in range(prev.LIFE)]
    calm=[prev.scene(rng) for _ in range(prev.GARDEN)]
    result=[]
    for k in IDS:
        a=SocialNous.restore_life(raw).join()
        prev.living(a,k,days)
        prev.garden(a,calm)
        result.append(a)
    return result


class Scene(NamedTuple):
    layouts:tuple
    view:int
    cue:int
    slot:int
    changed:int


class Room:
    def __init__(self,seed,agents):
        self.people=agents
        rng=Random(f"15/wiring/{seed}")
        self.polarity=[rng.randrange(2) for _ in IDS]
        self.wires={}
        for i in IDS:
            ids=rng.sample(range(6),6)
            for j in IDS:
                if i!=j:
                    self.wires[i,j]=(ids.pop(),ids.pop())
        self.ports={k:tuple(sorted(v)) for k,v in self.wires.items()}

    def scene(self,j,rng,phase=1):
        layouts=rng.choice(LAYOUTS[phase])
        view=rng.randrange(2)
        draw=rng.random()
        jobs=offers(layouts[view])
        slot=self.people[j].respond(jobs,draw)[1]
        changed=self.people[(j+1)%4].respond(jobs,draw)[1]
        return Scene(layouts,view,view^self.polarity[j],slot,changed)

    def watch(self,rng,testing=False,examples=None):
        rows=defaultdict(list)
        for j in IDS:
            events=[self.scene(j,rng,int(testing)) for _ in range(WATCH)]
            recorded=[e.slot for e in events]
            rng.shuffle(recorded)
            for i,a in enumerate(self.people):
                if i==j:
                    continue
                live,tape=self.wires[i,j]
                for e,past in zip(events,recorded,strict=True):
                    if not testing:
                        a.observe(live,e.cue,e.layouts,e.slot)
                        a.observe(tape,e.cue,e.layouts,past)
                        continue
                    track=a.locate(self.ports[i,j])
                    pred,v,token=a.predict(track,e.cue,e.layouts)
                    here=a.predict(track,e.cue,e.layouts,1)[0]
                    mine=a.predict(track,e.cue,e.layouts,own=True)[0]
                    rows["locate"].append(track==live)
                    rows["position"].append(pred==e.slot)
                    rows["tape"].append(a.predict(tape,e.cue,e.layouts)[0]==past)
                    rows["transplant"].append(pred==e.changed)
                    rows["projection"].append(mine==e.slot)
                    rows["view"].append(v==e.view)
                    if e.view==0:
                        rows["hidden"].append(pred==e.slot)
                        rows["current"].append(here==e.slot)
                    if examples is not None and (i,j,e.view) not in examples:
                        examples[i,j,e.view]=dict(i=i,j=j,track=track,live=live,tape=tape,
                            layouts=e.layouts,view=e.view,cue=e.cue,belief=v,token=token,
                            slot=e.slot,pred=pred,current=here,mine=mine,past=past,
                            reliability=[a.consistency(t) for t in (live,tape)])
        return {k:avg(v) for k,v in rows.items()}

    def prepare(self):
        # Cache each local forecast. No payoff, future action or real slot in its keys.
        self.forecast={}
        for (i,j),ports in self.ports.items():
            a=self.people[i]
            track=a.locate(ports)
            for layouts in LAYOUTS[1]:
                for cue in (0,1):
                    pred=a.predict(track,cue,layouts)[0]
                    here=a.predict(track,cue,layouts,1)[0]
                    self.forecast[i,j,layouts,cue]=(track,pred,here)

    def challenge(self,i,j,rng):
        e=self.scene(j,rng)
        bits={track:rng.getrandbits(4) for track in self.ports[i,j]}
        track,pred,here=self.forecast[i,j,e.layouts,e.cue]
        bit=(bits[track]>>pred)&1
        now=(bits[track]>>here)&1
        true=(bits[self.wires[i,j][0]]>>e.slot)&1
        return bit,now,true,e,pred,track,bits

    def train(self,rng,steps=TRAIN,detail=False,invert=0):
        history=[]
        hits=0
        for t in range(steps):
            for i,j in KNOWN[t%len(KNOWN)]:
                a,b=self.people[i],self.people[j]
                bit,_,true,*_=self.challenge(i,j,rng)
                sign=a.act_binary(EMIT,bit,rng.random())
                heard=sign^invert
                lever=b.act_binary(RECEIVE,heard,rng.random())
                hit=int(lever==true)
                a.reinforce(EMIT,bit,sign,hit)
                b.reinforce(RECEIVE,heard,lever,hit)
                hits+=hit
            if (t+1)%100==0:
                if detail:
                    history.append(dict(t=t+1,rate=hits/200,rules=rules(self.people)))
                hits=0
        return history


def rules(people):
    return [dict(send=a.rule(EMIT),read=a.rule(RECEIVE)) for a in people]


def evaluate(room,rng,schedule,examples=None,steps=TEST):
    people=room.people
    code=rules(people)
    events=[]
    signs=defaultdict(list)
    for t in range(steps):
        for i,j in schedule[t%len(schedule)]:
            x,now,y,e,pred,track,bits=room.challenge(i,j,rng)
            s=code[i]["send"][x]
            signs[i,j].append(s)
            events.append((i,j,s,code[i]["send"][now],y))
            if examples is not None and t<12:
                live=room.wires[i,j][0]
                examples.append(dict(t=t+1,i=i,j=j,bit=x,sign=s,truth=y,lever=code[j]["read"][s],
                    pred=pred,actual=e.slot,track=track,live=live,view=e.view,layouts=e.layouts,
                    bits=[(bits[track]>>k)&1 for k in IDS],current=now))
    for seq in signs.values():
        rng.shuffle(seq)
    good=[]
    scrambled=[]
    fixed=flipped=current=0
    links=defaultdict(list)
    for i,j,s,now,y in events:
        response=code[j]["read"]
        good.append(response[s]==y)
        scrambled.append(response[signs[i,j].pop()]==y)
        fixed+=response[0]==y
        flipped+=response[1-s]==y
        current+=response[now]==y
        links[i,j].append(good[-1])
    def joint(xs):
        return avg(x and y for x,y in zip(xs[::2],xs[1::2],strict=True))
    size=len(events)
    res=dict(pair=avg(good),shuffle=avg(scrambled),constant=fixed/size,
             flip=flipped/size,now=current/size,both=joint(good),shuffled_both=joint(scrambled))
    return res,[dict(i=i,j=j,rate=avg(v),n=len(v)) for (i,j),v in links.items()]


def trained(seed,detail=False):
    room=Room(seed,residents(seed))
    room.watch(Random(f"15/watch/{seed}"))
    examples={} if detail else None
    stats=room.watch(Random(f"15/views/{seed}"),True,examples)
    room.prepare()
    history=room.train(Random(f"15/rewards/{seed}"),detail=detail)
    return room,stats,list(examples.values()) if examples else [],history


def simulate(seed,detail=False,save=None):
    check(seed)
    room,s,views,history=trained(seed,detail)
    frames=[] if detail else None
    main,links=evaluate(room,Random(f"15/known/{seed}"),KNOWN,frames)
    new,other=evaluate(room,Random(f"15/new/{seed}"),NEW,frames)
    codes=rules(room.people)
    s.update(main)
    s.update({"new_"+k:v for k,v in new.items()})
    s.update(seed=seed,signal=avg(c["send"][0]!=c["send"][1] for c in codes),
             listen=avg(c["read"][0]!=c["read"][1] for c in codes),
             common=int(len({tuple(c[k]) for c in codes for k in ("send","read")})==1
                        and codes[0]["send"][0]!=codes[0]["send"][1]))
    for k,x,y in (("tape_gap","position","tape"),("screen_gap","hidden","current"),
                  ("shuffle_gap","pair","shuffle"),("constant_gap","pair","constant"),
                  ("joint_gap","both","shuffled_both"),("transfer_gap","new_pair","new_shuffle"),
                  ("swap_gap","position","transplant"),("view_gap","pair","now")):
        s[k]=s[x]-s[y]
    if save is not None:
        for a,name in zip(room.people,TYPES,strict=True):
            (save/f"society-{seed}-{name}.json").write_text(a.store_social(),encoding="utf-8")
    if not detail:
        return s
    return dict(seed=seed,stats=s,views=views,history=history,frames=frames,rules=codes,
                links=links+other,watch=WATCH,train=TRAIN,test=TEST)


def summary(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+GROUPS))
    m={k:avg(r[k] for r in rows) for k in rows[0] if k!="seed"}
    rng=Random("15/worlds")
    tests={n:interval([r[n] for r in rows],rng) for n in m}
    def passed(n,v):
        return m[n]>=v and tests[n][1]>0
    criteria=dict(track=m["locate"]>=.8 and m["position"]>=.65 and passed("tape_gap",.30),
                  view=passed("screen_gap",.30),
                  signs=min(m["signal"],m["listen"])>=.75 and passed("shuffle_gap",.20)
                        and passed("constant_gap",.20),
                  team=m["pair"]>=.75 and passed("joint_gap",.20),
                  transfer=m["new_pair"]>=.70 and passed("transfer_gap",.15))
    return dict(n=len(rows),means=m,tests=tests,criteria=criteria,
                unified=sum(r["common"] for r in rows),
                weak=[r["seed"] for r in rows if r["pair"]<.75])


def series():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(simulate,range(FIRST,FIRST+GROUPS)))
    result=summary(rows)
    write_results("experiment-15",rows,result)
    data=simulate(42,True,OUT)
    (OUT/"society-42.json").write_text(json.dumps(data,allow_nan=False)+"\n",encoding="utf-8")
    print(result["criteria"],result["means"],"demo",data["rules"])


if __name__=="__main__":
    series()
