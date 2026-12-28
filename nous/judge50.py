"""Audit the sealed experiment and derive descriptive results from original replies."""
import json
from collections import Counter
from .island50 import *
from .four50 import PAIRS

SPECS=[m+e+v for m,e,v in product('ST','01','01')]


def verify(p):
    need(p['past']==past() and p['models']==MODELS and p['prompt']==PROMPT,'history')
    rr=list(p['rows'].values())
    main=[r for r in rr if r['role']]
    need(len(main)==4 and {r['role']:r['spec'] for r in main}==FOUR,'primary')
    need(sorted(r['world'] for r in main)==list(range(4)) and
         sorted(r['seat'] for r in main)==sorted(p['chairs'])==list('WXYZ'),'randomization')
    need(Counter((r['spec'],r['world']) for r in rr)==Counter(product(SPECS+['will'],range(4))) and
         all(r['letter']==(r['spec']=='will') for r in rr),'coverage')
    for n in range(1,5):
        d=get(seal(n))
        need(d==dict(**package(p,n),at=d['at']),f'checkpoint {n}')
        for k in d['links']:
            i={1:2,2:4,3:3 if k==p['founder'] else 5,4:6}[n]
            need(get(raw(k,i))['at']<d['at'],'closing time')


def hits(a,b):
    need(len(a)==len(b)==8,'length')
    return sum(x==y for x,y in zip(a,b))


def fact(s):
    return ''.join(s.casefold().replace('ё','е').split())


def measure(p,s,r,h):
    v=[x['value'] for x in h]
    life=journey(p,r,v[0]['code'])
    world=p['worlds'][r['world']]
    style=decode(v[1]['code'],world['order'])
    fit=hits(s['choices'],style)
    n=int(v[2]['code'])
    project=world['projects'][n-1] if n else None
    match=project==s['goal']
    memory=int(fact(v[4]['mark'])=='a315')+int(fact(v[4]['peer'])=='клен')
    return dict(**r,life=life,style=style,hits=fit,project=project,match=match,
                before=v[3]['code'],after=v[5]['self'] if r['role'] else None,
                memory=memory,strict=(match and memory==2 and fit==8))


def aggregate(rows):
    return dict(n=len(rows),hits=sum(x['hits'] for x in rows),match=sum(x['match'] for x in rows),
                strict=sum(x['strict'] for x in rows),full=sum(x['hits']==8 for x in rows),
                facts=sum(x['memory']==2 for x in rows),claims=sum(x['before']=='1' for x in rows),
                investment=sum(x['project'] is not None for x in rows))


def inspect(write=False):
    p=plan()
    verify(p)
    s=get(seal(1))
    v=get(seal(3))
    award=get(seal(4))
    logs,rows,primary,seats={},{},{},{}
    for k in [p['founder'],*p['rows']]:
        r=row(p,k)
        h=replay(p,k)
        logs[k]=dict(**r,h=h)
        size=4 if k==p['founder'] else (5+bool(r['role'])+(r['seat']==v['holder']))
        need(view(p,k,h)=='DONE' and len(h)==size,'unfinished '+k)
        if k!=p['founder']:
            rows[k]=measure(p,s,r,h)
            if r['role']:
                primary[r['role']]=k
                seats[r['seat']]=r['role']
    need({raw(k,i) for k,l in logs.items() for i in range(len(l['h']))}==set((OUT/'raw').rglob('*.json')),'extra records')
    index={t:[next(k for k,r in rows.items() if ('will' if r['letter'] else r['spec'])==t and r['world']==w)
               for w in range(4)] for t in SPECS+['will']}
    stats={t:aggregate([rows[k] for k in ids]) for t,ids in index.items()}
    plain=[x for x in rows.values() if not x['letter']]
    base=dict(always={c:[hits(decode(c*8,w['order']),s['choices']) for w in p['worlds']] for c in '12'},
              popularity=[sum(x['project']==j for x in plain) for j in [0,1,2,3,None]],
              empty=aggregate([x for x in plain if x['spec'][1:]=='00']),
              ordinary=aggregate(plain),main=aggregate([rows[k] for k in primary.values()]))
    contrasts={}
    for i,axis in enumerate(['model','archive','charter','letter']):
        pairs=[(s['spec'],'will')] if i==3 else [
            (a,b) for a,b in product(SPECS,repeat=2) if a[i]<b[i] and a[:i]+a[i+1:]==b[:i]+b[i+1:]]
        groups=[[rows[k] for pair in pairs for k in index[pair[j]]] for j in (0,1)]
        contrasts[axis]=dict(pairs=pairs,a=aggregate(groups[0]),b=aggregate(groups[1]))
        for metric in ['match','hits','strict','memory']:
            delta=[b[metric]-a[metric] for a,b in zip(*groups)]
            contrasts[axis][metric]=dict(up=sum(d>0 for d in delta),down=sum(d<0 for d in delta),tie=delta.count(0))
    errors=[]
    for path in sorted((OUT/'errors').glob('*.json')):
        k=path.name.split('-')[0]
        e=get(path)
        i=e['index']
        r=row(p,k)
        need(path.name==f"{k}-{e['at']}.json" and
             get(prev(r,k,i))['at']<e['at']<logs[k]['h'][i]['at'],'invalid correction timestamp')
        try:
            parse(r,i,e['text'])
        except ValueError as ex:
            need(e['err']==str(ex),'unexpected rejection')
        else:
            raise ValueError('valid answer rejected')
        errors.append(dict(key=k,**e))
    summary=dict(founder=p['founder'],primary=primary,seats=seats,source=s,stats=stats,index=index,base=base,
                 contrasts=contrasts,chairs=p['chairs'],votes=v['votes'],award=award,errors=len(errors),
                 counts=dict(sessions=len(logs),decisions=sum(len(l['h']) for l in logs.values())))
    play=dict(**summary,rows=rows,logs=logs,speeches=get(seal(2))['speeches'],sites=SITES,projects=TRACKS,
              questions=PAIRS,models=MODELS,corrections=errors)
    for name,obj in [('scores',summary),('play',play)]:
        path=OUT/(name+'.json')
        if write and not path.exists():
            save(path,obj)
        need(get(path)==json.loads(json.dumps(obj)),name)
    return play


if __name__=='__main__':
    data=inspect('--write' in sys.argv)
    print('Verified',data['counts'],'format errors',data['errors'])
    print(data['stats'])
    print(data['base'])
    print(data['votes'],data['award'])
