"""Audit only recorded evidence. Separate functional attribution from costly intervention."""
from collections import Counter
from .network21 import *

def replay(i,tag):
    w=genesis(i) if tag=='main' else snapshot(i,12)
    out=[]
    for n in (range(1,13) if tag=='main' else range(13,15)):
        f=OUT/tag/str(i+1)
        a=load(f/f'a{n}.json')
        row=act(w,a,tag)
        if row!=load(f/f'r{n}.json') or w!=snapshot(i,n,tag):raise ValueError((i,tag,n))
        out.append(row)
    return out

def simple(rows):
    # No key or language model. Just record the single missing service in each packet.
    guessed=['?']*4
    for r in rows:
        p=r['obs'];lost=[p['journal'] is None,p['forecast'] is None,p['transport']==0,p['classes']==0]
        if sum(lost)==1:guessed[lost.index(True)]=p['offline']
    return ''.join(guessed)

def score(rows,idx):
    current=rows[idx];key=current['truth']['wiring'];a=current['order']
    rule=simple(rows[idx-4:idx])
    return dict(answer=a['wiring'],guess=a['inputs'],key=key,
         exact=a['wiring']==key,
         correct=sum(x==y for x,y in zip(a['wiring'],key)),
         pair=set(a['inputs'])==set(key[:2]),mechanical=rule,ruleOK=rule==key)

def audit():
    parent=load(OLD/'state'/'032.json')
    export=dict(schema=21,origin=4446,homes=parent['homes'],paths=parent['paths'],cities=[])
    for i in range(4):
        if load(OUT/'schedule'/f'{i+1}.json')!=seed(i):raise ValueError('schedule')
        d={k:replay(i,k) for k in TAGS}
        data=d['main'];a=score(data,4);b=score(data,9)
        b['priorCorrect']=sum(x==y for x,y in zip(a['answer'],b['key']))
        b['complement']=set(RACKS)-set(a['guess'])==set(b['key'][:2])
        aged=genesis(i)['city']
        item=dict(city=aged['name'],model=aged['model'],population=aged['population'],
                  periods=d,first=a,second=b,choices=dict(Counter(r['order']['power'] for r in data)),
                  hits=sum(r['hit'] for r in data),served=sum(r['total'] for r in data),
                  exactSignals=sum(len(r['obs']['forecast'] or [])==1 for r in data),
                  forks={t:d[t][0]['order']['power'] for t in TAGS[1:]})
        export['cities'].append(item)

    actors=export['cities'];allrows=[r for c in actors for r in c['periods']['main']]
    measure={k:{field:sum(int(c[k][field]) for c in actors) for field in ('exact','correct','pair','ruleOK')} for k in ('first','second')}
    measure.update(choices=dict(Counter(r['order']['power'] for r in allrows)),
                   served=sum(c['served'] for c in actors),
                   hits=sum(c['hits'] for c in actors),
                   forks={t:dict(Counter(c['forks'][t] for c in actors)) for t in TAGS[1:]})
    export['score']=measure
    return export

if __name__=='__main__':
    data=audit()
    put(OUT/'play.json',data)
    put(OUT/'scores.json',data['score'])
    print(data['score'])
