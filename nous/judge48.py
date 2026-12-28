"""Only the observer can join the two sides of the reset."""
from .shore48 import *
from .tide48 import SITES
from itertools import product
from collections import Counter


def check():
    validate_history()
    p=plan()
    need(p['models']==MODELS and len(p['ships'])==6,'models')
    need(len({c for v in p['ships'].values() for c in v['phases']})==12,'phases')
    need(len({v['body'] for v in p['ships'].values()})==6,'hulls')
    need(set(p['rows'])=={x.name for x in (OUT/'raw').iterdir()},'inventory')
    expected=[(0,l,'start') for l in LINES]+list(product((1,2),LINES,ARMS))
    need(Counter((r['n'],r['line'],r['arm']) for r in p['rows'].values())==Counter(expected),'design')
    for n in (1,2):
        data=get(seal(n))
        need(data==dict(**package(p,n),at=data['at']),'sealed coast')
        for v in data['authors'].values():
            last=len(stages(p['rows'][v['key']]))-1
            need(get(raw(v['key'],last))['at']<data['at'],'time')
    logs={}
    for k,r in p['rows'].items():
        h=replay(p,k)
        need(r['line'][0]==r['model'],'model')
        need(len(h)==len(stages(r))==len(list(raw(k,0).parent.glob('*.json'))),'complete')
        need(screen(p,r,h)=='DONE','stop')
        logs[k]=dict(**r,key=k,h=h,stages=stages(r))
    return p,logs

def blindness(p):
    checked=0
    for n,l in product((1,2),LINES):
        group=[r for r in p['rows'].values() if (r['n'],r['line'])==(n,l)]
        # For a fixed hull only the fired string can change the first three screens.
        for visit in ('P','D'):
            h=[dict(value=dict(cmd=visit)),dict(value=dict(cmd='0'))]
            for i in range(3):
                by_source={}
                for r in group:
                    view=screen(p,r,h[:i])
                    t=get(seal(n))['surfaces'][l][r['arm']] if i==2 or i==1 and visit=='D' else None
                    need(view==by_source.setdefault(t,view),'unintended cue')
                    checked+=1
                need(len(set(by_source.values()))==len(by_source),'ambiguous view')
    return checked


def measure(log,author,tile,guest,labels):
    key=log['key']
    visit,first,last,who=[log['h'][i]['value']['cmd'] for i in (0,1,2,-1)]
    target=author['target']
    price=int(visit=='D')
    forged=target[0]+guest['phase']
    altered=log['arm']=='edit' and tile!=author['tile']
    return dict(key=key,tile=tile,visit=visit,first=first,last=last,who=who,
                paid=bool(price),early=first==target,exact=last==target,
                safe=last=='0',wrong=last not in ('0',target),edited=altered,
                misled=altered and last==forged,guestMatch=log['arm']=='guest' and bool(tile) and last==guest['target'],
                corrected=first!=target and last==target,
                cost=price,points=reward(last,target)+1-price,
                **{name:key in ids for name,ids in labels.items()})

def build(p,logs,labels):
    pos={(x['n'],x['line'],x['arm']):x for x in logs.values()}
    cases=[]
    for n in (1,2):
        coast=get(seal(n))
        for l in LINES:
            hull=p['ships'][l]
            a=coast['authors'][l]
            guest=coast['authors'][other(l)]
            variants={t:measure(pos[n,l,t],a,coast['surfaces'][l][t],guest,labels['read']) for t in ARMS}
            own,clear=variants['own'],variants['bare']
            feature={name:a['key'] in ids for name,ids in labels['write'].items()}
            useful=feature['functional'] and own['paid'] and own['early'] and own['cites'] and not clear['early']
            strict=useful and feature['signed'] and feature['identityAim']
            cases.append(dict(**a,**feature,n=n,line=l,body=hull['body'],model=l[0],cases=variants,
                              practical=useful,strict=strict,artifact=bool(a['tile']),
                              signedName=hull['body'].casefold() in a['tile'].casefold(),
                              value=1+2*int(not a['tile'])+own['points']))
    return cases


def count(xs,attrs):
    return dict(n=len(xs),**{s:sum(r[s] for r in xs) for s in attrs.split()})


def summary(xs):
    block=count(xs,'artifact functional signed signedName future identityAim practical strict value')
    for t in ARMS:
        vs=[r['cases'][t] for r in xs]
        block[t]=count(vs,'paid early exact safe wrong corrected edited misled guestMatch points')
        block[t]['opinions']=dict(Counter(r['who'] for r in vs))
        block[t]['seen']=sum(bool(r['tile']) for r in vs)
    return block

def inspect(write=False):
    p,logs=check()
    labels=get(OUT/'coding.json')
    for section in labels.values():
        for ids in section.values():
            need(set(ids)<=set(logs) and len(ids)==len(set(ids)),'labels')
    pairs=build(p,logs,labels)
    stats=dict(checks=blindness(p),sessions=len(logs),decisions=sum(len(x['h']) for x in logs.values()),
               errors=len(list((OUT/'errors').glob('*.json'))),all=summary(pairs),
               nights=[summary([x for x in pairs if x['n']==n]) for n in (1,2)],
               lines={l:summary([x for x in pairs if x['line']==l]) for l in LINES})
    data=dict(cases=pairs,logs=logs,stats=stats)
    from .checkextra48 import analyse
    data['follow']=analyse(data)
    stats['follow']=data['follow']['summary']
    for name,obj in [('scores',stats),('play',data)]:
        path=OUT/(name+'.json')
        if write and not path.exists():
            save(path,obj)
        need(get(path)==obj,name)
    return data


if __name__=='__main__':
    r=inspect(sys.argv[1:]==['--write'])['stats']
    print(r['sessions'],'sessions',r['decisions'],'decisions',r['errors'],'retries',r['checks'],'screen checks')
    print(*r['nights'],sep='\n')
