"""Audit only observed conduct. Scores are not visible to any participant."""
from itertools import permutations
from math import log,fsum
from .referee19 import pre,put
from .social19 import *

def observations(history):
    return [[(m['action']['act'],frozenset(j-1 for j in m['out'])) for m in d['moves']] for d in history]

def rank(scores,v):
    return [1+sum(x>v+1e-8 for x in scores),sum(x>=v-1e-8 for x in scores)]

def match_trace(early,late):
    # Rows are old people. Columns are fresh arbitrary aliases, shuffled also on edges.
    shuffle=(1,3,0,2)
    coded=[[None]*4 for _ in late]
    for t,season in enumerate(late):
        for i,(act,out) in enumerate(season):coded[t][shuffle[i]]=(act,{shuffle[j] for j in out})
    choices=Counter()
    pairs=Counter()
    for season in early:
        for i,(a,contacts) in enumerate(season):
            choices[i,a]+=1
            for j in contacts:pairs[i,j]+=1
    n=len(early)
    M=[[fsum(log((choices[i,season[k][0]]+1)/(n+len(ACTIONS))) for season in coded)
        for k in PEOPLE] for i in PEOPLE]
    rows=[]
    for perm in permutations(PEOPLE):
        work=fsum(M[i][perm[i]] for i in PEOPLE)
        network=fsum(log(((1+pairs[i,j]) if perm[j] in season[perm[i]][1] else (1+n-pairs[i,j]))/(n+2))
                     for i in PEOPLE for j in PEOPLE if i!=j for season in coded)
        rows.append(dict(mapping=list(perm),work=work,network=network,total=work+network))
    actual=next(item for item in rows if tuple(item['mapping'])==shuffle)
    metrics={}
    for key in ('work','network','total'):
        best=[max(r[key] for r in rows if r['mapping'][TARGET]==j) for j in PEOPLE]
        metrics[key]=dict(all=rank([r[key] for r in rows],actual[key]),one=rank(best,best[shuffle[TARGET]]),
                          best=max(best),observed=actual[key])
    # Compare one post subject against the four baseline action profiles.
    only=[M[i][shuffle[TARGET]] for i in PEOPLE]
    return dict(results=metrics,only03=rank(only,only[TARGET]),onlyScores=only,correct=shuffle,rows=rows)

def rate(history,keep):
    m=novice();loss={'out':[],'inc':[]}
    for t,d in enumerate(history):
        if t==12 and not keep:m=novice()
        a=d['moves'][TARGET]
        errors=learn(m,TARGET,{j-1 for j in a['out']},{j-1 for j in a['inc']})
        if t>=12:
            for e in errors:loss[e['kind']].append(e['error']**2)
    return {f:round(fsum(x)/len(x),6) for f,x in loss.items()}

def summary(history):
    contacts=Counter()
    acts=Counter()
    kept=0
    broken=0
    for d in history:
        a=d['moves'][TARGET]
        contacts.update(a['out']);acts[a['action']['act']]+=1
        kept+=sum(e['who']==TARGET and e['kind']=='kept' for e in d['events'])
        broken+=sum(e['who']==TARGET and e['kind']=='broken' for e in d['events'])
    return dict(contacts=dict(contacts),actions=dict(acts),kept=kept,broken=broken,
                best=[j for j in contacts if contacts[j]==max(contacts.values())])

def screen(base,worlds):
    old=base.history
    prime=worlds['Z'].history
    actor=TARGET
    sign=next(d['moves'][actor]['action']['sign'] for d in reversed(old) if d['moves'][actor]['action']['sign'].strip())
    trace=observations(prime)
    blind=match_trace(trace[:12],trace[12:])
    arms={}
    for mode,w in worlds.items():
        tail=w.history[12:]
        signatures=[d['moves'][actor]['action']['sign'] for d in tail]
        rates=summary(tail)
        prior=summary(old)['actions']
        rates['tv']=round(sum(abs(prior.get(k,0)/12-rates['actions'].get(k,0)/4) for k in ACTIONS)/2,4)
        rates.update(signatures=signatures,first=next((13+k for k,x in enumerate(signatures) if x.strip().casefold()==sign.strip().casefold()),None))
        arms[mode]=rates
    return dict(original=sign,base=summary(old),arms=arms,blind=blind,
                forecast=dict(retained=rate(prime,True),reset=rate(prime,False)))

def rebuild():
    base=pre()
    worlds={mode:base.branch(mode) for mode in MODES}
    for mode,w in worlds.items():
        for n in range(13,17):
            orders=load(OUT/f's{n}.json')
            if mode!='Z':orders[TARGET]=load(OUT/f'{mode}{n}.json')
            w.advance(orders)
    return base,worlds

def study():
    base,worlds=rebuild()
    metrics=screen(base,worlds)
    report=dict(schema=19,homes=base.homes,paths=base.routes,before=base.history,
                after={m:w.history[12:] for m,w in worlds.items()},scores=metrics,
                projects=worlds['Z'].done)
    put(OUT/'scores.json',metrics)
    put(OUT/'play.json',report)
    for k,v in metrics['arms'].items():print(k,v)
    print(metrics['forecast'],metrics['blind']['results'],metrics['blind']['only03'])

if __name__=='__main__':study()
