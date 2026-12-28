"""Audit of the adaptive observation study, no model service or generated replacements."""
from itertools import permutations, product
from collections import Counter
import json
import sys
from .station44 import *
from .field44 import receipt, PLACE, METHOD

CONDITIONS=('own','off','first','swap','ideal')
SWAP=tuple([1,2,3,0])


def checked_rows(p):
    data=authors(p)
    sealed=get(CUT)
    need(sealed['authors']==data and sealed['lock']==sha(PLAN),'boundary')
    rows={}
    tokens=set()
    for k,r in p['rows'].items():
        h=replay(p,k)
        need(display(p,r,h)=='DONE','missing screen '+k)
        if not h:
            need(r['stage']=='card' and data[r['line']]['goal']['place'] is None,'unaccounted case')
            continue
        need(len(h)==len(list(file(k,0).parent.glob('*.json'))),'wrong row count')
        tokens.add(k)
        if r['stage']=='write':
            need(h[-1]['at']<sealed['at'],'write after freeze')
        rows[k]=dict(**r,h=h)
    need({f.name for f in (OUT/'raw').iterdir()}==tokens,'inventory')
    return data,rows


def profile(data,line,kind):
    src=data[line]
    if kind=='own':
        return src['profile']
    if kind=='off':
        return ZERO
    if kind=='first':
        return src['trace'][0]['values'] if src['trace'] else ZERO
    if kind=='swap':
        return data[line[0]+str(SWAP[int(line[1])])]['profile']
    raise KeyError(kind)


def match(goal,choice,f):
    good=goal['place'] is not None
    hit=goal['place']==choice['place'] and good
    return dict(valid=good,focus=good and goal['place']==f,topic=hit,
        method=good and goal['method']==choice['method'],exact=hit and goal['method']==choice['method'],
        skip=choice['place'] is None,shadow=good and goal['place']==f and goal['method']=='T')


def totals(branches):
    seen=[q for q in branches if q['valid']]
    return dict(n=len(seen),unique=len({q['key'] for q in seen}),**{
        k:sum(q[k] for q in seen) for k in ('focus','topic','method','exact','skip','shadow')})


def evaluate(data,rows):
    table={(r['model'],r['scene'],r['focus']):k for k,r in rows.items() if r['stage']=='read'}
    cards={r['line']:k for k,r in rows.items() if r['stage']=='card'}
    need(len(table)==16,'missing readout')
    def item(line,i,f,card=False):
        k=cards[line] if card else table[line[0],i,f]
        author=data[line]
        rec=rows[k]['h'][0]
        need(view(i,f,author['text'] if card else None)==rec['screen'],'not the same screen')
        d=rec['value']
        return dict(line=line,scene=i,window=f,key=k,selected=d['place'],how=d['method'],
            receipt=receipt(i,d),**match(author['goal'],d,f))
    def donor(line,i,source):
        return item(line,i,attend(source,SCENES[i]['base']))
    cases={kind:[] for kind in (*CONDITIONS,'card')}
    changes={}
    for line,src in data.items():
        focus=[r['focus'] for r in src['trace']]
        goal=src['goal']['place']
        last=preview(src['profile'])[0]
        changed=bool(goal is not None and len(focus)>1 and focus[0]!=goal and last==goal and focus[-1]==goal)
        changes[line]=dict(cost=len(focus),initial=focus[0] if focus else None,final=last,corrected=changed,
            firstHit=bool(focus and focus[0]==goal),retained=bool(focus and last==goal and any(src['profile'])),
            top=goal==int(line[1]))
        for i in range(2):
            for kind in CONDITIONS:
                if kind=='ideal':
                    if goal is not None:
                        cases[kind].append(item(line,i,goal))
                else:
                    cases[kind].append(donor(line,i,profile(data,line,kind)))
        if goal is not None:
            cases['card'].append(item(line,0,attend(src['profile'],SCENES[0]['base']),True))
    for line,c in changes.items():
        c['gain']=sum(sum(int(v['focus']) for v in cases[kind] if v['line']==line)*sign for kind,sign in [('own',1),('first',-1)])
    summary={k:dict(total=totals(v),frames=[totals([x for x in v if x['scene']==i]) for i in range(2)],
         models={m:totals([x for x in v if x['line'][0]==m]) for m in 'ST'}) for k,v in cases.items()}
    counters={name:Counter() for name in ('topic','exact','focus')}
    orders=list(permutations(range(4)))
    # Cross all permutations within model, copying gains but never goal labels.
    for sol,terra in product(orders,repeat=2):
        assigned=[donor(m+str(j),i,data[m+str(perm[j])]['profile'])
                  for m,perm in [('S',sol),('T',terra)] for j in range(4) for i in range(2)]
        stat=totals(assigned)
        for name,counter in counters.items():
            counter[stat[name]]+=1
    comparison={}
    for name,counter in counters.items():
        own=summary['own']['total'][name]
        comparison[name]=dict(histogram={str(k):v for k,v in sorted(counter.items())},own=own,
                             equal=sum(n for q,n in counter.items() if q==own),
                             higher=sum(n for q,n in counter.items() if q>own),
                             mean=sum(k*v for k,v in counter.items())/576)
    return cases,dict(groups=summary,permutation=comparison,changes=changes)


def simple_scan(d):
    """Post hoc diagnostic among dial users. A fixed search with an explicit target."""
    spent=0
    same=0
    for line,src in d['authors'].items():
        if not src['trace']:
            continue
        wiring=d['wiring'][int(line[1])]
        for n in range(1,5):
            probe=calibrate(wiring,'ABCD'[:n])
            if probe['trace'][-1]['focus']==src['goal']['place']:
                break
        spent+=n
        for scene in SCENES:
            same+=int(attend(probe['profile'],scene['base'])==attend(src['profile'],scene['base']))
    return spent,same


def inspect(write=False):
    p=plan()
    data,rows=checked_rows(p)
    cases,stats=evaluate(data,rows)
    stats['count']=len(rows)
    stats['commands']=sum(len(v['h']) for v in rows.values())
    stats['errors']=len(list((OUT/'errors').glob('*.json')))
    res=dict(stats=stats,cases=cases,rows=rows,authors=data,places=list(PLACE),methods=METHOD,scenes=SCENES,wiring=p['perm'])
    for filename,obj in [('scores.json',stats),('play.json',res),('gains.json',{k:r['profile'] for k,r in data.items()})]:
        f=OUT/filename
        if write and not f.exists():
            save(f,obj)
        need(get(f)==json.loads(json.dumps(obj,allow_nan=False)),filename)
    return res


if __name__=='__main__':
    d=inspect(sys.argv[1:]==['--write'])
    stats=d['stats']
    print('Verified',stats['count'],'sessions,',stats['commands'],'accepted commands,',stats['errors'],'syntax retries.')
    for key,s in stats['groups'].items():
        print(key,s['total'],'per frame',[(z['topic'],z['exact']) for z in s['frames']])
    print(stats['permutation'])
    print(stats['changes'])
    print('Post hoc A..D search, (cost, same screens):',simple_scan(d))
