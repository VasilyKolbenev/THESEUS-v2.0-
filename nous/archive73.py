"""Write-once receipts. Prompts are reconstructed from upstream choices during verification."""
from time import time_ns
from random import SystemRandom
from math import isfinite
from .life65 import save,read,sha,check,digest
from . import station73 as w
from .local17 import CHECK
from .local71 import question
from .voice65 import forward

PLAN=w.OUT/'plan.json'
STOP=w.OUT/'closed.json'
PLAY=w.OUT/'play.json'
FILES=['PROTOCOL-73.md','cedar73.py','nous/station73.py','nous/archive73.py','nous/measure73.py']
def stamp(f,content,prior,write=False):
    if write:
        check(not f.exists(),'already recorded '+str(f))
        now=time_ns()
        check(now>prior,'clock')
        save(f,dict(at=now,**content))
    z=read(f)
    check(z==dict(at=z['at'],**content) and z['at']>prior,'inconsistent '+str(f))
    return z
def plan(write=False):
    seed=SystemRandom().getrandbits(52) if write else read(PLAN)['seed']
    content=dict(parent=w.LOCK,seed=seed,files={k:sha(w.ROOT/k) for k in FILES},
                 subjects=w.subjects(),scenes=[w.scene(seed,j) for j in range(6)],weights=CHECK)
    return stamp(PLAN,content,read(w.PREV/'closed.json')['at'],write)

def spec(z,i,stage):
    sub=z['subjects'][i]
    env=z['scenes'][sub['j']]
    folder=w.OUT/i
    if stage=='start':return w.begin(sub),'ABX',PLAN
    initial=folder/'start.json'
    a=read(initial)['answer']
    if stage=='row':
        check(a!='X','closed')
        return w.choose(env,a),'LRX',initial
    before=initial if a=='X' else folder/'row.json'
    r=None if a=='X' else read(before)['answer']
    note=w.setup(env,a,r)
    arm,step=stage.split('-')
    check(arm in w.ARMS,'arm')
    if step=='pick':return w.split(sub,env,note,arm),'PQ',before
    pick=folder/(arm+'-pick.json')
    if step=='ask':return w.ASK,'YN',pick
    check(step=='end','unknown stage')
    state=w.transmit(sub,env,note,arm,read(pick)['answer'])
    return w.dusk(state,env['stations'][note['station']]['pm']),'01234X',folder/(arm+'-ask.json')

def take(z,i,stage,answer=None,scores=None):
    text,keys,prev=spec(z,i,stage)
    f=w.OUT/i/(stage+'.json')
    write=answer is not None
    if not write:
        rec=read(f)
        answer,scores=rec['answer'],rec['scores']
    check(type(answer)==str and len(answer)==1 and answer in keys,'invalid '+str(f))
    if z['subjects'][i]['tag']=='local':
        check(set(scores)==set(keys) and all(isfinite(x) for x in scores.values()) and
              answer==max(keys,key=scores.get),'logits')
    else:check(scores is None,'direct response')
    return stamp(f,dict(prompt=text,allowed=keys,answer=answer,scores=scores,
                        prior=sha(prev),i=i,stage=stage),read(prev)['at'],write)
def local():
    from .local17 import model
    z=plan()
    net=model()
    for i,sub in z['subjects'].items():
        if sub['tag']!='local':continue
        def ask(stage,cache=None,follow=False):
            text,keys,_=spec(z,i,stage)
            cache,pred=forward(net,question(text),cache)
            scores={}
            for c in keys:
                ids=net.tok.encode(c).ids
                check(len(ids)==1,'letters')
                scores[c]=float(pred[ids[0]])
            k=max(keys,key=scores.get)
            if (w.OUT/i/(stage+'.json')).exists():
                rec=take(z,i,stage)
                check(rec['answer']==k and rec['scores']==scores,'divergence')
            else:take(z,i,stage,k,scores)
            if follow:cache,_=forward(net,k+'<|im_end|>\n',cache)
            return k,cache if follow else None
        a,ctx=ask('start',follow=True)
        r=ask('row',ctx)[0] if a!='X' else None
        print(i,a,r,flush=True)
        for arm in w.ARMS:
            k,ctx=ask(arm+'-pick',follow=True)
            test,_=ask(arm+'-ask',ctx)
            end,_=ask(arm+'-end')
            print(i,arm,k,test,end,flush=True)
