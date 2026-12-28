"""On-demand local turns, one cycle per request. Sol has no automatic API usage."""
from .economy import replay,World,validate,PEOPLE
from .sol17 import tape
from .local17 import LOCK,model
from collections import OrderedDict
from copy import deepcopy
from time import monotonic

GAMES=OrderedDict()
def play(brain,seed,homes,cycle):
    validate(seed,homes,None)
    if type(cycle)!=int or not 1<=cycle<=20:raise ValueError('cycle')
    if brain in ('sol','now'):
        actions=tape(brain=='now')
        return replay(actions,blind=brain=='now').result(brain)
    if brain!='local':raise ValueError('brain')
    key=(seed,tuple(homes))
    if not LOCK.acquire(blocking=False):return dict(wait=True)
    try:
        if key not in GAMES:
            if cycle!=1:raise ValueError('missing game')
            if len(GAMES)>=5:GAMES.popitem(last=False)
            GAMES[key]=World(seed,homes)
        w=GAMES[key]
        GAMES.move_to_end(key)
        if cycle>w.round+1:raise ValueError('skip')
        if cycle==w.round+1:
            start=monotonic()
            orders=[model().decide(w.observe(i)) for i in PEOPLE]
            w.run(orders)
            elapsed=round(monotonic()-start,2)
            for day in w.days[-6:]:day['inference']=elapsed
        return dict(brain='local',seed=seed,homes=homes,paths=list(w.routes.values()),
                    days=deepcopy(w.days[6*(cycle-1):6*cycle]))
    finally:LOCK.release()
