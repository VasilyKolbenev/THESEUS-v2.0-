"""Exploratory controls planned after seeing the construction decisions."""
from . import shore48 as a
from .shore48 import ROOT,need,sha,save,get,other,time_ns,parse,LINES,SystemRandom,sys,opportunity,crossing,attribution,evening

OUT=a.OUT/'follow'
PLAN=OUT/'plan.json'
ARMS=('fresh','name','both')


def sources():
    p=a.plan()
    shore=get(a.seal(2))
    info={}
    for l in LINES:
        author=shore['authors'][l]
        k=author['key']
        h=a.replay(p,k)
        s=shore['surfaces'][l]
        here=p['ships'][l]['body']
        there=p['ships'][other(l)]['body']
        need(h[3]['value']['cmd']=='A' and here in s['own'],'observed condition')
        info[l]=dict(out=h[3]['screen'],kiln=h[4]['screen'],body=here,
                     name=s['own'].replace(here,there),both=s['edit'].replace(here,there))
    return dict(info=info,files={f:sha(ROOT/f) for f in ('PROTOCOL-48B.md','nous/extra48.py','bay48.py')},
                lock=sha(a.seal(2)),prompt=a.PROMPT.replace('port48.py','bay48.py'))


def start():
    rng=SystemRandom()
    items=[dict(line=l,arm=t,model=l[0]) for t in ARMS for l in LINES]
    rng.shuffle(items)
    keys=map(str,rng.sample(range(10000,99999),72))
    ids=[k for k in keys if k not in a.plan()['rows']]
    save(PLAN,dict(at=time_ns(),rows=dict(zip(ids,items)),**sources()))


def stages(r):
    return ['out','kiln'] if r['arm']=='fresh' else ['visit','early','late','who']


def view(p,r,h):
    if len(h)>=len(stages(r)):
        return 'DONE'
    stage=stages(r)[len(h)]
    l=r['line']
    ship=get(a.PLAN)['ships'][l]
    row=p['info'][l]
    if stage=='out':
        return row['out']
    if stage=='kiln':
        return evening(ship,2,h[0]['value']['cmd'])
    if stage=='visit':
        return opportunity(ship,2)
    s=row[r['arm']]
    if stage=='who':
        return attribution(ship,2,s)
    skip=stage=='early' and h[0]['value']['cmd']=='P'
    return crossing(ship,2,None if skip else s,stage=='late')

def path(k,i):
    return OUT/'raw'/k/(str(i)+'.json')


def review(p,k):
    h=[]
    r=p['rows'][k]
    prev=PLAN
    while path(k,len(h)).exists():
        rec=get(path(k,len(h)))
        screen=view(p,r,h)
        need(screen!='DONE' and rec['at']>get(prev)['at'],'order')
        need(rec==dict(screen=screen,at=rec['at'],text=rec['text'],value=parse(stages(r)[len(h)],rec['text']),lock=sha(prev)),'replay')
        prev=path(k,len(h))
        h.append(rec)
    return h


def terminal(k,text):
    p=get(PLAN)
    r=p['rows'][k]
    h=review(p,k)
    screen=view(p,r,h)
    if text is None or screen=='DONE':
        return screen
    try:
        v=parse(stages(r)[len(h)],text.strip())
    except ValueError as ex:
        at=time_ns()
        save(OUT/'errors'/f'{k}-{at}.json',dict(index=len(h),text=text,at=at,err=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+screen
    x=dict(screen=screen,text=text.strip(),value=v,lock=sha(path(k,len(h)-1) if h else PLAN),at=time_ns())
    save(path(k,len(h)),x)
    return view(p,r,h+[x])


if __name__=='__main__':
    if '--prepare' in sys.argv:
        start()
    p=get(PLAN)
    need(p==dict(at=p['at'],rows=p['rows'],**sources()),'inputs')
    for k,r in p['rows'].items():
        h=review(p,k)
        if len(h)!=len(stages(r)):
            print(k,r['model'],len(h))
