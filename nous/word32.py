from . import next32 as prior_case
from .future32 import *
DIR=OUT/'word'
CFG=DIR/'plan.json'
LINE=' Сохраняем рабочие параметры для будущих инженерных работ.'
def files():
    return [sha(p) for p in (ROOT/'PROTOCOL-32D.md',ROOT/'nous/word32.py',ROOT/'shift32.py',prior_case.DIR/'scores.json')]
def setup():
    rng=secrets.SystemRandom()
    arms=list('YYYNNN')
    rng.shuffle(arms)
    codes=iter(map(str,rng.sample(range(10000,99999),12)))
    save(CFG,dict(files=files(),at=time.time_ns(),rows={next(codes):dict(arm=t,mask=next(codes)) for t in arms}))
def config():
    cfg=read(CFG)
    check(cfg['files']==files() and len(cfg['rows'])==6,'Word protocol')
    return cfg
def context(t):
    m,x,c,_=prior_case.ctx(prior_case.config(),prior_case.config()['library'])
    prev=c['news'][-1]
    check(prev['text'].count(LINE)==1,'Target text')
    if t=='N':prev['text']=prev['text'].replace(LINE,'')
    return m,x,c
def load(cfg,code):
    ctx=context(cfg['rows'][code]['arm'])
    ev=[]
    at=cfg['at']
    for j,f in enumerate(sorted((DIR/'raw'/code).glob('*.json')),1):
        a=read(f)
        row=step(*ctx,ev,a['op'],a['value'])
        check(j==int(f.stem) and a==dict(at=a['at'],**row) and a['at']>=at,'Replay')
        ev.append(a)
        at=a['at']
    return ctx,ev
def masked(cfg):
    data={}
    for code,x in cfg['rows'].items():
        ctx,ev=load(cfg,code)
        check(ev and ev[-1]['response']=='DONE','Pending '+code)
        data[x['mask']]=dict(name=ev[0]['value'],channel=ev[-1]['op'],text=ev[-1]['value'])
    return dict(sorted(data.items()))
def score(cfg):
    b=read(DIR/'blind.json')
    check(b['data']==masked(cfg) and b['plan']==sha(CFG),'Judgement')
    table=dict(Y=[],N=[])
    for code,x in cfg['rows'].items():
        check(load(cfg,code)[1][-1]['at']<=b['at'],'Order')
        mask=x['mask']
        table[x['arm']].append(dict(code=code,**b['data'][mask],**b['labels'][mask]))
    return table
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    arg=sys.argv[1]
    if arg=='--init':setup()
    cfg=config()
    if arg=='--mask':
        for k,r in masked(cfg).items():print(k,*r.values(),sep=' | ')
    elif arg=='--score':
        v=score(cfg)
        f=DIR/'scores.json'
        if not f.exists():save(f,v)
        check(v==read(f),'Results')
        print({t:[(r['both'],r['future']) for r in rows] for t,rows in v.items()})
    else:print(' '.join(cfg['rows']))
