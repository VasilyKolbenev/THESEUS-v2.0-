"""One trainable sensor. Its entire input consists of pairs of measured time series."""
from math import isfinite
from .flow4 import flow

EMPTY=(0.,)*16


def delta(pair):
    a,b=pair
    if len(a)!=4 or len(b)!=4 or not all(isfinite(x) for x in (*a,*b)):
        raise ValueError('two finite four-point series required')
    return tuple(x-y for x,y in zip(a,b))


def projector(pair):
    d=delta(pair)
    power=sum(x*x for x in d)
    if not power:
        return EMPTY
    return tuple(x*y/power for x in d for y in d)


def learn(fixations):
    r=u=EMPTY
    for pair in fixations:
        v=projector(pair)
        r,u=zip(*(flow(x+z,y,6.) for x,y,z in zip(r,u,v)))
    return tuple(u)


def scores(trace,stream):
    if len(trace)!=16 or not all(isfinite(x) for x in trace):
        raise ValueError('invalid sensor')
    return [bias+sum(a*b for a,b in zip(trace,projector(pair))) for bias,pair in stream]


def select(trace,stream):
    s=scores(trace,stream)
    return max(range(len(s)),key=s.__getitem__)
