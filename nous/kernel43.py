"""NOUS 4.0, pooled motor trace. No text, provenance or answer key in the state."""
from dataclasses import dataclass
from math import isfinite
from .flow4 import flow

ZERO=(0.,)*6
NAMES=('вал', 'прямой вход', 'поворот', 'число нажатий', 'длина пути', 'сдвиг')


def pulse(act, coords):
    """Streaming tally. act is 0 for rest, 1..3 for actuator. No sequence retained."""
    if type(act) is not int or act not in range(4):
        raise ValueError('bad actuator')
    n=dist=delta=0
    prev=None
    for x in coords:
        if type(x) is not int or x not in range(3) or n>=8:
            raise ValueError('invalid key')
        if prev is not None:
            dist+=abs(x-prev)
            delta+=x-prev
        n+=1
        prev=x
    if (act in (1,2))!=bool(n):
        raise ValueError('unexpected motor input')
    return (float(act==1),float(act==2),float(act==3),n/8,dist/14,delta/2)


@dataclass(frozen=True)
class Motor:
    r: tuple=ZERO
    u: tuple=ZERO

    def __post_init__(self):
        if not all(type(v) is tuple and len(v)==6 and all(type(x) in (float,int) and isfinite(x) for x in v)
                   for v in (self.r,self.u)):
            raise ValueError('expected two six-channel numerical vectors')

    def hit(self,act,coords):
        impulses=pulse(act,coords)
        return Motor(tuple(x+y for x,y in zip(self.r,impulses)),self.u)

    def advance(self,dt):
        r,u=zip(*(flow(x,y,dt) for x,y in zip(self.r,self.u)))
        return Motor(r,u)

    def panel(self):
        return tuple(round(100*x) for x in self.u)

    def dump(self):
        return [list(self.r),list(self.u)]

    @classmethod
    def load(cls, pair):
        r,u=pair
        return cls(tuple(r),tuple(u))


def imprint(path,word,dt):
    # The only adapter that reads the actuator receipt.
    return Motor().hit('XPGR'.index(path),('АБВ'.index(x) for x in word)).advance(dt)
