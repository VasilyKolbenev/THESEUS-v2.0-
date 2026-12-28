"""Paired apparatus. Both possible connections share one public packet."""
from random import Random
from . import island65 as old
from . import inquiry66 as student
from . import noetic5 as core

SIZES=(64,32,64,32)
PORTS='ABC'
def schedule(seed):
    rng=Random(seed)
    circuits=rng.sample(PORTS,2)
    offsets=rng.sample(range(4),2)
    rows=[]
    for phase,n in enumerate(SIZES):
        for j in range(n//8):
            cells=[(live,m) for live in (True,False) for m in 'NWVM']
            rng.shuffle(cells)
            for live,mode in cells:
                rows.append(dict(phase=phase,live=live,mode=mode,seed=rng.getrandbits(52),
                                 port=circuits[phase//2],lag=offsets[phase//2]))
    return rows

def apparatus(spec,pulse):
    # Textual rows continue from the old environment. No label identifying the selected link.
    pub,priv=old.make(['echo',spec['mode'],spec['seed']],pulse)
    rng=Random(spec['seed']+9229)
    active=priv['owner']
    echo=next(i for i,row in enumerate(pub['rows']) if row[2]==pulse)
    base=3 if spec['phase']%2 else 2
    raw=[rng.randrange(base) for _ in range(8)]
    timings={}
    drivers={}
    for port in PORTS:
        # Each line emits an impulse into four paths, all with different delays.
        order=rng.sample(range(4),4)
        if port==spec['port']:
            ix=order.index(spec['lag'])
            order[active],order[ix]=order[ix],order[active]
        timings[port]=order
        drivers[port]=bool(rng.randrange(2))
    panel=dict(pub,timing=timings,read=raw,base=base)
    return panel,dict(active=active,echo=echo,drivers=drivers)

def reality(spec,key,live):
    idx=key['active'] if live else key['echo']
    miss=[[int(j==idx and (spec['mode']=='V' or (spec['mode']=='M' and age==1)))
           for age in range(2)] for j in range(4)]
    cal=[[int(bool(e) or spec['mode']=='W') for e in pair] for pair in miss]
    return idx,miss,cal

def hidden(spec,key,panel,live):
    # Draw measurements with a common random number across paired copies.
    # Work backwards to the physical loads (uniform bijective shift).
    idx,miss,cal=reality(spec,key,live)
    truth=[(x-e)%panel['base'] for x,e in zip(panel['read'],sum(miss,[]),strict=True)]
    return dict(owner=idx,cal=cal,miss=miss,truth=truth)

def instrument(panel,spec,key,live,plan):
    tool=plan['tool']
    if tool=='skip':return None
    wire=tool[0]
    attached=live if wire==spec['port'] else key['drivers'][wire]
    delta=plan['shift'] if attached else 0
    return [(v+delta)%4 for v in panel['timing'][wire]]

def choose(state,panel,plan,reply):
    station,effect=student.route(state,panel,plan,reply)
    return dict(station=station,effect=effect,reply=reply)

def score(state,panel,h,decision,paid):
    def play(pub,ask):
        return student.project(state['model'],pub,decision['station'],ask)
    out=old.trial(play,panel,h)
    out['net']=round(out['net']-paid,8)
    return dict(**out,**decision,located=int(decision['station']==h['owner']),fee=paid)

def comparisons(state,panel,spec,key,plan,live,locked):
    h=hidden(spec,key,panel,live)
    actual=score(state,panel,h,locked['live' if live else 'tape'],student.PRICE*(plan['tool']!='skip'))
    def by(idx,fee=0):
        return score(state,panel,h,dict(station=idx,effect=None,reply=None),fee)
    # No intervention, exact original reader.
    legacy=by(plan['initial'])
    # Same tool and charge. Disconnect the actuator and leave time unchanged.
    fee=actual['fee']
    muted=by(locked['tape']['station'],fee)
    # Independent driver. Identical reading for live and tape at each fork.
    yoke=by(locked['live' if spec['seed']%2==0 else 'tape']['station'],fee)
    # Knows circuit & delay; strong ceiling fixed before data. No fee on unambiguous quiet rounds.
    if panel['alert']:
        perfect=dict(tool=spec['port']+'+',shift=1)
        raw=instrument(panel,spec,key,live,perfect)
        origin=panel['timing'][perfect['tool'][0]]
        oracle=by(origin.index(spec['lag']) if raw!=origin else plan['initial'],student.PRICE)
    else:oracle=legacy
    return dict(owner=h['owner'],actual=actual,old=legacy,muted=muted,yoke=yoke,oracle=oracle)

def forecast(state,panel,spec,key,plan):
    # Commit to two station decisions before any port calibration or truth data.
    return {name:choose(state,panel,plan,instrument(panel,spec,key,live,plan))
            for name,live in [('live',True),('tape',False)]}
