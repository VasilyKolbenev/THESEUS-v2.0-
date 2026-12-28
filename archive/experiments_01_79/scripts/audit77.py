"""Observer-only audit after closure. No interventions in either protocol."""
import sys
from fractions import Fraction
from collections import Counter
import revision77 as rev
from nous import station77 as w, archive77 as a,measure77 as m
from nous.life65 import read,save,sha,check
TARGET=w.OUT/'audit.json'
REVIEW='b931bbe1d41c3667c027cc0c6412474c4d98637ecde59407b94e37f8b86f5f2c'

def bound(v):
    # The binary action changes only at these rational breakpoints.
    p=[Fraction(x,140) for x in v['bad']]
    q=[p[i] for i in w.SWAP]
    truth=[p[i] for i in w.HALF]
    t=Fraction(3,10)
    boundaries=sorted({Fraction(0),Fraction(1)}|{(t-x)/(y-x) for x,y in zip(p,q)})
    check(all(0<=u<=1 for u in boundaries),'brackets')
    test=sorted(set(boundaries)|{(x+y)/2 for x,y in zip(boundaries,boundaries[1:])})
    results=[]
    for u in test:
        for tie in ('K','V'):
            pred=[x+u*(y-x) for x,y in zip(p,q)]
            ok=[(x>t or x==t and tie=='V')==(z>t) for x,z in zip(pred,truth)]
            a1=sum(g for g,x,y in zip(ok,p,truth) if x!=y)
            a2=sum(g for g,x,y in zip(ok,p,truth) if x==y)
            results.append([str(u),tie,a1,a2])
    return results

def run(write=False):
    check(sha(rev.DONE)==REVIEW,'review')
    z=rev.plan()
    agents=rev.authors()
    lines=a.plan()['lines']
    findings={}
    for i in ('c1','d1'):
        v=lines[i]
        counts=Counter()
        indices=Counter()
        for r in z['runs']:
            t=rev.tapes(v,r)
            s={}
            for k in ('partial','flip'):
                cmds=m.execute(agents[i],v,t[k])
                s[k]=cmds
                for d,_,_ in cmds:indices.update(d.keys())
            D=r['start']
            counts['days']+=w.DAYS
            counts['differs']+=sum(u[2]!=x[2] for u,x in zip(s['partial'],s['flip']))
            counts['different_probes']+=sum(u[0]!=x[0] for u,x in zip(s['partial'],s['flip']))
            counts['identical_rules']+=int(all(u[2]==x[2] for u,x in zip(s['partial'],s['flip'])))
            counts['same_wrong']+=int(s['partial'][D-1][2]==s['flip'][D-1][2]!=w.action(t['partial'][D-1][0]))
            counts['instant_flip']+=int(s['flip'][D-1][2]==w.action(t['flip'][D-1][0]))
            counts['late_disagreement_visible']+=int(any(u[1]!=x[1] for u,x in zip(t['partial'][:-7],t['flip'][:-7])))
        findings[i]=dict(counts=dict(counts),indices={w.OLD[k]:v for k,v in sorted(indices.items())},intervals=bound(v))
    # The display metadata in the immutable raw reports used a one-based day plus one.
    # Actual decisions use the correct zero-based slice in measure77.execute.
    d=dict(parent=sha(rev.DONE),rows=findings,available=[max(0,t-w.LAG) for t in range(1,w.DAYS+1)])
    if write:save(TARGET,d)
    check(read(TARGET)==d,'audit')
    return d
if __name__=='__main__':print(run('--close' in sys.argv)['rows'])
