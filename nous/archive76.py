"""Replay each decision from its screen and previous receipts."""
from random import SystemRandom
from math import isfinite
from .life65 import sha,read,check,digest
from .archive73 import stamp
from . import station76 as w
from .local17 import CHECK
PLAN=w.OUT/'plan.json'
GRID=w.OUT/'grid.json'
PLAY=w.OUT/'play.json'
STOP=w.OUT/'closed.json'
FILES=['PROTOCOL-76.md','nous/station76.py','nous/archive76.py','nous/measure76.py','cedar76.py']
def plan(write=False):
    seed=SystemRandom().getrandbits(52) if write else read(PLAN)['seed']
    data=dict(seed=seed,parent=w.LOCK,base=w.parent(),worlds=w.build(seed),files={k:sha(w.ROOT/k) for k in FILES},
              weights=CHECK,models=w.MODELS)
    return stamp(PLAN,data,read(w.PREV/'closed.json')['at'],write)
def author(z,i,stage,raw=None,screen=False):
    check(stage in (0,1,2),'stage')
    sub=z['base'][i]
    earlier=[author(z,i,j) for j in range(stage)]
    prompt=w.first(sub) if not earlier else w.next_screen(stage,z['worlds']['lamp'][sub['world']],[x['action'] for x in earlier])
    if screen:return prompt
    f=w.OUT/'authors'/(i+str(stage)+'.json')
    writing=raw is not None
    if not writing:raw=read(f)['raw']
    act,note=w.parse(raw,'lamp',stage==2)
    prev=earlier[-1] if earlier else z
    return stamp(f,dict(i=i,stage=stage,tag=sub['tag'],prompt=prompt,action=act,note=note,raw=raw,parent=digest(prev)),prev['at'],writing)
def grid(write=False):
    z=plan()
    finals={i:author(z,i,2) for i in w.IDS}
    heads={i:digest(v) for i,v in finals.items()}
    jobs={}
    links={}
    for env in ('dock','lamp'):
        for i in w.IDS:
            k=env+'-'+i
            links[k]={}
            for j in (i,'-',w.MIRROR[i]):
                note=finals[j]['note'] if j!='-' else '-'
                job=dict(env=env,field=note,prompt=w.panel(env,note))
                uid=next((x for x,v in jobs.items() if v==job),str(len(jobs)).zfill(2))
                jobs[uid]=job
                links[k][j]=uid
    return stamp(GRID,dict(heads=heads,parent=sha(PLAN),jobs=jobs,links=links),max(v['at'] for v in finals.values()),write)
def record(g,j,tag,raw=None,scores=None):
    f=w.OUT/tag/(j+'.json')
    check(tag in w.MODELS,'model')
    job=g['jobs'][j]
    writing=raw is not None
    if not writing:
        d=read(f)
        raw,scores=d['raw'],d['scores']
    act,_=w.parse(raw,job['env'])
    if tag=='local':
        mask=w.alphabet(job['env'])
        check(len(scores)==len(act),'length')
        for d,c in zip(scores,act):
            check(set(d)==set(mask) and all(isfinite(x) for x in d.values()) and max(mask,key=d.get)==c,'local token')
    else:check(scores is None,'direct')
    return stamp(f,dict(job=j,tag=tag,raw=raw,scores=scores,prompt=job['prompt'],action=act,parent=sha(GRID)),g['at'],writing)
def local():
    from .local17 import model
    from .local71 import question
    from .voice65 import forward
    net=model()
    g=grid()
    for j,job in g['jobs'].items():
        if (w.OUT/'local'/(j+'.json')).exists():
            record(g,j,'local')
            continue
        env=job['env']
        cache,pred=forward(net,question(job['prompt']))
        raw=''
        scores=[]
        n=len(w.rows(env))
        total=n*len(w.fees(env))
        for t in range(total):
            mask=w.alphabet(env)
            check(all(len(net.tok.encode(c).ids)==1 for c in mask),'token')
            vals={c:float(pred[net.tok.encode(c).ids[0]]) for c in mask}
            scores.append(vals)
            piece=max(mask,key=vals.get)
            if t==n-1 and env=='dock':piece+='|'
            raw+=piece
            if t+1<total:cache,pred=forward(net,piece,cache)
        record(g,j,'local',raw,scores)
        print(j,raw,flush=True)
