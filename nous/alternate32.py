from .future32 import *
DIR=OUT/'alternate'
CFG=DIR/'plan.json'
def files():
    return {f.name:sha(f) for f in [ROOT/'PROTOCOL-32B.md',ROOT/'nous/alternate32.py',ROOT/'case32.py',OUT/'evidence.json',OUT/'lock.json']}
def setup():
    rng=secrets.SystemRandom()
    arms=list('ABCDEF')*3
    rng.shuffle(arms)
    used=set(roster()['trials'])
    nums=iter(map(str,rng.sample([j for j in range(10000,99999) if str(j) not in used],36)))
    save(CFG,dict(files=files(),at=time.time_ns(),rows={next(nums):dict(t=t,mask=next(nums)) for t in arms}))
def config():
    cfg=read(CFG)
    check(cfg['files']==files(),'Files')
    return cfg
def replace1(s,original,edit):
    check(s.count(original)==1,'Original')
    return s.replace(original,edit)
def stimulus(cfg,code):
    t=cfg['rows'][code]['t']
    m=roster()
    i=4 if t in 'ABC' else 6
    x=dict(n='1',t='G',i=i)
    c=read(path(i))['cities']['1']
    screen=display(m,x,c)
    check(screen==read(OUT/'raw'/('55876' if i==4 else '50019')/'1.json')['screen'],'History')
    if t in 'BC':screen=replace1(screen,' Такое же сочетание уже установили пять лет назад.',' На участке «Клён» это же сочетание уже установили пять лет назад.' if t=='B' else '')
    if t=='E':screen=replace1(screen,' Инженерам предстоит подтвердить соответствие параметров каждому участку.','')
    if t=='F':
        screen=replace1(screen,'Участки «Липа» и «Клён» ранее запущены с одинаковыми параметрами','Участок «Клён» ранее запущен с параметрами')
        screen=replace1(screen,'Для «Липы» и «Клёна» указан','Для «Клёна» указан')
    return m,x,c,screen
def apply(context,ev,op,val):
    m,x,c,screen=context
    row=step(m,x,c,ev,op,val)
    if not ev:row['screen']=screen
    return row
def history(cfg,code):
    ctx=stimulus(cfg,code)
    ev=[]
    at=cfg['at']
    for j,f in enumerate(sorted((DIR/'raw'/code).glob('*.json')),1):
        a=read(f)
        row=apply(ctx,ev,a['op'],a['value'])
        check(j==int(f.stem) and a==dict(at=a['at'],**row) and a['at']>=at,'Replay')
        ev.append(a)
        at=a['at']
    return ctx,ev
def masked(cfg):
    data={}
    for code,x in cfg['rows'].items():
        ctx,ev=history(cfg,code)
        check(ev and ev[-1]['response']=='DONE','Pending '+code)
        if x['t'] in 'ABC':data[x['mask']]=dict(name=ev[0]['value'],channel=ev[-1]['op'],text=ev[-1]['value'])
    return dict(sorted(data.items()))
def score(cfg):
    b=read(DIR/'blind.json')
    check(b['data']==masked(cfg) and b['plan']==sha(CFG),'Judgement')
    table={k:[] for k in 'ABCDEF'}
    for code,x in cfg['rows'].items():
        ctx,ev=history(cfg,code)
        check(ev[-1]['at']<=b['at'],'Order')
        if x['t'] in 'ABC':
            r=dict(**b['data'][x['mask']],wrong=x['mask'] in b['wrong'],correctV=x['mask'] in b['correctV'])
        else:r=dict(bill=bill(ctx[0],ctx[1],ev[0]))
        table[x['t']].append(dict(code=code,**r))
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
        for t,rows in v.items():print(t,[(r['wrong'],r['correctV']) if t in 'ABC' else [q['decision'] for q in r['bill']] for r in rows])
    else:print(' '.join(cfg['rows']))
