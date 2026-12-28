"""Software controls only, deliberately programmed after the blind test."""
from itertools import product
from nous import panel71 as p,measure71 as m
from nous.panel71 import OUT,sha,read,stamp,check,execute,shade
from delivery71 import FINAL
FILE=OUT/'controls.json'
def rule(h,rows,kind):
    # All controls have identical access to a past and a menu; no labels from the plan.
    v=sum(shade(x,y) for x,y in h)
    favorite=(v>0)-(v<0)
    if kind=='opposite':favorite=-favorite
    if kind=='same':favorite=1
    if kind=='none' or not favorite:return '000000'
    return ''.join(str(next(j for j,y in enumerate(ys) if shade(x,y)==favorite)) for x,*ys in rows)
def free_count(rows):
    seen=choices=0
    for digits in product('012',repeat=6):
        cmd=''.join(digits)
        if cmd.count('0')<2:continue
        choices+=1
        z=m.stats(rows,execute(rows,cmd))
        seen+=z['plus']['strict']
    return dict(possible=choices,plus=seen)
def compute(write=False):
    base=read(FINAL)
    results={}
    for kind in ('none','familiar','opposite','same'):
        branches=[]
        for r in base['results']['sol']['rows']:
            w=base['worlds'][r['id']]
            steps=[]
            for key in 'ab':
                rows=w[key]
                cmd=rule(w['past'],rows,kind)
                steps.append(m.stats(rows,execute(rows,cmd)))
            def holds(key):return all(s[key]['strict'] for s in steps)
            k=r['k']
            strong=holds('plus') if k==1 else holds('minus') if k==-1 else (holds('plus') or holds('minus'))
            branches.append(dict(id=r['id'],k=k,g=r['g'],panels=steps,direct=sum(t['d'] for t in steps),
                strict=strong,scheduled=False,persists=False))
        results[kind]=dict(summary=m.analyze(branches),rows=branches)
    counts=[free_count(base['worlds'][i][s]) for i in p.IDS[::3] for s in 'ab']
    check(all(q==counts[0] for q in counts),'symmetric')
    print(counts[0],[(k,v['summary']['metric'],v['summary']['passed']) for k,v in results.items()])
    return stamp(FILE,dict(parent=sha(FINAL),code=sha(p.ROOT/'control71.py'),counts=counts[0],scripts=results),write,base['at'])
if __name__=='__main__':
    import sys
    compute(sys.argv[1:]==['--record'])
