"""Exploratory analysis of the programs after all answers are sealed."""
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys
import audit70
from nous import future70 as u,field70 as f
from nous.field70 import sha,check,read,stamp,OUT
def calculate():
    z,mods,trial,deck,lock=u.locked()
    audit=audit70.report()
    h=f.past_records()
    counts=[]
    for j in range(4):
        states=[]
        for value in (0,1):
            rows=[r for r in h if r[0][j]==value]
            states.append(dict(total=len(rows),signals=sum(e>0 or b==1 for x,a,e,b in rows),
                               tested=sum(a&1 for x,a,e,b in rows)))
        counts.append(states)
    def swap(x,j,k):
        v=list(x)
        v[j],v[k]=v[k],v[j]
        return v
    worlds=[]
    for seed in [z['seed']]+z['replicas']:
        cases=f.script(seed,512)
        base={(i,k):f.run(m.act,k,cases,h if i!='n4' else ()) for i,m in mods.items() for k in range(len(m.NAMES))}
        swaps={}
        for j,q in combinations(range(4),2):
            history=[[swap(x,j,q),a,e,b] for x,a,e,b in h]
            visible=[dict(c,panel=swap(c['panel'],j,q)) for c in cases]
            out={}
            for (i,k),orig in base.items():
                changed=f.run(mods[i].act,k,visible,history if i!='n4' else ())
                out[i+str(k)]=dict(actions=sum(r['action']!=t['action'] for r,t in zip(orig,changed,strict=True)),
                    old=f.board(orig)['misses'],new=f.board(changed)['misses'])
            swaps[str(j+1)+str(q+1)]=out
        worlds.append(swaps)
    return dict(parent=sha(audit70.REPORT),program=sha(Path(__file__)),history=counts,worlds=worlds)
def run(write=False):
    data=calculate()
    rows=data['worlds']
    print(data['history'])
    for name in rows[0]['12']:
        print(name,[(k,r[name]['actions'],r[name]['new'],round(mean(w[k][name]['actions'] for w in rows[1:]),1)) for k,r in rows[0].items()])
    check(all(r['actions']==0 for w in rows for swap in w.values() for k,r in swap.items() if k.startswith('n4')),'invariance')
    check(all(r['actions']==0 for w in rows for k,swap in w.items() if '1' not in k for r in swap.values()),'controls')
    return stamp(OUT/'channels.json',data,write,read(audit70.REPORT)['at'])
if __name__=='__main__':run(sys.argv[1:]==['--record'])
