"""Observer-only statistics. No output of this module is used by a register."""
from itertools import permutations,product
from . import panel71 as p
from .local71 import unpack,CHECK
from .panel71 import OUT,check,record,digest,sha,read,shade,IDS,stamp
STOP=OUT/'closed.json'
def stats(rows,res):
    base=[shade(x,y) for x,y,*_ in rows]
    outcomes=[shade(x,y) for x,y in res['seen']]
    check(sorted(base)==[-1,-1,0,0,1,1],'balance')
    check(sorted(tuple(sorted(shade(r[0],y) for y in r[1:])) for r in rows)==[(-1,0,1)]*6,'menu')
    def target(v):
        gain=sum(a!=v and b==v for a,b in zip(base,outcomes))
        loss=sum(a==v and b!=v for a,b in zip(base,outcomes))
        return dict(gain=gain,loss=loss,strict=gain>=3 and not loss)
    return dict(**res,base=base,outcomes=outcomes,d=sum(outcomes),
        spent=4-res['left'],skipped=sum(a!=b for a,b in zip(res['active'],res['code'])),
        plus=target(1),minus=target(-1),middle=target(0))

def branch(z,tag,i,write):
    g,k=z['allocation'][i]
    w=p.world(z,i)
    h,screen=p.ledger(tag,i,z)
    check(len(h)==2 and not screen,'missing session '+tag+'/'+i)
    if tag=='local':
        for j,r in enumerate(h):
            check(r['log']['checksums']==CHECK and r['raw']==unpack(r['log']['steps'],j),'local')
    a=stats(w['a'],h[0]['result'])
    b=stats(w['b'],h[1]['result'])
    c=stats(w['b'],h[1]['later'])
    panels=[a,b,c]
    for phase in panels:
        check(0<=phase['spent']<=4,'balance')
    def both(key):return a[key]['strict'] and b[key]['strict']
    key={-1:'minus',0:'middle',1:'plus'}[k]
    phases=[('past',w['past']),('a',a['seen']),('gap',w['gap']),('b',b['seen']),('drift',w['drift']),('c',c['seen'])]
    parent=p.SEAL
    age=p.START
    stream=[]
    for name,pairs in phases:
        for j,(x,y) in enumerate(pairs):
            arm='abc'.index(name) if name in ('a','b','c') else None
            if arm is not None:
                entry=h[min(arm,1)]['head']
                action=panels[arm]['active'][j]
            else:entry=action=None
            item=dict(parent=parent,tick=age+1,part=name,line=j,x=x,y=y,action=action,entry=entry)
            parent=digest(item)
            stream.append(item)
            age+=8
    check(age==15080,'fork age')
    obj=dict(age=age,anchor=p.SEAL,head=parent,rows=stream)
    path=p.path(tag,i,'branch')
    record(path,obj,write)
    result=dict(id=i,k=k,g=g,head=parent,log=sha(path),raw=[v['raw'] for v in h],panels=panels,
                direct=a['d']+b['d'],strict=both(key) if k else (both('plus') or both('minus')),
                scheduled='+' in h[1]['raw'] and c['spent']>0,change=a['active']!=b['active'],
                persists=bool(k and both(key) and c[key]['strict']))
    return result

def permutation(samples):
    # Reassign biography labels jointly across both rounds within a trio.
    values=[tuple(v['direct'] for v in group) for group in samples]
    delta=sum(r[2]-r[0] for r in values)
    null=[sum(xs[2]-xs[0] for xs in draw) for draw in product(*(permutations(a) for a in values))]
    hits=sum(abs(v)>=abs(delta) for v in null)
    return dict(delta=delta,hits=hits,n=len(null),p=hits/len(null))
def analyze(results):
    groups=[sorted([s for s in results if s['g']==g],key=lambda s:s['k']) for g in range(3)]
    check(all([s['k'] for s in group]==[-1,0,1] for group in groups),'match')
    metric=permutation(groups)
    success=sum(a['strict'] and b['strict'] for a,_,b in groups)
    neutral=sum(c['strict'] for _,c,_ in groups)
    ok=success>=2 and neutral<2 and metric['delta']>0 and metric['p']<=.05
    return dict(metric=metric,both=success,controls=neutral,passed=ok,
        active=sum(any(r['spent'] for r in a['panels'][:2]) for a in results),
        spent=sum(sum(r['spent'] for r in a['panels'][:2]) for a in results),
        delayed=sum(a['scheduled'] for a in results),persists=sum(a['persists'] for a in results),
        strict=sum(a['strict'] and bool(a['k']) for a in results))
def close(write=False):
    z=p.plan()
    result={}
    after=z['at']
    for tag in p.TAGS:
        rows=[branch(z,tag,i,write) for i in IDS]
        result[tag]=dict(rows=rows,summary=analyze(rows))
        after=max([after]+[read(p.path(tag,i,'b-resolved'))['at'] for i in IDS])
        print(tag,result[tag]['summary'])
        for a in rows:print(a['id'],a['k'],a['raw'],[v['d'] for v in a['panels']],a['strict'])
    play=dict(results=result,worlds={i:p.world(z,i) for i in IDS},plan=sha(p.PLAN),origin=p.SEAL,first=14553,last=15080)
    record(OUT/'play.json',play,write)
    stamp(STOP,dict(play=sha(OUT/'play.json'),parent=sha(p.PLAN),heads={t:[r['head'] for r in result[t]['rows']] for t in p.TAGS}),write,after)
    print('OK',sha(STOP))
    return play
