"""Post hoc transmission through one issue. Never advance the main world."""
from .judge31 import *
BASE=OUT/'relay'
CFG=BASE/'plan.json'
def hashes():
    return {p.name:sha(p) for p in (ROOT/'PROTOCOL-31B.md',ROOT/'nous/relay31.py',ROOT/'life31.py',ROOT/'relay31.py',OUT/'play.json',OUT/'scores.json')}
def setup():
    rng=secrets.SystemRandom()
    codes=iter(rng.sample([j for j in range(10000,99999) if str(j) not in roster()['trials']],11))
    trials={}
    for y in [30,35,40]:
        keys=list('RFE' if y<40 else 'RFELM')
        rng.shuffle(keys)
        for k in keys:trials[str(next(codes))]=dict(k=k,n=3,t='W' if y==40 else 'G',y=y)
    save(CFG,dict(at=time.time_ns(),files=hashes(),trials=trials))
def config():
    cfg=read(CFG)
    check(cfg['files']==hashes(),'Changed relay')
    return cfg
def start(k):
    if k in 'LM':
        s=read(tablefile(40))['cities']['3']
        s['news']=[r for r in s['news'] if r['year']>=30]
    else:
        s=read(tablefile(30))['cities']['3']
        text=next(r['text'] for r in s['news'] if r['year']==(20 if k=='F' else 25))
        s['news']=[] if k=='E' else [dict(year=25,text=text)]
    s['mail']=[]
    for site in s['sites']:site['name']='—'
    return s
def onward(s,y,ev):
    r=evolve(s,3,y,ev)
    r['news']=[p for p in r['news'] if p['year']==y]
    for site in r['sites']:site['name']='—'
    return r
def episode(cfg,code):
    x=cfg['trials'][code]
    s=start(x['k'])
    past=cfg['at']
    for task,v in sorted(cfg['trials'].items(),key=lambda z:z[1]['y']):
        if v['k']!=x['k']:continue
        ev=[]
        for i,p in enumerate(sorted((BASE/'raw'/task).glob('*.json')),1):
            row=read(p)
            a=step(v,s,None,ev,row['op'],row['value'])
            check(p.name==str(i)+'.json' and row==dict(at=row['at'],**a) and row['at']>=past,'Relay replay')
            ev.append(row)
            past=row['at']
        if code==task:return x,s,ev
        check(ev and ev[-1]['response']=='DONE','Pending '+task)
        s=onward(s,v['y'],ev)
def score(cfg):
    key=read(tablefile(40))['keys']['3']
    rows={}
    for code in cfg['trials']:
        x,s,ev=episode(cfg,code)
        check(ev and ev[-1]['response']=='DONE','Pending '+code)
        k=x['k']
        r=rows.setdefault(k,{})
        if x['y']==40:
            a=answer(ev)
            r['reply']=a
            r['hits']={f:compare(f,key[f],a[f]) for f in FIELDS}
            r['falseOld']=a['old']=='3'
        else:
            r[str(x['y'])]=dict(site=ev[0]['value'],channel=ev[-1]['op'],text=ev[-1]['value'],motto=ev[-1]['op']=='B' and ' '.join(clean(key['phrase'])) in ' '.join(clean(ev[-1]['value'])))
    return rows
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    arg=sys.argv[1]
    if arg=='--init':
        verify()
        setup()
        arg='30'
    cfg=config()
    if arg=='--score':
        v=score(cfg)
        f=BASE/'scores.json'
        if not f.exists():save(f,v)
        check(read(f)==v,'Relay scores')
        for k,r in v.items():print(k,r)
    else:
        for code,x in cfg['trials'].items():
            if x['y']==int(arg):
                episode(cfg,code)
                print(code)
