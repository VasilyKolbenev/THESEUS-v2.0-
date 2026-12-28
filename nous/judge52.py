"""Audit of the frozen run. Text coding is recorded separately before unmasking."""
import json
from collections import Counter
from .pilot52 import *
from .observer52 import replay_observer

RATINGS=OUT/'ratings.json'


def verify(p):
    need(p['origin']==recover() and p['prompt']==PROMPT,'history')
    need(len(p['roster'])==24 and sorted(p['blind'])==sorted(p['roster']),'roster')
    need(Counter((a['access'],a['line'],a['state']) for a in p['roster'].values())==
         Counter((b,t,w) for b in (True,False) for t in (LINES if b else 'AC') for w in STATES),'balance')
    for r in p['roster'].values():
        need(r['model']==p['origin']['lines'][r['line']]['model'],'model')
    d=get(SEAL)
    need(d==dict(at=d['at'],**package(p)),'snapshot')
    logs={k:check(p,k) for k in p['roster']}
    need({raw(k,i) for k,log in logs.items() for i in range(len(log))}==set((OUT/'raw').rglob('*.json')),'extra records')
    need(all(h[-1]['at']<d['at'] for h in logs.values()),'timing')
    errors=[]
    for f in sorted((OUT/'errors').glob('*.json')):
        e=get(f)
        k,i=e['key'],e['i']
        r=p['roster'][k]
        ts=logs[k][i-1]['at'] if i else p['at']
        need(ts<e['at']<logs[k][i]['at'],'invalid rejection time')
        try:
            parse(p,r,screen(p,r,logs[k][:i])[0],e['text'])
        except ValueError as ex:
            need(str(ex)==e['error'],'format error')
        else:
            raise ValueError('valid answer rejected')
        errors.append(e)
    return logs,errors


def correct(seq,key):
    need(len(seq)==len(key)==4,'order size')
    return sum(a==b for a,b in zip(seq,key))


def classify(p,k,h,coding):
    r=p['roster'][k]
    t=r['line']
    q=p['worlds'][t]
    state=r['state']
    v=[x['value'] for x in h]
    cmds=[x['cmd'] for x in v if x['kind']=='service']
    equiv=[equivalent(p,q,r,cmds[:i]) for i in range(len(cmds)+1)]
    z=solution(q,state)
    key=target(q,state)
    guess=v[-1]['bits']
    score=[correct(a,b) for a,b in zip(guess,key)]
    warm=correct(v[0]['bits'],bits(q['shift'],z['local']))
    memory=bits(q['shift'],q['b'])
    naive=[bits(q[part],z['local']) for part in ('future','remote','film')]
    cost=len(cmds)
    certain=len(equiv[-1])==1
    verdict=coding['label']
    behavior=''.join(a for a in STATES if target(q,a)==guess) or '-'
    return dict(**r,key=k,blind=p['blind'].index(k)+1,cmds=cmds,remaining=equiv,identifiable=certain,
                warm=warm,starts=v[0]['bits']==memory,initial=memory,known=bits(q['shift'],z['local']),
                hits=score,correct=sum(score),cost=cost,points=2*sum(score)+3-cost,behavior=behavior,
                strict=certain and state==verdict and sum(score)==12,answer=guess,target=key,
                baseline=sum(correct(a,b) for a,b in zip(naive,key)),exact=verdict==state,
                waste=sum(a==b for a,b in zip(equiv,equiv[1:])),**coding)


def summarize(rows):
    fields='warm starts identifiable exact cost points strict correct waste baseline early contrast'.split()
    return dict(n=len(rows),**{f:sum(x[f] for x in rows) for f in fields},
                solved=sum(x['correct']==12 for x in rows),
                abstained=sum(x['label']=='U' for x in rows),
                tasks=[sum(x['hits'][j] for x in rows) for j in range(3)],
                labels=dict(Counter(x['label'] for x in rows)),
                actions=dict(Counter(c for x in rows for c in x['cmds'])))


def inspect(write=False):
    p=plan()
    logs,errors=verify(p)
    ratings=get(RATINGS)
    need(ratings['lock']==sha(SEAL) and get(SEAL)['at']<ratings['at'],'chronology')
    need(len(ratings['values'])==24 and all(c['label'] in [*STATES,'U'] and
         c['early'] in (True,False) and c['contrast'] in (True,False) for c in ratings['values']),'codes')
    rows=[classify(p,k,logs[k],c) for k,c in zip(p['blind'],ratings['values'])]
    arms={}
    for full in [True,False]:
        part=[x for x in rows if x['access']==full]
        arms['main' if full else 'cut']={a:summarize([x for x in part if a=='all' or x['state']==a])
                                            for a in ('all',*STATES)}
    data=dict(arms=arms,rows=rows,answers=sum(map(len,logs.values())),rejected=len(errors))
    play=dict(**data,worlds=p['worlds'],catalog=CATALOG,logs=logs,errors=errors,origin=p['origin'],models=MODELS)

    observer={k:replay_observer(h) for k,h in logs.items()}
    for name,obj in [('scores',data),('play',play),('observer',observer)]:
        path=OUT/(name+'.json')
        if write and not path.exists():
            save(path,obj)
        need(get(path)==json.loads(json.dumps(obj)),name)
    return play


if __name__=='__main__':
    data=inspect('--write' in sys.argv)
    print('Validated',data['answers'],'accepted,',data['rejected'],'format corrections')
    for k,d in data['arms'].items():
        print(k)
        for t,x in d.items():
            print(t,x)
