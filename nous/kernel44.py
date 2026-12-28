"""NOUS 4.0: an adjustable observation channel. No text, action policy or intention key."""
from dataclasses import dataclass
from math import isfinite
from .flow4 import flow

ZERO=(0.,)*4
NIGHT=6.


def validate(v):
    if len(v)!=4 or not all(type(x) in (float,int) and isfinite(x) and 0<=x<3 for x in v):
        raise ValueError('invalid gains')


@dataclass(frozen=True)
class Filter:
    r: tuple=ZERO
    u: tuple=ZERO

    def __post_init__(self):
        validate(self.r)
        validate(self.u)

    def push(self,channel):
        if type(channel) is not int or channel not in range(4):
            raise ValueError('bad channel')
        pairs=[flow(r+int(j==channel),u,NIGHT) for j,(r,u) in enumerate(zip(self.r,self.u))]
        return Filter(*zip(*pairs))

    def freeze(self):
        return tuple(self.u)


def attend(gains,base):
    validate(gains)
    validate(base)
    return max(range(4),key=lambda j:base[j]+gains[j])
