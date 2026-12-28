"""NOUS 06. Prospective experiments, using only public layout and sensed history."""
from dataclasses import dataclass
from itertools import product, permutations
from math import log2
from statistics import mean
from .intention import deficit, matches, Plan

WIDTH=5
PATTERNS=tuple("".join(p) for p in product("*01",repeat=WIDTH))+("never",)
PRIOR=tuple(.95*(2/3)**p.count("*")*(1/6)**(WIDTH-p.count("*"))
            for p in PATTERNS[:-1])+(.05,)
SUPPORT=tuple(tuple(i for i,p in enumerate(PATTERNS[:-1]) if matches(p,v))
              for v in range(32))
ERROR=.01
DRIFT=.02
BONUS=3.5


def entropy(x):
    return -x*log2(x)-(1-x)*log2(1-x)


FLOOR=entropy(ERROR)


def posterior(weights,reading,high):
    yes,no=(1-ERROR,ERROR) if high else (ERROR,1-ERROR)
    values=[w*no for w in weights]
    for j in SUPPORT[reading]:
        values[j]=weights[j]*yes
    total=sum(values)
    return tuple(s/total for s in values)


def leading(weights):
    i=max(range(len(weights)),key=weights.__getitem__)
    return PATTERNS[i],weights[i]


def models(weights,n=3):
    return [(PATTERNS[i],weights[i]) for i in sorted(range(len(weights)),
            key=weights.__getitem__,reverse=True)[:n]]


def options(layout,start,pads,links,limit,price):
    """Plan a feasible minimal route for each effect, including doing nothing."""
    best={}
    for n in range(len(links)+1):
        for keys in permutations(links,n):
            x=start
            hops=0
            flip=0
            for k in keys:
                dest=pads[k]
                hops+=layout.dist[x][dest]
                x=dest
                flip^=1<<links[k]
            if hops+n<=limit:
                candidate=(hops+n*price,keys)
                if flip not in best or candidate<best[flip]:
                    best[flip]=candidate
    return tuple((mask,cost,keys) for mask,(cost,keys) in sorted(best.items()))


@dataclass(frozen=True)
class Knowledge:
    cut:float
    losses:tuple
    belief:tuple
    routes:tuple

    def choose(self,weights,reading,beta=BONUS):
        guesses=[]
        for mask,cost,keys in self.routes:
            end=reading^mask
            p=sum(map(weights.__getitem__,SUPPORT[end]))
            low,high=self.losses[cost]
            expected=low+(high-low)*p
            info=max(0.,entropy(ERROR+(1-2*ERROR)*min(1.,p))-FLOOR)
            guesses.append(Choice(mask,keys,cost,end,p,expected,info))
        plain=min(guesses,key=lambda x:(x.risk,x.cost,x.mask))
        selected=min(guesses,key=lambda x:(x.risk-beta*x.bits,x.cost,x.mask)) if beta else plain
        return plain,selected


@dataclass(frozen=True,slots=True)
class Choice:
    mask:int
    order:tuple
    cost:int
    end:int
    p:float
    risk:float
    bits:float

    def plan(self):
        return Plan("choice",self.order,self.cost)


def learn(samples,routes):
    """Samples consist of evening reading, daytime expenditure, and morning gauges."""
    levels=sorted({c for v,paid,e,c in samples})
    if len(levels)<2:
        raise ValueError("two observed levels required")
    _,a,b=max((b-a,a,b) for a,b in zip(levels,levels[1:]))
    cut=(a+b)/2
    rates=[]
    for high in (False,True):
        group=[(100-paid-e,100-c) for _,paid,e,c in samples if (c>cut)==high]
        rates.append((mean(t[0] for t in group),mean(t[1] for t in group)))
    losses=tuple(tuple(deficit(max(0,100-cost-de),100-dc) for de,dc in rates)
                 for cost in range(max(r[1] for r in routes)+1))
    w=PRIOR
    for v,_,_,c in samples:
        w=posterior(w,v,c>cut)
    return Knowledge(cut,losses,w,routes)


def drift(weights):
    return tuple((1-DRIFT)*w+DRIFT*p for w,p in zip(weights,PRIOR))


def probe(plain,choice):
    return (choice.mask!=plain.mask and choice.bits>plain.bits+1e-10
            and choice.risk>plain.risk+1e-10)
