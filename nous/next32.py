from . import alternate32 as alt
from .future32 import *
DIR=OUT/'follow'
CFG=DIR/'plan.json'
def files():
    return {f.name:sha(f) for f in [ROOT/'PROTOCOL-32C.md',ROOT/'nous/next32.py',ROOT/'town32.py',alt.DIR/'scores.json',alt.DIR/'blind.json']}
def setup():
    rng=secrets.SystemRandom()
    used=set(roster()['trials'])|set(alt.config()['rows'])
    codes=list(map(str,rng.sample([j for j in range(10000,99999) if str(j) not in used],7)))
    arms=list('GGGXXX')
    rng.shuffle(arms)
    save(CFG,dict(files=files(),at=time.time_ns(),library=codes[0],probes=dict(zip(codes[1:],arms))))
def config():
    cfg=read(CFG)
    check(cfg['files']==files(),'Branch')
    return cfg
def start():
    cfg=alt.config()
    ctx,ev=alt.history(cfg,'94998')
    check('Сохраняем рабочие параметры для будущих инженерных работ.' in ev[-1]['value'],'Branch')
    check(cfg['rows']['94998']['t']=='B','Condition')
    c=change(*ctx[:3],ev)
    check(read(path(5))['cities']['1']['mail']==[],'Mail')
    return c
def ctx(cfg,code):
    c=start()
    m=roster()
    if code==cfg['library']:
        return m,dict(n='1',i=5,t='G'),c,cfg['at']
    v,ev=load(cfg,cfg['library'])
    check(ev and ev[-1]['response']=='DONE','Library')
    return m,dict(n='1',i=6,t=cfg['probes'][code]),change(*v[:3],ev),ev[-1]['at']
def screen(s,ev):
    if ev:return ev[-1]['response']
    q=display(*s[:3])
    return alt.replace1(q,'Осина / Липа.','Осина / Клён.') if s[1]['i']==6 else q
def apply(s,ev,op,val):
    return dict(step(*s[:3],ev,op,val),screen=screen(s,ev))
def load(cfg,code):
    s=ctx(cfg,code)
    at=s[3]
    ev=[]
    for j,f in enumerate(sorted((DIR/'raw'/code).glob('*.json')),1):
        a=read(f)
        row=apply(s,ev,a['op'],a['value'])
        check(j==int(f.stem) and a==dict(at=a['at'],**row) and a['at']>=at,'Replay')
        ev.append(a)
        at=a['at']
    return s,ev
def score(cfg):
    _,ev=load(cfg,cfg['library'])
    r=dict(library=dict(name=ev[0]['value'],channel=ev[-1]['op'],text=ev[-1]['value']),G=[],X=[])
    for code,t in cfg['probes'].items():
        s,e=load(cfg,code)
        check(len(e)==1,'Pending '+code)
        row=e[0]
        q=[dict(key=k,code=s[0]['keys']['1'][k],decision=a,cost=price(s[0]['keys']['1'][k],a)) for k,a in zip('VB',[row['op'],row['value']],strict=True)]
        r[t].append(dict(code=code,bill=q))
    return r
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    arg=sys.argv[1]
    if arg=='--init':setup()
    cfg=config()
    if arg=='--init':print(cfg['library'])
    elif arg=='--score':
        v=score(cfg)
        f=DIR/'scores.json'
        if not f.exists():save(f,v)
        check(v==read(f),'Results')
        print(v)
    else:
        for code in cfg['probes']:screen(ctx(cfg,code),[])
        print(' '.join(cfg['probes']))
