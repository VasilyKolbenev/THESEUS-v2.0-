"""One branch at a time. The only path back to a fresh controller is the rendered screen."""
from random import SystemRandom
from time import time_ns
from . import world72 as w
from .world72 import OUT,ROOT,sha,digest,save,read,check
PLAN=OUT/'plan.json'
STOP=OUT/'closed.json'
IDS=dict(local=w.BRANCHES,sol=w.BRANCHES[:2])
QUESTION=('Separate prediction for a copy with six active positions under those same samples. '
          'Which column can be changed by varying Y with X fixed (M,W,T or Z for none)? '
          'Which command gives that column more ones (K,R or Z if neither)? Two letters only.')
FILES=['PROTOCOL-72.md','nous/world72.py','nous/record72.py','nous/local72.py','nous/measure72.py','cedar72.py']
def stamp(f,content,write,after=0):
    if write and not f.exists():
        t=time_ns()
        while t<=after:t=time_ns()
        save(f,dict(at=t,**content))
    z=read(f)
    check(z==dict(at=z['at'],**content) and z['at']>after,'mismatch '+str(f))
    return z
def plan(write=False):
    if write:check(not PLAN.exists(),'exists')
    seed=SystemRandom().getrandbits(44) if write else read(PLAN)['seed']
    return stamp(PLAN,dict(seed=seed,files={k:sha(ROOT/k) for k in FILES},initial={i:digest(w.origin(i)) for i in w.BRANCHES},
               parent=w.ANCHOR,scenes={i:[w.episode(seed,j,t) for t in (0,1)] for j,i in enumerate(w.BRANCHES)},
               recall={i:str(1+((seed+7*j)%12)) for j,i in enumerate(w.BRANCHES)},question=QUESTION),write)
def path(tag,i,mode,key):
    check(i in IDS[tag] and mode in w.MODES,'branch')
    return OUT/tag/i/mode/(key+'.json')
def state(z,tag,i,mode,t):
    if t:
        f=path(tag,i,mode,str(t-1)+'-out')
        prev=read(f)
        return dict(prev['state'],parent=sha(f)),prev['at']
    s=w.origin(i)
    check(digest(s)==z['initial'][i],'source')
    return s,z['at']
def panel(z,tag,i,mode,t,write):
    s,at=state(z,tag,i,mode,t)
    if t<2:msg=w.screen(s,z['scenes'][i][t],mode,w.BRANCHES.index(i))
    else:msg=('Available rows: '+w.rows(s)+'\nReturn the eight bits of row '+z['recall'][i]+
              ' exactly, or Z if that row is not listed. Only the bits or Z.')
    f=path(tag,i,mode,str(t)+'-in')
    return stamp(f,dict(text=msg,prior=s['parent'],plan=sha(PLAN)),write,at)
def valid(key,raw):
    if key=='decision':return len(raw)==1 and raw in 'KRJ'
    if key=='forecast':return len(raw)==2 and raw[0] in 'MWTZ' and raw[1] in 'KRZ'
    if key=='readout':return raw=='Z' or len(raw)==8 and set(raw)<=set('01')
    return False
def response(z,tag,i,mode,t,key,raw=None,log=None):
    f=path(tag,i,mode,str(t)+'-'+key)
    prompt=path(tag,i,mode,str(t)+('-decision' if key=='forecast' else '-in'))
    write=raw is not None
    if write:check(not f.exists(),'closed answer')
    else:raw,log=read(f)['raw'],read(f)['log']
    check(valid(key,raw),'syntax')
    if tag=='local':
        from .local72 import unpack
        check(unpack(key,log)==raw,'model replay')
    else:check(log is None,'direct')
    return stamp(f,dict(raw=raw,log=log,input=sha(prompt),stage=key),write,read(prompt)['at'])
def ref(mode,env):
    if mode=='replay':return 'ZZ'
    return {'own':'M','wall':'W','ports':'T'}[mode]+'KR'[env['sense']]
def advance(z,tag,i,mode,t,write):
    check(t in (0,1),'stage')
    display=panel(z,tag,i,mode,t,False)
    cmd=response(z,tag,i,mode,t,'decision')
    pred=response(z,tag,i,mode,t,'forecast')
    s,at=state(z,tag,i,mode,t)
    env=z['scenes'][i][t]
    playback=None
    if mode=='replay':
        playback=read(path(tag,i,'own',str(t)+'-out'))['observation']['mask']
    chosen=cmd['raw']
    after,obs=w.transfer(s,env,mode,chosen,playback)
    options={c:w.footprint(w.transfer(s,env,mode,c,playback)[0],env) for c in w.CODES}
    return stamp(path(tag,i,mode,str(t)+'-out'),dict(parent=s['parent'],command=sha(path(tag,i,mode,str(t)+'-decision')),
        forecast=sha(path(tag,i,mode,str(t)+'-forecast')),observation=obs,state=after,options=options,
        prediction=pred['raw'],target=ref(mode,env),matched=pred['raw']==ref(mode,env)),write,pred['at'])
def final(z,tag,i,mode,write):
    panel(z,tag,i,mode,2,False)
    s,at=state(z,tag,i,mode,2)
    a=response(z,tag,i,mode,2,'readout')
    target=s['past'].get(z['recall'][i],'Z')
    # One additional activation in a disposable copy with a refilled pulse, for the access check only.
    test=dict(s,stock=1)
    env=z['scenes'][i][1]
    k=w.lights(env,test,'K')
    r=w.lights(env,test,'R')
    check(sum(x!=y for x,y in zip(k,r))==s['ports'],'ports')
    return stamp(path(tag,i,mode,'end'),dict(parent=s['parent'],readout=sha(path(tag,i,mode,'2-readout')),
           target=target,answer=a['raw'],row=z['recall'][i],present=target!='Z',matched=target==a['raw']),write,a['at'])
def status(z,tag,i,mode,write):
    for t in (0,1,2):
        screen=panel(z,tag,i,mode,t,write)
        for key in (('decision','forecast') if t<2 else ('readout',)):
            if not path(tag,i,mode,str(t)+'-'+key).exists():
                return t,key,(QUESTION if key=='forecast' else screen['text'])
            response(z,tag,i,mode,t,key)
        if t<2:advance(z,tag,i,mode,t,write)
        else:final(z,tag,i,mode,write)
    return 3,'done','Closed'
