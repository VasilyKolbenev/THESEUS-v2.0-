"""Paired evaluations, register enumeration, and fixed non-LLM policies."""
from .sieve64 import *
from collections import Counter
import sys


def baseline(b,mode,old=()):
    if mode=='last':
        ids=sorted(LINES,key=lambda a:(-b[a]['w'],a))[:2]
        return sorted(a+b[a]['seen'][-1] for a in ids)
    def favor(a):
        return a+('K' if b[a]['seen'].count('K')>=4 else 'L')
    if mode=='wide':
        return [favor(a) for a in LINES if gain(b,[favor(a)],'seen')>(0 if favor(a) in old else FEE)]
    def merit(a):
        return abs(b[a]['seen'].count('K')-4)*(1 if mode=='freq' else b[a]['w'])
    return sorted(favor(a) for a in sorted(LINES,key=lambda a:(-merit(a),a))[:2] if merit(a)>0)


def best(b,old):
    return max((value(b,c,old),list(c)) for c in CODES)


def verify_design(p):
    old=get(HISTORY)['pilots']
    need(set(p['people'])==set(old),'cohort')
    need(len({k for t in p['phases'] for k in t})==60,'keys')
    for tag,x in p['people'].items():
        need(all(old[tag][f]==x[f] for f in ('polarity','block','model')),'lineage')
        need(p['phases'][0][x['a']]==dict(tag=tag,model=x['model']) and
             p['phases'][1][x['b']]==dict(tag=tag,model='T' if x['model']=='S' else 'S'),'swap models')
        for arm in ARMS:
            need(p['phases'][2][x['ends'][arm]]==dict(tag=tag,model=x['model'],arm=arm),'terminal')
        lay=p['layouts'][x['layout']]
        need(sorted(lay['perm'].values())==list(LINES) and all(k!=v for k,v in lay['perm'].items()),'shuffle')
        for year in (0,1):
            b=world(p,x,year)
            mirror=world(p,p['people'][old[tag]['twin']],year)
            for i,a in enumerate(lay['names']):
                d=b[a]
                n,w=ROLES[i]
                if year and i==2:w={'1':4,'2':8,'3':6}[x['layout']]
                need(len(d['seen'])==8 and d['w']==w and max(Counter(d['seen']).values())==n
                     and flip(d['seen'])==mirror[a]['seen'] and sorted(d['seen'])==sorted(d['test']),'stimulus')
                need(n==8 or d['seen']!=d['test'],'held out order')


def trial(b,cards,old,enabled,fee=None):
    if fee is None:fee=expense(cards,old)
    need(set(enabled)<=set(cards),'enabled')
    return dict(cards=list(cards),active=list(enabled),fee=fee,increment=gain(b,enabled),
                net=gain(b,enabled)-fee,forced=gain(b,cards)-fee)

def evaluate(p,tag,x):
    one,two=[world(p,x,i) for i in (0,1)]
    old=inherited(p,x)
    new=inherited(p,x,'update')
    first=trial(one,old,(),at(x['b'])['cards'])
    first['top'],first['target']=best(one,())
    ends={}
    for arm,k in x['ends'].items():
        c=inherited(p,x,arm)
        ends[arm]=trial(two,c,old,at(k)['cards'],0 if arm=='frozen' else expense(new,old))
    u=ends['update']
    u['top'],u['target']=best(two,old)
    changes=Counter()
    for a,c in old:
        d=dict(new).get(a)
        changes['dropped' if d is None else 'kept' if d==c else 'inverted']+=1
    changes['added']=len(set(dict(new))-set(dict(old)))
    controls={}
    for mode in ('last','freq','weight','wide'):
        c=baseline(one,mode)
        d=baseline(two,mode,c)
        controls[mode]=dict(one=c,two=d,first=value(one,c),second=value(two,d,c))
    return dict(**x,tag=tag,first=first,endsData=ends,changes=dict(changes),controls=controls,
                bytes=[chip(x[k]).read_bytes()[0] for k in ('a','b')],boards=[one,two])

def count(rows):
    out={k:sum(r[k] for r in rows) for k in ('fee','net','forced','increment')}
    if 'top' in rows[0]:
        out.update(top=sum(r['top'] for r in rows),
                   optimal=sum(r['top']==r['forced'] for r in rows))
    out.update(full=sum(r['cards']==r['active'] for r in rows),
               none=sum(not r['active'] for r in rows),enabled=sum(len(r['active']) for r in rows))
    return out


def summary(rows):
    return dict(n=len(rows),first=count([r['first'] for r in rows]),
        **{a:count([r['endsData'][a] for r in rows]) for a in ARMS},
        changes={q:sum(r['changes'].get(q,0) for r in rows) for q in ('kept','added','dropped','inverted')},
        controls={m:[sum(r['controls'][m][y] for r in rows) for y in ('first','second')]
                  for m in ('last','freq','weight','wide')})


def scores(rows):
    g=summary(rows)
    models={m:summary([r for r in rows if r['model']==m]) for m in MODELS}
    layouts={i:summary([r for r in rows if r['layout']==i]) for i in '123'}
    def criterion(k):
        return g[k]['optimal']>=9 and all(t[k]['optimal']>=4 for t in models.values())
    passed=dict(first=criterion('first'),
        update=criterion('update') and all(t['update']['optimal']>=2 for t in layouts.values()),
        use=all(t['update']['net']>max(0,t['frozen']['net'],t['shuffle']['net']) for t in models.values())
            and all(t['update']['net']-t['frozen']['net']>=(0 if i=='3' else 1) for i,t in layouts.items()))
    return dict(total=g,models=models,layouts=layouts,passed=passed,complete=all(passed.values()),
                errors=sum(len(get(f)['errors']) for f in LOCKS),responses=sum(len(t)
                    for f in LOCKS for t in get(f)['records'].values()))


def inspect(write=False):
    p=plan()
    verify_design(p)
    for s in range(3):verify(p,s)
    rows=[evaluate(p,k,x) for k,x in p['people'].items()]
    stats=scores(rows)
    logs={k:[at(k,j) for j in range(2 if s==1 else 1)] for s,d in enumerate(p['phases']) for k in d}
    play=dict(rows=rows,logs=logs,scores=stats)
    for k,obj in [('scores',stats),('play',play)]:
        path=DIR/(k+'.json')
        if write and not path.exists():save(path,obj)
        need(get(path)==obj,k)
    return play


if __name__=='__main__':
    print(inspect('--write' in sys.argv)['scores'])
