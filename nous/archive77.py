"""Protocol and local model receipts. Freeze the four submitted functions before scoring."""
from random import SystemRandom
from math import isfinite
from .life65 import sha,read,check,digest
from .archive73 import stamp
from . import station77 as w
from .local17 import CHECK
PLAN=w.OUT/'plan.json'
LOCK=w.OUT/'authors.json'
PLAY=w.OUT/'play.json'
STOP=w.OUT/'closed.json'
FILES=['PROTOCOL-77.md','nous/station77.py','nous/archive77.py','nous/measure77.py','cedar77.py']
def plan(write=False):
    seed=SystemRandom().getrandbits(52) if write else read(PLAN)['seed']
    runs=w.settings(seed)
    lines=w.ancestry()
    screens={}
    keys={}
    for i,v in lines.items():
        streams=w.build(v['before'],runs[0])
        for k,stream in streams.items():
            for old in (True,False):
                text=w.local_prompt(v,stream,old)
                j=next((x for x,s in screens.items() if s==text),str(len(screens)).zfill(2))
                screens[j]=text
                keys[i+'-'+k+('-archive' if old else '-empty')]=j
    content=dict(parent=w.LOCK,seed=seed,runs=runs,weights=CHECK,models=w.MODELS,
      files={k:sha(w.ROOT/k) for k in FILES},lines=lines,briefs={i:w.brief(v) for i,v in lines.items()},screens=screens,keys=keys)
    return stamp(PLAN,content,read(w.PREV/'closed.json')['at'],write)

def freeze(write=False):
    z=plan()
    return stamp(LOCK,dict(parent=sha(PLAN),agents={i:sha(w.ROOT/'nous'/('agent77_'+i+'.py')) for i in w.IDS}),z['at'],write)
def local_row(z,j,scores=None):
    f=w.OUT/'local'/(j+'.json')
    writing=scores is not None
    if not writing:scores=read(f)['scores']
    check(len(scores)==8 and all(set(t)==set('KV') and all(isfinite(x) for x in t.values()) for t in scores),'scores')
    act=''.join(max('KV',key=t.get) for t in scores)
    return stamp(f,dict(parent=sha(PLAN),text=z['screens'][j],scores=scores,action=act),z['at'],writing)
def local():
    from .local17 import model
    from .local71 import question
    from .voice65 import forward
    z=plan()
    net=model()
    for j,text in z['screens'].items():
        if (w.OUT/'local'/(j+'.json')).exists():
            local_row(z,j)
            continue
        cache,pred=forward(net,question(text))
        scores=[]
        for t in range(8):
            vals={c:float(pred[net.tok.encode(c).ids[0]]) for c in 'KV'}
            scores.append(vals)
            if t!=7:cache,pred=forward(net,max('KV',key=vals.get),cache)
        print(j,local_row(z,j,scores)['action'],flush=True)
