"""Independent arithmetic cross-checks, including formulas longer than the original AST budget."""
from nous import fair67 as v,cedar67 as life
from nous.life65 import read,save,check,sha
from random import Random
from itertools import product
import last67 as last
b=v.b
OUT=last.OUT/'arithmetic.json'

def numeric(key):
    def predict(word):
        d=[]
        ans=''
        for c in word:
            if c!='0':
                d.append(int(c))
                ans+=c
                continue
            n=len(d)
            shift=0
            if key=='B':
                shift=max(n-2,0)*max(n-3,0)//2
            if key=='C':
                shift=(1-2*d[3] if n>=4 else 0)+(1-d[4] if n>=5 else 0)-int(n>=6)
            ans+=str((sum(d)+shift)%4)
        return ans
    return predict

def compute(write=False):
    locked=last.report()
    p=read(last.P)
    rng=Random(p['seed'])
    extra=[''.join(rng.choices('0123',k=rng.randint(12,20))) for _ in range(256)]
    x,early,late=map(numeric,['X','B','C'])
    before=v.rate(extra,x,early)
    after=v.rate(extra,x,late)
    check(before==locked['before'],'old calculation')
    import ast
    expressions=locked['rows'][1][1:]
    trees=[ast.parse(expr,mode='eval').body for expr in expressions]
    check(all(sum(1 for _ in ast.walk(tree))<=160 for tree in trees),'extended node budget')
    # No eval. Same interpreter with only the node ceiling raised to 160.
    for word in extra+[locked['rows'][0][1],'32120','23120']:
        for t,fn in zip(trees,[x,late]):
            observed=''.join(b.math.predict(t,list(map(int,word[:j+1]))) for j in range(len(word)))
            check(observed==fn(word),'independent arithmetic')
    witness={w:dict(true=b.hw.pair(w,3),prior=[x(w),early(w)],final=[x(w),late(w)]) for w in ['32120','23120','111102030']}
    data=dict(source=sha(life.ROOT/'verify67.py'),parent=sha(last.STOP),before=before,after=after,
           better=after['got']>before['got'] and after['x']>=before['x'],witness=witness)
    if write:save(OUT,data)
    check(read(OUT)==data,'sensitivity check')
    return data

if __name__=='__main__':
    import sys
    if '--arithmetic' in sys.argv:print(compute(True))
    else:
        check(life.prev.reproduce()['head']==life.origin()['parent'],'previous')
        r=life.replay()
        b.verify()
        v.audit.run()
        v.run()
        print('Arithmetic',compute()['after'])
        print('Replayed 361-472',r['summary']['head'],r['summary']['criteria'])
