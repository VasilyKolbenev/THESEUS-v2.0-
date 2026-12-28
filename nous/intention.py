"""NOUS 05. Learn a desired observation. No access to world rules or scoring."""
from dataclasses import dataclass,field
from functools import lru_cache
from itertools import product,permutations
from .motives import COST


def deficit(e,c):
    return 2.4*(((100-e)/100)**2+((100-c)/100)**2)


@lru_cache(maxsize=8)
def vocabulary(width):
    rules=[]
    for digits in product("*01",repeat=width):
        text="".join(digits)
        mask=sum(1<<j for j,v in enumerate(text) if v!="*")
        value=sum(1<<j for j,v in enumerate(text) if v=="1")
        if mask:
            group=tuple(i for i in range(1<<width) if i&mask==value)
            rules.append((text,group))
    return sorted(rules,key=lambda r:(-r[0].count("*"),r[0]))


def matches(pattern,x):
    return all(d=="*" or int(d)==((x>>j)&1) for j,d in enumerate(pattern))


@dataclass(frozen=True)
class Finding:
    text:str
    gain:float
    fit:float
    n_in:int
    n_out:int


def infer(width,values):
    """Explain variation across distinct settings, not frequency under our policy."""
    n=len(values)
    if n<11:
        return None
    total=sum(values.values())
    spread=sum((y-total/n)**2 for y in values.values())
    if spread<1e-10:
        return None
    best=None
    for text,group in vocabulary(width):
        if len(group)<3:
            continue
        scores=[values[i] for i in group if i in values]
        a=len(scores)
        b=n-a
        if a<3 or b<8:
            continue
        low=sum(scores)
        gain=(total-low)/b-low/a
        fit=gain*gain*a*b/(n*spread)
        if gain>=.5 and fit>=.60 and (best is None or fit>best.fit+1e-12):
            best=Finding(text,gain,min(fit,1.),a,b)
    return best


@dataclass(frozen=True)
class Plan:
    reason:str
    order:tuple=()
    cost:int=0


@dataclass
class Mind:
    width:int
    links:dict=field(default_factory=dict)
    data:dict=field(default_factory=dict)
    goal:Finding|None=None
    candidate:Finding|None=None
    streak:int=0
    misses:int=0

    def observe(self,key,before,after):
        diff=before^after
        if diff and diff&(diff-1)==0:
            self.links[key]=diff.bit_length()-1

    def remember(self,settings,energy,cooling):
        score=deficit(energy,cooling)
        total,n=self.data.get(settings,(0.,0))
        self.data[settings]=(total+score,n+1)
        hypothesis=infer(self.width,{x:s/k for x,(s,k) in self.data.items()})
        same=hypothesis and self.candidate and hypothesis.text==self.candidate.text
        self.streak=self.streak+1 if same else int(bool(hypothesis))
        self.candidate=hypothesis
        if self.goal and hypothesis and self.goal.text==hypothesis.text:
            self.goal=hypothesis
            self.misses=0
        elif self.goal:
            self.misses+=1
            if self.misses>=3:
                self.goal=None
        if self.streak>=3:
            self.goal=hypothesis
            self.misses=0

    def plan(self,layout,at,pads,reading,available,price,enabled=True):
        if not enabled:
            return Plan("off")
        for key,x in enumerate(pads):
            if key not in self.links and layout.dist[at][x]+1<=available:
                return Plan("probe",(key,),layout.dist[at][x]+price)
        if not self.goal:
            return Plan("listen")
        pattern=self.goal.text
        if matches(pattern,reading):
            return Plan("ready")
        keys={v:k for k,v in self.links.items()}
        need=[j for j,d in enumerate(pattern) if d!="*" and int(d)!=((reading>>j)&1)]
        if any(j not in keys for j in need):
            return Plan("unknown")
        plans=[]
        for order in permutations(keys[j] for j in need):
            path=[at]+[pads[k] for k in order]
            hops=sum(layout.dist[a][b] for a,b in zip(path,path[1:]))
            if hops+len(order)<=available:
                plans.append((hops+price*len(order),order))
        if not plans:
            return Plan("late")
        cost,order=min(plans)
        if self.goal.gain<=COST*cost:
            return Plan("expensive")
        return Plan("pursue",order,cost)
