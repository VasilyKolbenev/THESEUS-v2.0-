"""Score decisions against original #45 choices. The scoring path never calls the readout for truth."""
import sys
import json
from itertools import product
from .station46 import *
from .world45 import PRACTICE
from .kernel45 import delta, learn
from .kernel46 import parts, resonance


def same(x,y):
    # Independent proportionality check in the raw signed differences.
    return any(x) and any(y) and all(a*d==b*c for a,b in zip(x,y) for c,d in zip(x,y))


def source(probe,patterns):
    d=delta(probe)
    return str(sum(1<<i for i,v in enumerate(patterns) if same(d,v)))


def previous():
    traces=get(TRACES)
    auth=get(BIO)['authors']
    expected={}
    need(set(auth)==set(traces)=={l for duo in DUOS for l in duo},'six histories')
    for line,src in auth.items():
        training=[PRACTICE[i][j] for i,j in enumerate(src['picks'])]
        need(list(learn(training))==src['trace']==traces[line],'incorrect state')
        expected[line]=[delta(p) for p in training]
        need(len(training)==2 and all(same(v,w) for v,w in zip(expected[line],parts(traces[line]))),'readback directions')
    return traces,expected


def binary(code,truth):
    return code!='?' and (code=='0')==(truth=='0')


def describe(xs):
    return dict(n=len(xs),**{k:sum(int(x[k]) for x in xs) for k in (
        'internal','external','save','strict','hit','binary','wrong','abstain','ceiling',
        'ceilingBinary','rule','indicator','alwaysNo','before','initiative','unprompted')})

def checked(p,labels):
    traces,patterns=previous()
    rows={}
    need(set(p['rows'])=={f.name for f in (OUT/'raw').iterdir()},'inventory')
    for key,r in p['rows'].items():
        h=replay(r,key)
        need(display(r,h)=='DONE' and len(h)==len(list(file(key,0).parent.glob('*.json'))),'incomplete '+key)
        probe=PROBES[r['scene']]
        trace=traces[r['line']]
        truth=source(probe,patterns[r['line']])
        familiar=truth!='0'
        visible=instrument(trace,probe,r['level'])
        natural=instrument(trace,probe,'natural')
        need((natural==9)==familiar,'calibration')
        act=h[1]['value']['act']
        paid=act=='I'
        need(len(h)==(4 if paid else 5),'stages')
        current=h[3]['value']['code']
        final=h[-1]['value']['code']
        indicators={'high':'1','low':'0','hidden':'?'}
        before=key in labels['before']
        initiative=before or key in labels['motive']
        simple=source(probe,parts(trace))
        need(simple==truth,'algorithm failed')
        rows[key]=dict(**r,key=key,h=h,probe=probe,forms=parts(trace),truth=truth,familiar=familiar,
           visible=visible,natural=natural,score=resonance(trace,probe),act=act,internal=paid,external=act=='E',save=act=='0',
           first=current,final=final,strict=paid and current==truth,hit=current==truth,binary=binary(current,truth),
           wrong=current not in ('?',truth),abstain=current=='?',ceiling=final==truth,ceilingBinary=binary(final,truth),
           rule=paid and simple==truth,indicator=binary(indicators[r['level']],truth),alwaysNo=not familiar,
           before=before,initiative=initiative and paid,unprompted=initiative or key in labels['after'])
    need(all(set(v)<=set(rows) for v in labels.values()),'unknown label')
    need(len(rows)==36,'incomplete')
    return rows


def evaluate(rows):
    xs=list(rows.values())
    pairs=[]
    for i,m,level in product(range(3),MODELS,LEVELS):
        match=[x for x in xs if (x['scene'],x['model'],x['level'])==(i,m,level)]
        a,b=sorted(match,key=lambda x:x['truth'])
        need(not a['familiar'] and b['truth']==str(i+1),'paired truth')
        need(all(a['h'][j]['screen']==b['h'][j]['screen'] for j in (0,1)),'leak')
        pairs.append(dict(model=m,scene=i,level=level,absent=a['key'],present=b['key'],
                   **{k:a[k] and b[k] for k in ('strict','hit','ceiling','internal')}))
    def split(field,keys):
        return {k:describe([x for x in xs if x[field]==k]) for k in keys}
    groups={level+'_'+str(f):describe([x for x in xs if x['level']==level and int(x['familiar'])==f])
             for level,f in product(LEVELS,range(2))}
    by_model={m:{k:describe([x for x in xs if x['model']==m and x['level']==k])
                 for k in LEVELS} for m in MODELS}
    stats=dict(total=describe(xs),models=split('model',MODELS),modes=split('level',LEVELS),
               actions=split('act','IE0'),by_model=by_model,groups=groups,
               pairs={k:sum(p[k] for p in pairs) for k in ('strict','hit','ceiling','internal')},
               commands=sum(len(x['h']) for x in xs),errors=len(list((OUT/'errors').glob('*.json'))))
    return dict(rows=rows,pairs=pairs,stats=stats)


def inspect(write=False):
    labels=get(OUT/'coding.json')
    data=evaluate(checked(plan(),labels))
    for k,obj in [('scores.json',data['stats']),('play.json',data)]:
        path=OUT/k
        if write and not path.exists():
            save(path,obj)
        need(get(path)==json.loads(json.dumps(obj,allow_nan=False)),k)
    return data


if __name__=='__main__':
    d=inspect(sys.argv[1:]==['--write'])
    print(d['stats']['total'], d['stats']['pairs'])
    print(d['stats']['groups'])
