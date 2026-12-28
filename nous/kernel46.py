"""Two separate paths through the matrix carried over from #45."""
from math import dist
from .kernel45 import delta, projector
from .readback45 import library

# Only public instrument settings and the previous numerical state are inputs.
LEVELS=('high','low','hidden')
PROBES=(
    ((34,30,31,37),(39,25,36,32)),   # alternating
    ((47,39,45,38),(43,35,41,34)),   # constant
    ((21,35,32,28),(27,41,26,22)))   # step


def resonance(trace,pair):
    p=projector(pair)
    return sum(x*y for x,y in zip(trace,p))


def instrument(trace,pair,mode):
    raw=resonance(trace,pair)
    # A saturated low-resolution indicator, with a clamp for causal intervention.
    if mode=='natural':
        return 9 if raw>.25 else 1
    return {'high':9,'low':1,'hidden':None}[mode]


def parts(trace):
    # Unknown traces are rejected, never silently replaced by the closest biography.
    fits=[path for path,v in library().items() if len(path)==2 and dist(trace,v)<1e-8]
    if len(fits)!=1:
        raise ValueError('not a calibrated two-sample trace')
    # Read a canonical direction from the first row of each one-sample matrix.
    # This retrieval path knows neither the probe nor the scoring key.
    book=library()
    return [[round(x/abs(book[(j,)][0])) for x in book[(j,)][:4]] for j in fits[0]]


def outside(pair):
    return [[v+offset for v,offset in zip(row,(3,-2,4,-3))] for row in pair]


def vec(v):
    return ' '.join(map(str,v))


def sensors(pair):
    return 'Левый  '+vec(pair[0])+'   |   Правый  '+vec(pair[1])


def strips(trace):
    a,b=parts(trace)
    return 'Полоса А  '+vec(a)+'   |   Полоса Б  '+vec(b)
