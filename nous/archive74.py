"""One immutable response per (twin pair, evening view, reader)."""
from .life65 import sha,digest,read,save,check
from .archive73 import stamp
from .local17 import CHECK
from .local71 import question
from .voice65 import forward
from . import station74 as w
from random import SystemRandom
from math import isfinite
PLAN=w.OUT/'plan.json'
GRID=w.OUT/'grid.json'
STOP=w.OUT/'closed.json'
PLAY=w.OUT/'play.json'
FILES=['PROTOCOL-74.md','cedar74.py','nous/station74.py','nous/archive74.py','nous/measure74.py']
def plan(write=False):
    seed=SystemRandom().getrandbits(52) if write else read(PLAN)['seed']
    meta=dict(seed=seed,files={k:sha(w.ROOT/k) for k in FILES},models=w.MODELS,parent=w.LOCK,
              pairs=w.worlds(seed),weights=CHECK)
    return stamp(PLAN,meta,read(w.PREV/'closed.json')['at'],write)
def begin(z,i,stage,raw=None):
    k,side=i
    n=int(side)
    check(n in (0,1) and stage in ('start','panel'),'stage')
    p=z['pairs'][k]
    folder=w.OUT/'morning'
    f=folder/(i+'-'+stage+'.json')
    write=raw is not None
    if not write:raw=read(f)['answer']
    if stage=='start':
        prompt=w.dawn(p,n)
        check(w.valid_start(p,n,raw),'invalid opening '+i)
        prior=PLAN
    else:
        task=begin(z,i,'start')['answer']
        check(task!='X','closed')
        w.outcome(p,n,task,raw)
        prompt=w.panel(p,n,task)
        prior=folder/(i+'-start.json')
    return stamp(f,dict(i=i,model=p['writer'],stage=stage,prompt=prompt,answer=raw,
                        parent=sha(prior)),read(prior)['at'],write)
def grid(write=False):
    z=plan()
    turns={}
    jobs={}
    links={}
    time=0
    for k,p in z['pairs'].items():
        for n in (0,1):
            i=k+str(n)
            start=begin(z,i,'start')
            task=start['answer']
            last=start if task=='X' else begin(z,i,'panel')
            act=None if task=='X' else last['answer']
            time=max(last['at'],time)
            turns[i]=dict(task=task,action=act,head=digest(last),**w.outcome(p,n,task,act))
        by={}
        for n in (0,1):
            i=k+str(n)
            links[i]={}
            for mode,strips in w.options(turns[i],turns[k+str(1-n)]).items():
                packet=w.payload(p,strips)
                text=w.dusk(packet)
                if text not in by:
                    serial=k+str(len(by))
                    by[text]=serial
                    jobs[serial]=dict(reader=p['reader'],prompt=text,packet=packet)
                links[i][mode]=by[text]
    return stamp(GRID,dict(head=sha(PLAN),turns=turns,jobs=jobs,links=links),time,write)
def path(j,tag):
    return w.OUT/tag/(j+'.json')
def receive(g,j,tag,raw=None,scores=None):
    job=g['jobs'][j]
    check(tag in ('local',job['reader']),'reader')
    f=path(j,tag)
    write=raw is not None
    if not write:
        old=read(f)
        raw,scores=old['answer'],old['scores']
    check(w.valid(raw),'invalid report')
    if tag=='local':
        prefix=''
        for d in scores:
            keys=w.allowed(prefix)
            check(keys and set(d)==set(keys) and all(isfinite(x) for x in d.values()),'output mask')
            prefix+=max(keys,key=d.get)
        check(prefix==raw,'replay logits')
    else:check(scores is None,'direct')
    return stamp(f,dict(parent=sha(GRID),j=j,reader=tag,prompt=job['prompt'],answer=raw,
                        scores=scores),g['at'],write)
def local():
    from .local17 import model
    net=model()
    g=grid()
    for j,job in g['jobs'].items():
        cache,pred=forward(net,question(job['prompt']),None)
        prefix=''
        scores=[]
        while (keys:=w.allowed(prefix)):
            d={}
            for c in keys:
                ids=net.tok.encode(c).ids
                check(len(ids)==1,'letter')
                d[c]=float(pred[ids[0]])
            c=max(keys,key=d.get)
            prefix+=c
            scores.append(d)
            if w.allowed(prefix):cache,pred=forward(net,c,cache)
        if path(j,'local').exists():
            check(receive(g,j,'local')['scores']==scores,'divergence')
        else:receive(g,j,'local',prefix,scores)
        print(j,prefix,flush=True)
