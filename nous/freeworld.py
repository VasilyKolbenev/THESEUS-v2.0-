"""NOUS 04. The external world produces sensor readings only; no reward or target."""
from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from random import Random
from typing import NamedTuple
from .body_world import world,run
from .motives import BASELINES,BRANCHES,Navigator,GAMMA

WIDTH,HEIGHT=11,7
SIZE=WIDTH*HEIGHT
LENGTH,FORK=5000,2500


@dataclass(frozen=True)
class Layout:
    size:int
    floor:tuple
    neighbors:tuple
    dist:tuple
    first:tuple
    plan:tuple


@dataclass(frozen=True)
class World:
    layout:Layout
    start:int
    battery:int
    coolant:int
    replacement:int


def geometry(floor):
    cells=set(floor)
    links=[() for _ in range(SIZE)]
    for v in floor:
        links[v]=tuple(i for i in (v-WIDTH,v-1,v+1,v+WIDTH)
                       if i in cells and (abs(i-v)==WIDTH or i//WIDTH==v//WIDTH))
    dist=[() for _ in range(SIZE)]
    first=[() for _ in range(SIZE)]
    plan=[() for _ in range(SIZE)]
    for start in floor:
        d=[-1]*SIZE
        f=[-1]*SIZE
        d[start],f[start]=0,start
        q=deque([start])
        while q:
            u=q.popleft()
            for v in links[u]:
                if d[v]<0:
                    d[v]=d[u]+1
                    f[v]=v if u==start else f[u]
                    q.append(v)
        if any(d[t]<0 for t in floor):
            return None
        dist[start],first[start]=tuple(d),tuple(f)
        plan[start]=tuple((v,GAMMA**(d[v]-1)) for v in floor if v!=start)
    return Layout(SIZE,tuple(floor),tuple(links),tuple(dist),tuple(first),tuple(plan))


def make_world(seed):
    if type(seed) is not int or not 0<=seed<=999999:
        raise ValueError("invalid seed")
    rng=Random(f"04/layout/{seed}")
    for _ in range(1000):
        board=geometry(sorted(rng.sample(range(SIZE),SIZE-16)))
        if board is None:
            continue
        start=rng.choice(board.floor)
        valid=[v for v in board.floor if board.dist[start][v]>=3]
        a=rng.choice(valid)
        targets=[v for v in valid if board.dist[a][v]>=6]
        if targets:
            b=rng.choice(targets)
            replacement=rng.choice([v for v in board.floor if v not in (a,b,start)])
            return World(board,start,a,b,replacement)
    raise RuntimeError("no connected layout")


@lru_cache(maxsize=1)
def calibration():
    # The observer selects #02 as horizontal and #01 as vertical, and
    # supplies the agent only its own channel/sign estimates from experiment 03.
    body=world(42)
    model=run(body,"active")[63].inferred
    if not all(model[j].status=="linked" for j in (1,0)):
        raise ValueError("motor calibration failed")
    estimates=tuple((model[j].channel,model[j].sign) for j in (1,0))
    real=tuple((body.objects[j].channel,body.objects[j].sign) for j in (1,0))
    return estimates,real


def execute(layout,at,cmd,physical):
    x,y=(cmd[j]*s for j,s in physical)
    nxt=at+x+WIDTH*y
    return nxt if nxt in layout.neighbors[at] else at


class Step(NamedTuple):
    cell:int
    charge:int
    cooling:int
    observed:int
    new:bool
    goal:int
    novelty:float
    relief:float
    options:float
    utility:float
    wait:float
    command:tuple


@dataclass
class Session:
    mind:Navigator
    at:int
    charge:int
    cooling:int

    def clone(self):
        return Session(self.mind.clone(),self.at,self.charge,self.cooling)


def initial(w,seed):
    mind=Navigator(w.layout,calibration()[0],f"04/tie/{seed}")
    mind.memory.observe(w.start,0)
    return Session(mind,w.start,100,100)


def advance(w,state,policy,n,battery=None,review=False):
    if battery is None:
        battery=w.battery
    _,physical=calibration()
    at,e,c=state.at,state.charge,state.cooling
    agent=state.mind
    trace=[]
    for _ in range(n):
        d=agent.choose(at,e,c,policy)
        cmd=agent.command(at,d.next_cell)
        at=execute(w.layout,at,cmd,physical)
        e,c=max(0,e-1),max(0,c-2)
        sensed=1 if at==battery else 2 if at==w.coolant else 0
        if sensed==1:
            e=100
        if sensed==2:
            c=100
        fresh=agent.memory.counts[at]==0
        # The optional audit condition knows only where we are and what we just sensed.
        if review and not fresh and agent.memory.contents[at]!=sensed:
            agent.memory=type(agent.memory).empty(w.layout.size)
        agent.memory.observe(at,sensed)
        trace.append(Step(at,e,c,sensed,fresh,d.goal,d.novelty,d.relief,
                          d.options,d.utility,d.wait,cmd))
    state.at,state.charge,state.cooling=at,e,c
    return trace


def continuation(w,snapshot,condition):
    policy={"combined":"combined","moved":"combined","off":"still","no_balance":"no_balance"}[condition]
    site=w.replacement if condition=="moved" else w.battery
    return advance(w,snapshot.clone(),policy,LENGTH-FORK,site)


def story(w,seed,condition):
    if condition not in BASELINES+BRANCHES+("review",):
        raise ValueError("invalid condition")
    session=initial(w,seed)
    if condition=="review":
        prefix=advance(w,session,"combined",FORK,review=True)
        return prefix+advance(w,session,"combined",LENGTH-FORK,w.replacement,review=True)
    if condition in BRANCHES:
        prefix=advance(w,session,"combined",FORK)
        return prefix+continuation(w,session,condition)
    return advance(w,session,condition,LENGTH)
