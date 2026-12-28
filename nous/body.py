"""NOUS 03. Learner. Does not import the simulator or receive true labels."""
from dataclasses import dataclass
from math import log2, log, exp
from .mind import entropy, ERROR
from .agency import Detector

POLICIES = ("active", "random", "passive")
# In order A+, A-, B+, B-, C+, C-, then the same for public cues, then noise.
BASE = (.45/6,)*12 + (.10,)
REFRESH = .01
UNIT = .5-ERROR
NOISE_ENTROPY = entropy(ERROR)


@dataclass(frozen=True)
class Reading:
    p: float
    status: str
    channel: int
    sign: int
    confidence: float


@dataclass(frozen=True)
class Decision:
    command: tuple
    probe: int | None
    gains: tuple
    right: tuple


@dataclass(frozen=True)
class Observation:
    cues: tuple
    action: Decision
    motion: tuple
    inferred: tuple


def reverse(cues,index):
    return tuple(-x if j==index else x for j,x in enumerate(cues))


class BodyMap:
    def __init__(self,count):
        self.rows=[BASE for _ in range(count)]
        self.detectors=[Detector() for _ in range(count)]

    def choose(self,cues,policy,random_channel=None):
        # Expected information per object. Sum of marginal gains, no coupling prior.
        # Flipping one command changes the sign of only one term in the expectation.
        g0=g1=g2=0.
        preds=[]
        a,b,c=cues
        for w in self.rows:
            x=(w[0]-w[1])*a
            y=(w[2]-w[3])*b
            z=(w[4]-w[5])*c
            offset=(w[6]-w[7])*a+(w[8]-w[9])*b+(w[10]-w[11])*c
            standard=.5+UNIT*(x+y+z+offset)
            p0,p1,p2=(standard-2*UNIT*d for d in (x,y,z))
            conditional=NOISE_ENTROPY+(1-NOISE_ENTROPY)*w[12]
            g0+=entropy(p0)-conditional
            g1+=entropy(p1)-conditional
            g2+=entropy(p2)-conditional
            preds.append((p0,p1,p2,standard))
        gains=tuple(round(max(g,0.),10) for g in (g0,g1,g2))
        if policy=="passive":
            probe=None
        elif policy=="random" and random_channel in (0,1,2):
            probe=random_channel
        elif policy=="active":
            probe=gains.index(max(gains))
        else:
            raise ValueError("invalid strategy or random input")
        k=3 if probe is None else probe
        return Decision(reverse(cues,probe),probe,gains,tuple(r[k] for r in preds))

    def observe(self,cues,action,motion):
        if len(motion)!=len(self.rows):
            raise ValueError("wrong number of observations")
        predictions=tuple(y for x in action.command+cues for y in (x,-x))
        likelihoods={side:tuple((1-ERROR if y==side else ERROR) for y in predictions)+(.5,)
                     for side in (-1,1)}
        views=[]
        for i,outcome in enumerate(motion):
            row=[p*q for p,q in zip(self.rows[i],likelihoods[outcome])]
            inv=1/sum(row)
            p=sum(row[:6])*inv
            meter=self.detectors[i]
            meter.update((p,0,1-p))
            k=max(range(6),key=row.__getitem__)
            views.append(Reading(p,meter.status,k//2,(-1 if k%2 else 1),row[k]*inv))
            scale=(1-REFRESH)*inv
            self.rows[i]=tuple(x*scale+REFRESH*y for x,y in zip(row,BASE))
        return Observation(cues,action,motion,tuple(views))


def find_twins(trace):
    """Match complete visible trajectories among nodes with a confirmed motor link."""
    groups={}
    for i,view in enumerate(trace[-1].inferred):
        if view.status=="linked":
            path=tuple(obs.motion[i] for obs in trace)
            groups.setdefault(path,[]).append(i)
    pairs=[tuple(ids) for ids in groups.values() if len(ids)==2]
    return pairs[0] if len(pairs)==1 else None


class Coupling:
    """Compare two candidate sources using signed load and one-bit sensor."""
    def __init__(self,pair):
        self.pair=pair
        self.odds=0.
        self.count=0

    def choose(self):
        p=1/(1+exp(-self.odds))
        def information(q):
            return entropy(.5+.4*q) - q*entropy(.9) - (1-q)
        # Alternate ties, never use any object role.
        if abs(information(p)-information(1-p))<1e-12:
            idx=self.count%2
        else:
            idx=int(information(1-p)>information(p))
        return self.pair[idx], (1 if self.count%2==0 else -1)

    def update(self,node,impulse,sensed):
        self.odds+=(1 if node==self.pair[0] else -1)*log((.9 if sensed==impulse else .1)/.5)
        self.count+=1
        return 1/(1+exp(-self.odds))
