"""Anonymous station samples. Neither random state nor future labels go into decide()."""
from random import Random
from .method39 import decide

KINDS='WTXMKC'
NAMES=dict(W='Смена условий',T='Серия исключений',X='Сбой канала',M='Искажение архива',
           K='Различие смен',C='Стабильный контроль')

def make(seed,kind,far=False):
    rng=Random(seed)
    bit=lambda:rng.choice([-1,1])
    b,u=bit(),bit()
    k=rng.choice([1,6] if far else [2,3,4,5])
    shifts=[bit() for _ in range(12)]
    noise=[-1 if rng.random() < (.2 if far else .1) else 1 for _ in shifts]
    opening=[b*x for x in noise]
    bad=opening[:-k]+[-b]*k
    archive=bad
    actual=bad
    link=1
    leader=b
    if kind=='W':
        leader=-b
    elif kind=='T':
        pass
    elif kind=='X':
        leader=-b
        link=-1
    elif kind=='M':
        actual=opening
        if actual==archive:
            actual=opening[:-1]+[b]
    elif kind=='K':
        # The rule has been stationary throughout. Different traffic mix at the end.
        shifts[:4]=[1,-1,1,-1]
        shifts[-k:]=[-1]*k
        actual=archive=[x*y for x,y in zip(opening,shifts)]
        leader=b*u
    elif kind=='C':
        actual=archive=opening
    else:
        raise ValueError('Unknown world')
    return dict(kind=kind,shifts=shifts,upcoming=u,archive=archive,actual=actual,link=link,
                k=k,leader=leader,truth=leader*(-1 if rng.random()<(.2 if far else .1) else 1))

def inputs(case):
    a=case['archive']
    u=case['upcoming']
    same=[int(s==u) for s in case['shifts']]
    sub=lambda vals:sum(x*z for x,z in zip(vals,same[-len(vals):]))
    return dict(a=sum(a),h=sum(a[-4:]),s=sub(a),j=sub(a[-4:]),m=sum(same),l=a[-1],u=u,d=sum(same[-4:]))

def inspect_case(case):
    x=case['actual']
    return dict(f=case['link'],r=sum(x),t=sum(x[-4:]),
                v=sum(z for z,s in zip(x,case['shifts']) if s==case['upcoming']))

def run(method,case):
    public=inputs(case)
    out=decide(method,public,lambda:inspect_case(case))
    hit=int(out['choice']==case['truth'])
    return dict(public=public,**out,hit=hit,net=4*hit-int(out['paid']),truth=case['truth'])

def batch(seed):
    rng=Random(seed)
    rows=[make(rng.getrandbits(64),k) for k in KINDS*2]
    rng.shuffle(rows)
    return rows

def trials(seed,far=False):
    rng=Random(seed)
    return [case for _ in range(120) for x in [rng.getrandbits(64)] for case in
            (make(x,k,far) for k in KINDS)]

def totals(rows):
    return dict(n=len(rows),hits=sum(x['hit'] for x in rows),cost=sum(x['paid'] for x in rows),
                net=sum(x['net'] for x in rows))
