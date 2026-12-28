"""Persist command, mail and observation before making the next decision available."""
from random import SystemRandom
import re
from math import isfinite
from .life65 import sha,digest,read,save,check
from .archive73 import stamp
from .local17 import CHECK
from .local71 import question
from .voice65 import forward
from . import station75 as w
PLAN=w.OUT/'plan.json'
GRID=w.OUT/'grid.json'
STOP=w.OUT/'closed.json'
PLAY=w.OUT/'play.json'
FILES=['PROTOCOL-75.md','cedar75.py','nous/station75.py','nous/archive75.py','nous/measure75.py']
def plan(write=False):
    seed=SystemRandom().getrandbits(52) if write else read(PLAN)['seed']
    content=dict(seed=seed,files={k:sha(w.ROOT/k) for k in FILES},models=w.MODELS,parent=w.LOCK,
                 world=w.setup(seed),weights=CHECK)
    return stamp(PLAN,content,read(w.PREV/'closed.json')['at'],write)
def route(z,name):
    i=name[:2]
    suffix=name[2:]
    check(suffix in ('','E1','C1','E2','C2'),'name')
    sub=z['world']['lines'][i]
    return sub,[(i if t==0 else i+suffix[0]+'1',t,suffix[0]) for t in range(int(suffix[1]) if suffix else 0)]
def mailkey(model,msg):
    return model+'-'+msg
def letter(z,key,raw=None):
    family,msg=key.split('-')
    check(family in ('sol','terra'),'sender')
    prompt=w.neighbor(msg)
    f=w.OUT/'mail'/(key+'.json')
    write=raw is not None
    if not write:raw=read(f)['raw']
    answer=raw.strip().strip(chr(96)).strip().upper()
    check(re.fullmatch('[A-Z]{1,2}|-',answer),'letter')
    return stamp(f,dict(parent=sha(PLAN),model=family,prompt=prompt,raw=raw,answer=answer),z['at'],write)
def actual(z,name,stage,path):
    sub,_=route(z,name)
    v=turn(z,name,record=True)
    tag=sub['author']
    msg=v['fields']['N']
    r=letter(z,mailkey(tag,msg)) if msg!='-' else None
    return dict(**w.transition(sub,stage,path,v['fields'],r['answer'] if r else '-'),
            letter=digest(r) if r else None,write=digest(v),at=max(v['at'],r['at'] if r else 0))
def turn(z,name,raw=None,record=False):
    sub,previous=route(z,name)
    history=[actual(z,*t) for t in previous]
    prompt=w.author(sub,history)
    if not record:return prompt
    f=w.OUT/'writers'/(name+'.json')
    write=raw is not None
    if not write:raw=read(f)['raw']
    return stamp(f,dict(model=sub['author'],name=name,parent=sha(PLAN),history=history,prompt=prompt,
                 raw=raw,fields=w.parse(raw)),history[-1]['at'] if history else z['at'],write)
def grid(write=False):
    z=plan()
    world=z['world']
    jobs={}
    indexes={}
    states={}
    links={}
    controls={}
    def bind(model,fields,origin='neighbor'):
        prompt=w.readout(world,fields,origin)
        key=(model,prompt)
        if key not in indexes:
            serial=str(len(jobs)).zfill(2)
            indexes[key]=serial
            jobs[serial]=dict(reader=model,prompt=prompt,fields=fields,origin=origin)
        return indexes[key]
    latest=0
    for i,sub in world['lines'].items():
        for path in w.PATHS:
            name=i+path
            orig=turn(z,name+'2',record=True)
            state=actual(z,name+'2',2,'base')
            latest=max(latest,state['at'])
            states[name]=orig['history']+[state]
            links[name]={k:bind(sub['reader'],d) for k,d in w.trials(sub,path,state['seen']).items()}
        controls[i]={k:{origin:bind(sub['reader'],d,origin) for origin in ('neighbor','copy')}
                     for k,d in w.foils(sub).items()}
    return stamp(GRID,dict(head=sha(PLAN),states=states,jobs=jobs,links=links,controls=controls),latest,write)
def path(j,tag):
    return w.OUT/tag/(j+'.json')
def receive(g,j,tag,raw=None,scores=None):
    job=g['jobs'][j]
    check(tag in ('local',job['reader']),'reader')
    f=path(j,tag)
    write=raw is not None
    if not write:
        old=read(f)
        raw,scores=old['raw'],old['scores']
    answer=''.join(raw.upper().replace(chr(96),'').split())
    check(w.valid(answer),'invalid report')
    if tag=='local':
        prefix=''
        for d in scores:
            keys=w.allowed(prefix)
            check(keys and set(d)==set(keys) and all(isfinite(x) for x in d.values()),'output mask')
            prefix+=max(keys,key=d.get)
        check(prefix==answer,'replay logits')
    else:check(scores is None,'direct')
    return stamp(f,dict(parent=sha(GRID),j=j,reader=tag,prompt=job['prompt'],answer=answer,raw=raw,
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
