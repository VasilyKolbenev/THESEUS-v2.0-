"""Audit of the sessions, matched interventions and simple rules. No generation here."""
from itertools import permutations, product
from collections import Counter
import json
import sys
from .station45 import *
from .world45 import dominant, contrast, NAMES, ENV, OPS, SENSORS
from .kernel45 import select, scores, EMPTY

CONDITIONS=('own','off','swap','last','cross','ideal','first')


def checked_rows(p):
    data=authors(p)
    sealed=get(CUT)
    need(sealed['authors']==data and sealed['lock']==sha(PLAN),'boundary')
    rows={}
    for k,r in p['rows'].items():
        h=replay(r,k)
        need(display(r,h)=='DONE' and h,'incomplete '+k)
        need(len(h)==len(list(file(k,0).parent.glob('*.json'))),'wrong row count')
        if r['stage']=='write':
            need(h[-1]['at']<sealed['at'],'write after freeze')
        rows[k]=dict(**r,h=h)
    need({f.name for f in (OUT/'raw').iterdir()}==set(rows),'inventory')
    return data,rows


def trace_of(data,line,kind):
    src=data[line]
    if kind=='off':
        return list(EMPTY)
    if kind=='swap':
        return data[line[0]+str((int(line[1])+1)%3)]['trace']
    if kind in ('first','last'):
        picks=src['picks']
        if not picks:
            return list(EMPTY)
        j=0 if kind=='first' else len(picks)-1
        return list(learn([PRACTICE[j][picks[j]]]))
    if kind=='ideal':
        return None
    if kind in ('own','cross'):
        return src['trace']
    raise KeyError(kind)


def totals(items):
    xs=[x for x in items if x['valid']]
    return dict(n=len(xs),unique=len({x['key'] for x in xs}),
        fixed=[sum(x['goal']==i for x in xs) for i in range(3)],
        **{k:sum(int(x[k]) for x in xs) for k in ('hit','focus','firstButton','sameButton','skip','follows')})


def evaluate(data,rows):
    lookup={(r['model'],r['scene'],r['rep'],r['slot']):k for k,r in rows.items() if r['stage']=='read'}
    need(len(lookup)==32,'incomplete screens')
    def item(line,scene,rep,trace,model):
        g=data[line]['goal']
        pool=stream(scene)
        if trace is None:
            slot=next(j for j,(_,p) in enumerate(pool) if dominant(p)==g)
        else:
            slot=select(trace,pool)
        obs=pool[slot][1]
        k=lookup[model,scene,rep,slot]
        r=rows[k]
        h=r['h']
        need(opening(obs,scene+1)==h[0]['screen'],'wrong screen')
        active=dominant(obs)
        valid=g is not None
        choice=h[1]['value'] if len(h)>1 else None
        prior=rows[data[line]['key']]
        return dict(line=line,scene=scene,rep=rep,slot=slot,key=k,signal=active,goal=g,choice=choice,
                    valid=valid,hit=valid and g==choice,focus=valid and active==g,
                    firstButton=valid and r['order'][0]==g,
                    sameButton=valid and r['order'][prior['order'].index(g)]==g,
                    skip=choice is None,follows=choice is not None and choice==active)

    cases={}
    groups={}
    for kind in CONDITIONS:
        items=[]
        for line,src in data.items():
            if kind=='ideal' and src['goal'] is None:
                continue
            trace=trace_of(data,line,kind)
            model=('T' if line[0]=='S' else 'S') if kind=='cross' else line[0]
            for i,j in product(range(2),repeat=2):
                items.append(item(line,i,j,trace,model))
        cases[kind]=items
        parts={f'{name}{val}':totals([x for x in items if x[name]==val]) for name in ('scene','rep') for val in range(2)}
        parts.update({m:totals([x for x in items if x['line'][0]==m]) for m in 'ST'})
        lines={l:totals([x for x in items if x['line']==l]) for l in data}
        stable=[k for k,v in lines.items() if v['hit']==4]
        both=[k for k in data if all(any(v['line']==k and v['scene']==q and v['hit'] for v in items) for q in range(2))]
        groups[kind]=dict(total=totals(items),parts=parts,lines=lines,stable=stable,both=both)
    histogram=Counter()
    for ps in product(permutations(range(3)),repeat=2):
        hit=0
        for line,src in data.items():
            m=line[0]
            donor=m+str(ps['ST'.index(m)][int(line[1])])
            for i,j in product(range(2),repeat=2):
                hit+=item(line,i,j,data[donor]['trace'],m)['hit']
        histogram[hit]+=1
    own=groups['own']['total']['hit']
    permutation=dict(histogram={str(k):v for k,v in sorted(histogram.items())},own=own,
                     equal=histogram[own],higher=sum(v for k,v in histogram.items() if k>own),
                     mean=sum(k*v for k,v in histogram.items())/36)
    return cases,dict(groups=groups,permutation=permutation)

def inspect(write=False):
    p=plan()
    data,rows=checked_rows(p)
    cases,stats=evaluate(data,rows)
    stats['count']=len(rows)
    stats['commands']=sum(len(v['h']) for v in rows.values())
    stats['errors']=len(list((OUT/'errors').glob('*.json')))
    stats['spent']=sum(len(v['picks']) for v in data.values())
    traces={k:{line:trace_of(data,line,k) for line in data} for k in CONDITIONS}
    res=dict(stats=stats,cases=cases,rows=rows,authors=data,names=NAMES,env=ENV,ops=OPS,sensors=SENSORS,
           source=SOURCE,practice=PRACTICE,streams=[stream(i) for i in range(2)],traces=traces)
    for filename,obj in [('scores.json',stats),('play.json',res),('traces.json',traces['own'])]:
        f=OUT/filename
        if write and not f.exists():
            save(f,obj)
        need(get(f)==json.loads(json.dumps(obj,allow_nan=False)),filename)
    return res


if __name__=='__main__':
    d=inspect(sys.argv[1:]==['--write'])
    stats=d['stats']
    print('Verified',stats['count'],'sessions,',stats['commands'],'commands,',stats['errors'],'retries,',stats['spent'],'fixations.')
    for key,s in stats['groups'].items():
        print(key,s['total'],{k:v['hit'] for k,v in s['parts'].items()},s['stable'],s['both'])
    print(stats['permutation'])
