"""Only the laboratory can see future conditions. The first fault has no predictive cue."""
from random import Random

def schedule(seed):
    setup=Random(seed+341)
    length=setup.randint(161,222)
    port,other=setup.sample(range(4),2)
    panels=Random(seed+618)
    failures=Random(seed+731)
    packets=Random(seed+889)
    cases=[]
    for j in range(512):
        x=[int(panels.random()<.25) for _ in range(4)]
        if j<length:phase,p='quiet',0
        elif j==length:phase,p='return',1
        elif j<length+96:phase,p='return',(.80 if x[port] else .03)
        elif j<448:phase,p='move',(.80 if x[other] else .03)
        else:phase,p='rest',0
        cases.append(dict(panel=x,phase=phase,depth=3 if failures.random()<p else 2,seed=packets.getrandbits(52)))
    return cases
