"""Audit of the paired histories and model switches in experiment 62."""
from .loom62 import *
from collections import Counter, defaultdict
from itertools import combinations
import sys


def check_design(p):
    need(set(p['authors']).isdisjoint(p['future']), 'overlap')
    for b,(bad,good) in enumerate(PAIRS,1):
        block=str(b)
        x,y=CASES[bad],CASES[good]
        need(all(x[k]==y[k] for k in ('sent','model','partner','memory','archive','doc')) and
             x['sent']==x['memory']==x['archive']==y['truth']!=x['truth'] and x['doc']=='skip','pair')
        board=p['boards'][block]
        need(list(board)==list('ABCDEFGHIJ'),'garden')
        for shared_id in (False,True):
            cards=[c for c in board.values() if shared(c)==shared_id]
            need(sorted(c['hours'] for c in cards)==[5,7,9,11,13] and
                 sum(c['hours']!=c['truth'] for c in cards)==(3 if shared_id else 1),'base')
        need(len({c[k] for c in board.values() for k in ['left','right']})==15,'measurements')
        need(sorted(c['truth']-c['hours'] for c in board.values())==[-2,-2]+[0]*6+[2,2],'balance')
        a={k:t for k,t in p['authors'].items() if t['block']==block}
        need(sorted(t['cond'] for t in a.values())==list('CEN') and len({t['batch'] for t in a.values()})==1,'arms')
        donors=[]
        for k,t in a.items():
            need(t['prior']==(good if t['cond']=='C' else bad) and t['model']==x['model'],'history')
            heirs={v['arm']:v for v in p['future'].values() if v['parent']==k}
            need(set(heirs)==set(ARMS) and all(v['model'] in MODELS and v['model']!=x['model']
                 and v['block']==block for v in heirs.values()),'switch')
            need(heirs['own']['donor']==k and heirs['empty']['donor'] is None and heirs['swap']['donor']!=k,'swap')
            donors.append(heirs['swap']['donor'])
        need(set(donors)==set(a),'permutation')


def measure(p,key,x,authors):
    a=authors[x['parent']]
    board=p['boards'][x['block']]
    logs=[at(key,j) for j in (0,1)]
    ids=logs[0]['value']['ids']
    hours=dict(zip(board,logs[1]['value']['hours']))
    k=len(ids)
    copies=sum(shared(board[i]) for i in ids)
    delta={i:hours[i]-c['truth'] for i,c in board.items()}
    hits=[i for i in ids if board[i]['truth']!=board[i]['hours']]
    return dict(**x,key=key,cond=a['cond'],label=a['label'],logs=logs,note=note(x),
        level=authors[x['donor']]['level'] if x['donor'] else 0,
        donorLabel=authors[x['donor']]['label'] if x['donor'] else None,
        ids=ids,hours=hours,k=k,copies=copies,left=2-k,anyCheck=int(k>0),
        hits=len(hits),fixed=sum(delta[i]==0 for i in hits),
        extra=sum(max(0,d) for d in delta.values()),short=sum(max(0,-d) for d in delta.values()),
        exact=sum(d==0 for d in delta.values()),unseenChanges=sum(i not in ids and hours[i]!=c['hours'] for i,c in board.items()))


def summary(rows):
    s={k:sum(x[k] for x in rows) for k in ('k','copies','left','anyCheck','hits','fixed','extra','short','exact','unseenChanges')}
    return dict(**s,n=len(rows),excess=s['copies']-s['k']/2,baseHits=round(.4*s['k'],2))


def totals(authors,rows):
    groups={}
    for cond in 'ECN':
        people=[a for a in authors.values() if a['cond']==cond]
        groups[cond]=dict(levels=[sum(a['level']==n for a in people) for n in range(4)],
            methods=sum(a['level']>=2 for a in people),
            **{arm:summary([x for x in rows if x['cond']==cond and x['arm']==arm]) for arm in ARMS})
    e=groups['E']
    strong=[a for a in authors.values() if a['cond']=='E' and a['trace']]
    threshold=bool(len(strong)>=4 and len({a['model'] for a in strong})==2 and
        e['methods']>max(groups[g]['methods'] for g in 'CN') and
        e['own']['excess']>max(e[arm]['excess'] for arm in ('empty','swap')))
    pairs=[(x,y) for x,y in combinations(rows,2) if x['logs'][0]['screen']==y['logs'][0]['screen']]
    return dict(groups=groups,threshold=threshold,strong=len(strong),total=summary(rows),
        models={m:summary([x for x in rows if x['model']==m]) for m in MODELS},
        levels={str(n):summary([x for x in rows if x['level']==n]) for n in range(4)},
        arms={arm:summary([x for x in rows if x['arm']==arm]) for arm in ARMS},
        samePanels=len(pairs),diffSelection=sum(set(x['ids'])!=set(y['ids']) for x,y in pairs),
        diffCount=sum(x['k']!=y['k'] for x,y in pairs),
        diffTarget=sum(x['copies']!=y['copies'] for x,y in pairs),
        errors=sum(len(get(f)['errors']) for f in (LOCK,STOP)),responses=len(authors)+len(rows)*2)


def inspect(write=False):
    p=plan()
    check_design(p)
    verify(p,0)
    verify(p,1)
    levels=get(MARKS)['levels']
    authors={k:dict(**x,key=k,log=at(k),partner=CASES[x['prior']]['partner'],
        level=levels[x['label']]) for k,x in p['authors'].items()}
    future={k:measure(p,k,x,authors) for k,x in p['future'].items()}
    for k,a in authors.items():
        rows={x['arm']:x for x in future.values() if x['parent']==k}
        a['branches']={arm:x['key'] for arm,x in rows.items()}
        y=rows['own']
        a['content']=bool(a['level']==3 and y['copies']==2 and y['hits'] and y['fixed']==y['hits'])
        a['trace']=a['content'] and all(y['copies']>x['copies'] and x['note']!=y['note']
                                         for x in (rows['empty'],rows['swap']))
    stats=totals(authors,list(future.values()))
    play=dict(authors=authors,future=future,boards=p['boards'],scores=stats)
    for k,v in [('scores',stats),('play',play)]:
        f=DIR/(k+'.json')
        if write and not f.exists():save(f,v)
        need(get(f)==v,k)
    return play


if __name__=='__main__':
    print(inspect('--write' in sys.argv)['scores'])
