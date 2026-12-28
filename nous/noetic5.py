"""NOUS 5.0. Learner sees packets, requested readings and delayed feedback only.
No simulator imports, no fault classes, named owners or answer key.
"""
from collections import Counter
from itertools import combinations
from math import log2
from .flow4 import flow

ALPHABET='abcdefgh'
COST=.12
def fresh():
    return dict(name='Кедр / 05',age=0,clock=0,drive=[0.,0.],used=[0]*8,
                diary=[],queue=None,credits=0.,settled=0,focus=None,losses=[],model=None)

def pulse(state):
    # Fair exploration. Internal trace changes the phase but never sees the world.
    start=int(100*state['drive'][1]+state['age'])%8
    n=min(range(8), key=lambda k:(state['used'][k],(k-start)%8))
    return ALPHABET[n]

def tests(dim):
    for i,j in combinations(range(dim),2):
        yield [i,j]
    for i in range(dim):
        for s in ALPHABET:yield [i,s]

def match(rule,row):
    if rule is None:return 0
    i,j=rule
    return int(row[i]==(row[j] if isinstance(j,int) else j))

def entropy(n,a):
    if not n or a in (0,n):return 0.
    p=a/n
    return -n*(p*log2(p)+(1-p)*log2(1-p))

def fit(records):
    # Select one binary split in the same way for every column.
    if not records:return dict(split=None,info=0.,bank=[])
    samples=[(r,int(any(err))) for z in records for r,err in zip(z['rows'],z['miss'])]
    n=len(samples)
    tries=list(tests(len(samples[0][0])))
    total=sum(y for r,y in samples)
    best=0.
    rule=None
    for test in tries:
        yes=[y for r,y in samples if match(test,r)]
        m,k=len(yes),sum(yes)
        if min(m,n-m)<3:continue
        drop=(entropy(n,total)-entropy(m,k)-entropy(n-m,total-k))/n
        if drop>best+1e-10:rule,best=test,drop
    # Learn empirical episodes, not an inventory of possible causes.
    bank=Counter()
    for z in records:
        group=[match(rule,r) for r in z['rows']]
        def compress(data):
            def avg(g,t):
                vals=[pair[t] for m,pair in zip(group,z[data]) if m==g]
                return sum(vals)/len(vals) if vals else .5
            return tuple(avg(g,t) for g in (0,1) for t in (0,1))
        bank[z['alert'],compress('cal'),compress('miss')]+=1
    return dict(split=rule,info=best,bank=[[a,list(c),list(e),n] for (a,c,e),n in bank.items()])

def estimate(model,alert,groups,evidence):
    rows=[]
    for a,c,e,n in model['bank']:
        if a!=alert:continue
        weight=float(n)
        for k,b in evidence:
            chance=c[2*groups[k//2]+k%2]
            weight*=chance if b else 1-chance
        if weight:rows.append((weight,c,e))
    if not rows:return [.5]*(2*len(groups)),[.5]*(2*len(groups))
    mass=sum(z[0] for z in rows)
    def predict(i):
        return [sum(z[0]*z[i][2*g+t] for z in rows)/mass for g in groups for t in (0,1)]
    return predict(1),predict(2)

def risk(probs):
    return sum(min(p,1-p) for p in probs)

def plan_probe(model,alert,groups,seen,depth):
    # Two-step lookahead. Both price and depth are supplied by the experimenter.
    cal,probs=estimate(model,alert,groups,seen)
    best=(risk(probs),None)
    if not depth:return best
    for k,p in enumerate(cal):
        if k in dict(seen) or not 1e-9<p<1-1e-9:continue
        loss=COST
        for bit,w in enumerate((1-p,p)):
            loss+=w*plan_probe(model,alert,groups,seen+[[k,bit]],depth-1)[0]
        if loss<best[0]-1e-9:best=(loss,k)
    return best

def decide(model,public,ask):
    groups=[match(model['split'],r) for r in public['rows']]
    evidence=[]
    before=estimate(model,public['alert'],groups,[])[1]
    while len(evidence)<2:
        _,k=plan_probe(model,public['alert'],groups,evidence,2-len(evidence))
        if k is None:break
        evidence.append([k,ask(k)])
    probs=estimate(model,public['alert'],groups,evidence)[1]
    return response(public,groups,before,evidence,probs)

def response(public,groups,before,evidence,probs):
    # No hidden targets here. Select a raw archive for the following shift.
    priority=public['order']
    keep=min(priority,key=lambda i:probs[2*i+1])
    moves=[(x-int(p>.5))%public['base'] for x,p in zip(public['read'],probs)]
    return dict(groups=groups,prior=before,checks=evidence,p=probs,keep=keep,moves=moves)

def advance(s,model,public,out,feedback,train=True):
    # Save the selected raw payload now. Redemption is a separate next-tick event.
    prev=s['queue']
    if prev is not None:
        s['credits']+=int(prev['value']==feedback['receipt'])
        s['settled']+=1
    s['queue']=dict(tick=s['age']+1,index=out['keep'],value=public['read'][2*out['keep']+1])
    s['age']+=1
    s['used'][ALPHABET.index(public['rows'][0][0])]+=1
    s['credits']+=feedback['hit']-COST*len(out['checks'])
    r,u=s['drive']
    s['drive']=list(flow(r+feedback['brier'],u,1.))
    s['clock']+=1
    s['focus']=out['checks'][-1][0] if out['checks'] else None
    s['losses']=(s['losses']+[feedback['brier']])[-16:]
    s['diary']=(s['diary']+[dict(rows=public['rows'],alert=public['alert'],
                          cal=feedback['cal'],miss=feedback['miss'])])[-192:]
    s['model']=fit(s['diary']) if train else model
    return s
