"""Only the simulator can see the switch, future shock, mode and address."""
from random import Random
from . import cedar67 as old

# Eight old packets make one incoming batch. A booking closes before the first packet.
SIZE=8
SECTIONS=(96,192,160,192,96)
LABELS=('learn','signal','blind','move','still')
WALLET=8
PERIOD=32
UNIT=old.mind.UNIT

def schedule(seed):
    a=Random(seed+601)
    front,next_port=a.sample(range(4),2)
    weather=Random(seed+7111)
    faults=Random(seed+143)
    background=Random(seed+885)
    cases=[]
    for label,count in zip(LABELS,SECTIONS):
        for i in range(count):
            channels=[int(weather.random()<.25) for j in range(4)]
            ch=next_port if label=='move' else front
            p=.22 if label=='blind' else 0 if label=='still' else .79 if channels[ch] else .03
            depth=3 if faults.random()<p else 2
            cases.append(dict(panel=channels,depth=depth,phase=label,seed=background.getrandbits(52)))
    return cases

def packets(case):
    rng=Random(case['seed'])
    keys=[(bool(i),m) for i in [0,1] for m in 'NWVM']
    rng.shuffle(keys)
    for live,m in keys:
        yield dict(seed=rng.getrandbits(52),mode=m,phase=4,port='C',lag=2,live=live,depth=case['depth'])

def bench(route,case,buy):
    # A paid diagnostic is on known reference connectors, never on future packet labels.
    if not buy:return dict(route=route,observed=[],fee=0.)
    w=route['word']
    actual=old.hw.pair(w,case['depth'])
    checks=[[w,actual]]
    if actual[0]!=actual[1]:
        new=dict(route,pred=actual)
    else:
        # Fixed emergency procedure. Not an invention by the policy.
        w='11110'
        pred=old.hw.pair(w,case['depth'])
        checks.append([w,pred])
        new=dict(route,word=w,pred=pred)
    return dict(route=new,observed=checks,fee=round(2*UNIT*sum(len(k) for k,_ in checks),5))

def process(state,public,key,spec,route,hidden):
    plan=old.mind.design(state,public,route)
    reply=old.hw.trace(plan['word'],0 if spec['live'] else spec['depth'])
    who,effect=old.mind.choose(plan,reply)
    return old.world.score(state,public,hidden,dict(station=who,effect=effect,reply=reply),
                           round(UNIT*len(reply),6))
