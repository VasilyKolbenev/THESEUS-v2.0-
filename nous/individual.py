"""NOUS 08. All copies use the same deterministic controller. Names live outside it."""
from dataclasses import dataclass,field
from .experiment05 import night
from .intention import deficit
from .foresight import recall_risk


def expected_depletion(cost,safe):
    # Deficit is additive over gauges. Average all 9 x 9 noise pairs exactly.
    return sum(deficit(*night(100-cost,safe,e,c))
               for e in range(9) for c in range(9))/81


GOOD=tuple(expected_depletion(i,True) for i in range(100))
BAD=tuple(expected_depletion(i,False) for i in range(100))
SLOTS=8


def compare(q,r,prices):
    c,b,s=prices
    return (GOOD[0]+q*(BAD[0]-GOOD[0]),
            GOOD[c]+q*r*(BAD[c]-GOOD[c]),
            GOOD[c+b],
            (1-q)*GOOD[s]+q*((1-r)*GOOD[s+c]+r*BAD[s+c]))


@dataclass
class Memory:
    episodes:list=field(default_factory=list)
    counts:list=field(default_factory=lambda:[[0,0,0] for _ in range(SLOTS)])
    beliefs:list=field(default_factory=lambda:[(.5,.5)]*SLOTS)

    def update(self,slot,need,failed):
        self.episodes.append((slot,need,failed))
        n,a,b=self.counts[slot]
        n,a,b=n+1,a+need,b+failed
        self.counts[slot]=[n,a,b]
        self.beliefs[slot]=((1+a)/(2+n),(1+b)/(2+n))

    def action(self,slot,prices):
        scores=compare(*self.beliefs[slot],prices)
        return scores.index(min(scores))

    @classmethod
    def from_episodes(cls,log):
        m=cls()
        for row in log:
            m.update(*row)
        return m

    def transfer(self,donor,kind):
        if kind=="reset":
            return Memory()
        if kind=="archive":
            # A passive archive alone is never read by action().
            return Memory(list(donor.episodes),[r.copy() for r in self.counts],self.beliefs.copy())
        if kind=="both":
            return Memory(list(donor.episodes),[r.copy() for r in donor.counts],donor.beliefs.copy())
        if kind=="replay":
            return Memory.from_episodes(donor.episodes)
        if kind not in ("self","world"):
            raise ValueError(kind)
        events=[]
        for (u,n1,f1),(v,n2,f2) in zip(self.episodes,donor.episodes,strict=True):
            if u!=v:
                raise ValueError("unmatched exposures")
            events.append((u,n2 if kind=="world" else n1,f2 if kind=="self" else f1))
        return Memory.from_episodes(events)


def compressed(log):
    """Independently reconstruct the sufficient statistics of a balanced life."""
    return tuple((recall_risk([e[1] for e in log if e[0]==j]),
                  recall_risk([e[2] for e in log if e[0]==j])) for j in range(SLOTS))


def shadow(table,slot,prices):
    # A separate, stateless expression, no call to Memory, update, compare or action.
    q,r=table[slot]
    c,b,s=prices
    risks=[(1-q)*GOOD[0]+q*BAD[0],
           (1-q*r)*GOOD[c]+q*r*BAD[c],
           GOOD[c+b],
           (1-q)*GOOD[s]+q*(1-r)*GOOD[s+c]+q*r*BAD[s+c]]
    return min(range(4),key=risks.__getitem__)
