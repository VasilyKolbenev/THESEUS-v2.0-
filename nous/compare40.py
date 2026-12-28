"""First purchase only in a clean duplicate and a matched archive with a free cue."""
from .port40 import plan,OUT,ROOT,need,sha,save,get,IDS,rows,table,screen,record,SystemRandom,time_ns
DIR=OUT/'comparison'

def files():
    return {f.name:sha(f) for f in [ROOT/'PROTOCOL-40B.md',ROOT/'front40.py',ROOT/'nous/compare40.py',
             OUT/'seal.json',OUT/'plan.json']}

def start():
    rng=SystemRandom()
    keys=iter(map(str,rng.sample(range(10000,99999),8)))
    save(DIR/'plan.json',dict(at=time_ns(),files=files(),slots={
        next(keys):dict(n=n,test=t,arm='A') for t in 'UL' for n in IDS}))

def roster():
    cfg=get(DIR/'plan.json')
    need(cfg['files']==files() and sorted((r['test'],r['n']) for r in cfg['slots'].values())==
         [(t,n) for t in 'LU' for n in IDS],'Paired slots')
    return cfg

def show(p,r,ev):
    if ev and ev[-1]['op']!='LIST':return 'DONE'
    msg=screen(p,r,ev)
    if r['test']=='L' and not ev:
        raw=rows(p,r['n'],0)
        new=[dict(c,y=1 if c['public']['a']>=0 else -1) for c in raw]
        need(sum(c['y'] for c in new)==0,'Balance')
        msg=msg.replace(table(raw),table(new))
    return msg

def item(p,r,ev,op,text):
    msg=show(p,r,ev)
    need(msg!='DONE','Finished')
    x=record(p,r,ev,op,text)
    return dict(screen=msg,op=op,text=text)

def path(k,i):
    need(k.isdigit() and len(k)==5 and i in (1,2),'Key')
    return DIR/f'raw/{k}/{i}.json'

def events(k):
    cfg=roster()
    p=plan()
    ev=[]
    last=cfg['at']
    for i in [1,2]:
        if path(k,i).exists():
            x=get(path(k,i))
            need(len(ev)==i-1 and x['at']>=last and
                 x==dict(at=x['at'],**item(p,cfg['slots'][k],ev,x['op'],x['text'])),'Screen')
            ev.append(x)
            last=x['at']
    return ev

def audit():
    p=plan()
    return {k:dict(**r,events=events(k),complete=show(p,r,events(k))=='DONE') for k,r in roster()['slots'].items()}
