"""NOUS 04. A local policy with explicit preferences and no task or reward input."""
from dataclasses import dataclass
from math import log2
from random import Random
from typing import NamedTuple

BASELINES=("still","chance","curious","balance","options","combined")
BRANCHES=("off","no_balance","moved")
PRIOR=.06
COST=.024
GAMMA=.93


class Decision(NamedTuple):
    goal:int
    next_cell:int
    novelty:float
    relief:float
    options:float
    utility:float
    wait:float


@dataclass
class Memory:
    counts:list
    contents:list
    novelty:list

    @classmethod
    def empty(cls,n):
        return cls([0]*n,[-1]*n,[.45]*n)

    def clone(self):
        return Memory(self.counts.copy(),self.contents.copy(),self.novelty.copy())

    def observe(self,at,reading):
        self.counts[at]+=1
        self.contents[at]=reading
        self.novelty[at]=.45/(1+self.counts[at])


class Navigator:
    """Only receives geometry, actuator estimates and observations. No resource map."""
    def __init__(self,layout,axes,random_seed=0):
        self.layout=layout
        self.axes=axes
        self.rng=Random(random_seed)
        self.memory=Memory.empty(layout.size)
        self.options=[.16*log2(sum(0<=d<=2 for d in row)) if row else 0
                      for row in layout.dist]
        self.zeros=[0.]*layout.size

    def clone(self):
        other=Navigator(self.layout,self.axes)
        other.memory=self.memory.clone()
        other.rng.setstate(self.rng.getstate())
        return other

    def choose(self,at,charge,cooling,policy):
        if policy in ("still","chance"):
            nxt=at if policy=="still" else self.rng.choice((at,)+self.layout.neighbors[at])
            return Decision(nxt,nxt,0.,0.,0.,0.,0.)
        if policy not in ("combined","curious","balance","options","no_balance"):
            raise ValueError("invalid policy")
        novelty=self.memory.novelty if policy in ("combined","curious","no_balance") else self.zeros
        options=self.options if policy in ("combined","options","no_balance") else self.zeros
        if policy in ("combined","balance"):
            e=2.4*((100-max(0,charge-1))/100)**2
            c=2.4*((100-max(0,cooling-2))/100)**2
            gains=(0.,e,c,PRIOR*(e+c))  # -1 is unseen
        else:
            gains=(0.,0.,0.,0.)
        remembered=self.memory.contents
        wait=best=novelty[at]+options[at]+gains[remembered[at]]
        goal=at
        for cell,discount in self.layout.plan[at]:
            score=(novelty[cell]+options[cell]+gains[remembered[cell]])*discount-COST
            if score>best:
                goal,best=cell,score
        return Decision(goal,self.layout.first[at][goal],novelty[goal],
                        gains[remembered[goal]],options[goal],best,wait)

    def command(self,at,nxt):
        if at==nxt:
            return (0,0,0)
        delta=nxt-at
        axis=0 if abs(delta)==1 else 1
        channel,sign=self.axes[axis]
        cmd=[0,0,0]
        cmd[channel]=sign*(1 if delta>0 else -1)
        return tuple(cmd)
