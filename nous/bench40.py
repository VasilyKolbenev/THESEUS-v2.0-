"""A matched W/T pair, an active bench and a small language for instrument blueprints."""
from itertools import product
from random import Random
from .routes39 import make, inputs
from .method39 import formula,PRE,POST
from .agency36 import need

CONTACTS='PXQYRZ'
PAIRS=('PX','QY','RZ')

def legacy(method):
    # The paid fields coincide with their fallback values on W/T.
    return dict(pins='',meter='0',score=method['score'])

def blueprint(pins,meter,score):
    need(1<=len(pins)<=6 and set(pins)<=set(CONTACTS) and len(set(pins))==len(pins),'Контакты заглавными слитно без повторов')
    formula(meter,pins)
    formula(score,PRE+'g')
    return dict(pins=pins,meter=meter,score=score)

def station(case,layout,polarity,other,blind=False):
    # The sense wire is upstream of the later independent dispatch error.
    # No access to truth, future hits, policy, seed or slot in this transducer.
    factors={'line':other if blind else case['leader'],'old':case['archive'][-1],'idle':other}
    volts={}
    for pair,key,offset in zip(PAIRS,layout,polarity):
        volts[pair[0]]=offset
        volts[pair[1]]=offset*factors[key]
    return volts

def sample(seed,layout,far=False,blind=False,lab=False):
    rng=Random(seed)
    rows=[]
    for i in range(4 if lab else 64):
        key=rng.getrandbits(63)
        signs=tuple(rng.choice((-1,1)) for _ in range(3))
        masks=[signs,tuple(-v for v in signs)] if lab else list(product((-1,1),repeat=3))
        junk=rng.choice((-1,1))
        for mode in 'WT':
            c=make(key,mode,far)
            for mask in masks:
                pins=station(c,layout,mask,junk,blind)
                rows.append(dict(public=inputs(c),pins=pins,y=c['truth'],pair=i,world=mode))
    if lab:rng.shuffle(rows)
    return rows

def apply(tool,row):
    pins=tool['pins']
    public=row['public']
    readings={p:row['pins'][p] for p in pins}
    if pins:
        g=formula(tool['meter'],pins)(readings)
        value=formula(tool['score'],PRE+'g')({**public,'g':g})
    else:
        g=0
        data=dict(**public,f=1,r=public['a'],t=public['h'],v=public['s'],o=0)
        value=formula(tool['score'],POST)(data)
    action=1 if value>0 else -1
    return dict(public=public,readings=readings,g=g,choice=action,y=row['y'],hit=int(action==row['y']))

def rate(tool,rows):
    hits=sum(apply(tool,c)['hit'] for c in rows)
    fee=len(rows)*len(tool['pins'])/4
    return dict(hits=hits,n=len(rows),fee=fee,net=4*hits-fee)

def reference(layout):
    pins=PAIRS[layout.index('line')]
    return blueprint(pins,'*'.join(pins),'g')
