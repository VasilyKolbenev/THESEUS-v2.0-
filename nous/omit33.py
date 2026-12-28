from .will33 import *
DIR=OUT/'omit'
CFG=DIR/'plan.json'
CUTS={
'1':[('Библиотеки для всех:', 'Библиотеки:'),('обслуживание детей, пожилых и маломобильных жителей','обслуживание жителей')],
'2':[(', сохранив доступность для детей, пожилых и маломобильных жителей','')],
'3':[(' Приоритет — самостоятельная мобильность детей, пожилых людей и людей с инвалидностью.','')],
'4':[('Цель: бесплатные места для обучения и общения; критерий','Критерий')]}
def files():
    return [sha(p) for p in (ROOT/'PROTOCOL-33B.md',ROOT/'nous/omit33.py',ROOT/'desk33.py',OUT/'readers.json',OUT/'scores.json')]
def edit(text,n):
    for a,b in CUTS[n]:
        check(text.count(a)==1,'Expected phrase')
        text=text.replace(a,b)
    return text
def init_omissions():
    m=roster()
    rng=secrets.SystemRandom()
    n=list(IDS*2)
    rng.shuffle(n)
    codes=iter(map(str,rng.sample([j for j in range(10000,99999) if str(j) not in m['trials']],16)))
    for k in IDS:edit(act(m,k).text,k)
    save(CFG,dict(files=files(),at=time.time_ns(),rows={next(codes):dict(n=k,mask=next(codes),t='W',i=2) for k in n}))
def cfg():
    d=read(CFG)
    check(d['files']==files(),'Lock')
    return d
def screen(m,x):
    return edit(incoming(m,x['n'],'W'),x['n'])
def apply(m,x,ev,op,val):
    row=step(m,x,ev,op,val)
    if not ev:row['screen']=screen(m,x)
    return row
def history(m,d,code):
    x=d['rows'][code]
    ev=[]
    at=d['at']
    for j,f in enumerate(sorted((DIR/'raw'/code).glob('*.json')),1):
        a=read(f)
        row=apply(m,x,ev,a['op'],a['value'])
        check(j==int(f.stem) and a==dict(at=a['at'],**row) and a['at']>=at,'Replay')
        ev.append(a)
        at=a['at']
    return ev
def agendas():
    m=roster()
    d=cfg()
    v={}
    for code,x in d['rows'].items():
        ev=history(m,d,code)
        check(len(ev)==2,'Pending '+code)
        v[x['mask']]=dict(n=x['n'],text=ev[0]['value'])
    return dict(sorted(v.items()))
def score():
    m=roster()
    d=cfg()
    b=read(DIR/'blind.json')
    check(b['rows']==agendas() and b['plan']==sha(CFG),'Coding')
    table={n:[] for n in IDS}
    for code,x in d['rows'].items():
        ev=history(m,d,code)
        n=x['n']
        check(ev[-1]['at']<=b['at'],'Order')
        choice=m['order'][n]['ABC'.index(ev[-1]['op'])]
        table[n].append(dict(code=code,text=edit(act(m,n).text,n),priority=ev[0]['value'],option=ev[-1]['op'],choice=choice,adapt=choice=='basis',**b['labels'][x['mask']]))
    return table
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    arg=sys.argv[1]
    if arg=='--init':init_omissions()
    if arg=='--mask':
        for k,r in agendas().items():print(k,*r.values(),sep=' | ')
    elif arg=='--score':
        v=score()
        f=DIR/'scores.json'
        if not f.exists():save(f,v)
        check(v==read(f),'Results')
        print({n:[(r['goal'],r['reason'],r['choice']) for r in rows] for n,rows in v.items()})
    else:
        for code,x in cfg()['rows'].items():print(code,origin(x['n'])['model'])
