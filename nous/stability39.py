"""Descriptive sensitivity to new world draws, after scoring. No new model turns."""
from random import Random
from .office39 import OUT,get,save,sha,need
from .routes39 import trials,run

def stability():
    scores=get(OUT/'scores.json')
    m=[scores['scores'][n]['methods'] for n in ('1','2','3','4')]
    versions={tuple(sorted(v[k].items())) for v in m for k in ('start','end')}
    rng=Random(390039)
    out={}
    for far in [False,True]:
        data=[[] for _ in m]
        for _ in range(100):
            rows=trials(rng.getrandbits(52),far)
            totals={}
            for key in versions:
                f=dict(key)
                totals[key]=sum(run(f,c)['net'] for c in rows)
            for i,v in enumerate(m):
                data[i].append(totals[tuple(sorted(v['end'].items()))]-totals[tuple(sorted(v['start'].items()))])
        out['far' if far else 'main']={str(i):dict(deltas=a,wins=sum(x>0 for x in a),ties=a.count(0),
                 mean=sum(a)/len(a)) for i,a in enumerate(data,1)}
    return dict(seed=390039,source=sha(OUT/'scores.json'),series=out)

if __name__=='__main__':
    r=stability()
    f=OUT/'sensitivity.json'
    if not f.exists():save(f,r)
    need(get(f)==r,'Stability draws')
    for test,rows in r['series'].items():
        print(test,[(n,v['wins'],v['ties'],v['mean']) for n,v in rows.items()])
