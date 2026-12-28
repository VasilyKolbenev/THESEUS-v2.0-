"""Additional descriptive interventions on a fixed observer history. Never fed back."""
from itertools import product
from random import Random
from . import cedar68 as r,measure68 as m
from .life65 import read,save,sha,check
OUT=r.OUT/'lens.json'
GRID=list(map(list,product([0,1],repeat=4)))

def pack(bits):return ''.join(map(str,bits))
def idx(x):return int(pack(x),2)
def part(rows,k):
    touched=[a for a in rows if a['changed'][k]]
    return dict(n=len(rows),changed=len(touched),strict=sum(a['strict'] and a['bought'][k] for a in rows),
           need=sum(a['strict'] for a in rows),erase=sum(a['bought'][k]!=a['shuffled'][k] for a in rows),
           shuffled=sum(a['shuffled'][k] and a['strict'] for a in rows),
           fragile=sum(a['strict'] and a['bought'][k] and a['changed'][k] for a in rows),
           switches=[sum(a['toggle'][k][j] for a in rows) for j in range(4)])

def view(write=False):
    from .sol68 import choose
    from .terra68 import choose as other
    r.programs()
    original=read(r.OUT/'play.json')
    check(sha(r.OUT/'play.json')==read(r.STOP)['play'],'life seal')
    hist={'sol':[],'terra':[]}
    details=[]
    for a in original['tape']:
        t,p=a['t'],a['x']
        item=dict(t=t,phase=a['phase'],strict=a['strict'],bought={},changed={},toggle={},shuffled={},maps={})
        for name,fn in [('sol',choose),('terra',other)]:
            h=hist[name]
            scores=[r.decision(fn,h,v,t) for v in GRID]
            act=scores[idx(p)]
            check(act==a['actions'][name],'actual')
            scrambled=[v[0] for v in h]
            Random(t+3701).shuffle(scrambled)
            cut=[[xp,*row[1:]] for xp,row in zip(scrambled,h,strict=True)]
            item['shuffled'][name]=r.decision(fn,cut,p,t)
            item['bought'][name]=act
            item['changed'][name]=min(scores)!=max(scores)
            item['toggle'][name]=[int(scores[idx(p)^(8>>j)]!=act) for j in range(4)]
            item['maps'][name]=pack(scores)
            r.advance(h,r.memory(p,act,a['pay'][act]))
        details.append(item)
    groups={k:{name:part([a for a in details if a['phase']==k],name) for name in hist} for k in m.LABELS}
    data=dict(source=sha(r.ROOT/'nous/lens68.py'),parent=sha(r.STOP),groups=groups,details=details)
    if write:save(OUT,data)
    check(read(OUT)==data,'what-if replay')
    return data
if __name__=='__main__':
    import sys
    print(view('--write' in sys.argv)['groups'])
