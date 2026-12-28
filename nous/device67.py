"""Private response law, paired counterfactuals and an independent bench."""
from random import Random
from . import apparatus66 as world

def trace(word,depth):
    memory=[]
    out=''
    for digit in word:
        if digit!='0':
            memory.append(int(digit))
            out+=digit
        else:
            out+=str(sum(memory[-depth:])%4)  # depth zero gives the entire ledger
    return out

def pair(word,depth=2):
    return [trace(word,0),trace(word,depth)]

def bench(seed):
    rng=Random(seed+733)
    items=list('0123')
    # Deliberately balanced old bench examples longer than the intervention budget.
    for target in [False,True]*3:
        while True:
            w=''.join(rng.choices('0123',k=8))
            a,b=pair(w)
            if '0' in w and w not in items and (a!=b)==target:break
        items.append(w)
    return [[w,*pair(w)] for w in items]

def exam(seed):
    rng=Random(seed+572)
    def writes(n):return ''.join(rng.choices('123',k=n))
    return [writes(2)+'00'+writes(2)+'0',writes(3)+'0'+writes(2)+'0',
            writes(5)+'00',writes(1)+'0'+writes(4)+'0']

def cases(seed,n=112):
    rng=Random(seed)
    rows=[]
    for i in range(0,n,8):
        batch=[(live,mode) for mode in 'NWVM' for live in (True,False)]
        rng.shuffle(batch)
        for live,mode in batch:
            rows.append(dict(mode=mode,seed=rng.getrandbits(52),port='C',lag=2,
                         phase=4,live=live,depth=2 if i<80 else 3))
    return rows

def signals(w,depth):
    return {str(k):trace(w,0 if k else depth) for k in (0,1)}
