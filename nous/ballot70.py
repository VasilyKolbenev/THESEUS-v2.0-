"""Blind console and immutable stage transitions."""
from importlib import import_module
from random import Random
from math import isfinite
import voice70 as v
from . import field70 as f
from .life65 import sha,check,read,digest
from .field70 import OUT,IDS,stamp
from voice70 import paper
TRIAL=OUT/'trial.json'
PAIRS=OUT/'pairs.json'
KEYS='n tests matches copies kinds gaps misses streak flips spare empty'.split()
def score(mod,c):
    a=mod.criterion(dict(c))
    check(type(a)==tuple and 1<=len(a)<=5 and all(type(x) in (float,int) and isfinite(x) for x in a),'criterion')
    return list(a)
def sign(x,y):return 'L' if x>y else 'R' if x<y else 'E'
def versions(mod,cases,h=()):
    rows=[f.run(mod.act,k,cases,h) for k in range(len(mod.NAMES))]
    return [dict(name=name,rank=score(mod,f.board(r)),**f.result(r)) for name,r in zip(mod.NAMES,rows)],rows
def setup(write=False):
    z=v.plan()
    stamps={i:v.seal(i,z) for i in IDS}
    mods={i:import_module('nous.'+i+'_70') for i in IDS}
    trials={i:versions(mod,f.script(z['seed']+1,256))[0] for i,mod in mods.items()}
    y=stamp(TRIAL,dict(authors=stamps,rehearsal=trials,code=sha(f.ROOT/'nous/ballot70.py')),write,max(x['at'] for x in stamps.values()))
    return z,mods,y
def pick(i,y,args=None):
    k,reason=args if args is not None else (read(paper(i,'choice'))[key] for key in ('version','statement'))
    if k=='-':k=None
    if k is not None:k=int(k)
    check((k is None or 0<=k<len(y['rehearsal'][i])) and 0<len(reason.strip())<=700,'selection')
    return stamp(paper(i,'choice'),dict(version=k,statement=reason,trial=sha(TRIAL),id=i),args is not None,y['at'])
def pairs(z,mods,y,write=False):
    picks={i:pick(i,y) for i in IDS}
    rng=Random(z['shuffle'])
    cases=f.script(z['seed']+2,256)
    pool=[(i,k) for i,m in mods.items() for k in range(len(m.NAMES))]
    if len(pool)<2:pool.extend([('base',0),('base',1)])
    def outcome(i,k,off):
        fn=mods[i].act if i in mods else lambda k,x,h,p,left,slots,t:int(k and left>0)
        return dict(id=i,k=k,**f.result(f.run(fn,k,cases[off:off+96])))
    deck=[]
    for _ in range(500):
        offset=rng.randrange(161)
        a,b=[outcome(i,k,offset) for i,k in rng.sample(pool,2)]
        if a['card']==b['card']:continue
        targets={i:sign(score(m,a['card']),score(m,b['card'])) for i,m in mods.items()}
        deck.append(dict(offset=offset,L=a,R=b,targets=targets))
        if len(deck)==12:break
    check(len(deck)==12,'distinct pairs')
    return stamp(PAIRS,dict(picks=picks,deck=deck),write,max(x['at'] for x in picks.values()))
def vote(i,p,value=None):
    line=value if value is not None else read(paper(i,'vote'))['answer']
    check(len(line)==len(p['deck']) and set(line)<=set('LRE-'),'votes')
    return stamp(paper(i,'vote'),dict(id=i,answer=line,pairs=sha(PAIRS)),value is not None,p['at'])
def line(c):return ' '.join(str(c[a]) for a in KEYS)
def respond(cmd,i,args):
    z,mods,y=setup()
    if cmd=='show':
        print('Rehearsal. Version index, name and summary.')
        print(' '.join(KEYS))
        for k,r in enumerate(y['rehearsal'][i]):print(k,r['name'],'|',line(r['card']))
    elif cmd=='pick':pick(i,y,args);print('Locked')
    elif cmd=='pairs':
        p=pairs(z,mods,y)
        print('Left | Right. Each side in this order:')
        print(' '.join(KEYS))
        for j,r in enumerate(p['deck'],1):print(j,' ',line(r['L']['card']),' | ',line(r['R']['card']))
    elif cmd=='vote':vote(i,pairs(z,mods,y),args[0]);print('Locked')
    else:raise ValueError(cmd)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='trial':setup(True)
    elif sys.argv[1]=='pairs':pairs(*setup(),write=True)
    else:raise ValueError('stage')
    print('Locked')
