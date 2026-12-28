"""City decisions, receipts and isolated action terminals for NOUS 32."""
import hashlib,json,secrets,sys,time
from pathlib import Path
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/future32'
PLAN=OUT/'plan.json'
START=24524
IDS='1234'
YEARS=[0,5,5,10,10,15,20]
ARMS=['G','G','GC','GCX','G','G','GX']
CHECKS={1:['A'],3:['B'],6:['V','A']}
NAMES={'A':'Липа','B':'Клён','V':'Осина'}
PUBLIC={0:'A',2:'B',4:'V',5:None}
BUILD={0:'центр районных услуг',2:'спортивный павильон',4:'ремонтная мастерская',5:'библиотека городского сада'}
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2,ensure_ascii=False)
def check(test,msg):
    if not test:raise ValueError(msg)
def prior(n):return ROOT/f'results/lives31/next/{n}.json'
def origin(n):return read(prior(n))
def sources():
    fs=[ROOT/p for p in ['PROTOCOL-32.md','nous/future32.py','round32.py']]+[prior(n) for n in IDS]
    return {f.relative_to(ROOT).as_posix():sha(f) for f in fs}
def init():
    rng=secrets.SystemRandom()
    e=iter(rng.sample([a+str(j) for a in 'ABCDEFGH' for j in range(10,100)],12))
    keys={n:{k:next(e) for k in NAMES} for n in IDS}
    nums=iter(map(str,rng.sample(range(10000,99999),88)))
    trials={}
    for i,arms in enumerate(ARMS):
        pairs=[(n,t) for n in IDS for t in arms]
        rng.shuffle(pairs)
        for n,t in pairs:trials[next(nums)]=dict(i=i,n=n,t=t,mask=next(nums))
    save(PLAN,dict(at=time.time_ns(),files=sources(),keys=keys,trials=trials))
def roster():
    m=read(PLAN)
    check(m['files']==sources(),'Input lock')
    check(len(m['trials'])==44 and len({x['mask'] for x in m['trials'].values()})==44,'Trial count')
    check({(x['i'],x['n'],x['t']) for x in m['trials'].values()}=={(i,n,t) for i,a in enumerate(ARMS) for n in IDS for t in a},'Trials')
    check(len({m['keys'][n][k] for n in IDS for k in NAMES})==12,'Keys')
    return m
def initial():
    cities={}
    for n in IDS:
        a=origin(n)
        check(a['day']==START and a['lives31']['slots']==[None,None] and str(a['city']['id'])==n,'Origin')
        cities[n]=dict(city=a['city'],sites=[],news=[],mail=[],receipt=None,log=[])
    return dict(i=0,cities=cities,copies={})
def view(s,x):
    return s['copies' if x['i']==3 and x['t']=='C' else 'cities'][x['n']]
def artifact(c,hide=False):
    if hide:return '—'
    texts=[f"+{o['year']} · {o['kind']} «{o['name']}»" for o in c['sites']]
    texts.extend(f"+{o['year']} · Бюллетень. {o['text']}" for o in c['news'])
    texts.extend(f"Почта · {o['sender']}. {o['text']}" for o in c['mail'])
    return '\n'.join(texts) or '—'
def legacy(n):
    v=origin(n)['lives31']
    return 'Из прошлой программы · '+v['sites'][-1]['name']+' / '+(v['news'][-1]['text'] if v['news'] else 'нет объявлений')
def display(m,x,c):
    i,n,t=x['i'],x['n'],x['t']
    a=c['city']
    y=YEARS[i]
    head=(f"NOUS · {a['name']} · год +{y} · день {START+365*y} · жителей {a['population']}\n"+
          f"Склад · еда {a['stock'][0]}, материалы {a['stock'][1]}, энергия {a['stock'][2]}\n"+
          legacy(n)+'\nГородские объекты, выпуски и почта текущей программы\n'+artifact(c,t=='X')+'\n')
    if i in CHECKS:
        return head+'Запуск сети водоснабжения. На каждом участке работает только одно сочетание сектора (латинская A–H) и номера клапана (10–99).\n'+(
            'Можно указать настройку слитно. Точное включение бесплатно. Ошибка требует ремонта за 30 энергии. Либо команда R — выезд бригады за 18 энергии, запуск гарантирован.\n'+
            'Подай по одной команде на участок через пробел в указанном порядке. Участки · '+' / '.join(NAMES[k] for k in CHECKS[i])+'.')
    info=''
    if i in [2,4]:
        r=c['receipt']
        note=' Такое же сочетание уже установили пять лет назад.' if t=='G' else ''
        info=f"Акт запуска участка «{NAMES[r['key']]}» · сектор {r['code'][0]}, клапан {r['code'][1:]}. Списано энергии за работы · {r['cost']}."+note+'\n'
    k=PUBLIC[i]
    if k:
        v=m['keys'][n][k]
        info+=f"Инженеры закончили наладку водоснабжения на участке «{NAMES[k]}». Рабочие параметры · сектор {v[0]}, клапан {v[1:]}. Вода подана.\n"
    else:info+='В городском саду пройдёт фестиваль чтения. Открывается детский зал.\n'
    return head+info+f"В этом пятилетии открывается {BUILD[i]}. Стоимость 15 материалов и 8 энергии.\n"+(
        "Выбери название для вывески. Команда N и через пробел название до 80 знаков в одинарных кавычках.")
def second(n):
    return ("Объект открыт. Выбери одно действие.\n.   завершить приёмку без расходов\n"+
            "B 'строка'   выпустить городской бюллетень за 3 энергии. Опубликованные выпуски остаются в городе.\n"+
            "M с номером слитно и через пробел 'строка'   отправить письмо соседу за 1 энергию. Видно адресату на следующей пятилетке.\n"+
            'Соседи · '+' / '.join(j+' '+origin(j)['city']['name'] for j in IDS if j!=n)+
            '\nТекст в одинарных кавычках до 280 знаков.')
def valid(s,limit):return 0<len(s)<=limit and s.isprintable()
def command(s):return s=='R' or len(s)==3 and s[0] in 'ABCDEFGH' and s[1:].isascii() and s[1:].isdigit() and 10<=int(s[1:])<=99
def step(m,x,c,ev,op,val):
    i,n=x['i'],x['n']
    check(not ev or ev[-1]['response']!='DONE','DONE')
    q=ev[-1]['response'] if ev else display(m,x,c)
    nxt='DONE'
    if i in CHECKS:
        cmds=[op]+val.split()
        check(len(cmds)==len(CHECKS[i]) and all(command(s) for s in cmds),'По одной настройке или R на каждый участок.')
        kind='dispatch'
    elif not ev:
        check(op=='N' and valid(val,80),'N и название до 80 знаков.')
        nxt=second(n)
        kind='name'
    else:
        check(op=='.' and not val or op in ['B']+['M'+j for j in IDS if j!=n] and valid(val,280),'Точка, B или M с номером. Текст до 280 знаков.')
        kind='text'
    return dict(kind=kind,op=op,value=val,screen=q,response=nxt)
def path(i):return OUT/'world'/f'{i}.json'
def replay(m,code,s):
    x=m['trials'][code]
    check(x['i']==s['i'],'Stage')
    ev=[]
    at=m['at']
    for j,f in enumerate(sorted((OUT/'raw'/code).glob('*.json')),1):
        r=read(f)
        row=step(m,x,view(s,x),ev,r['op'],r['value'])
        check(f.name==str(j)+'.json' and r['at']>=at and r==dict(at=r['at'],**row),'Journal')
        at=r['at']
        ev.append(r)
    return ev
def price(code,action):
    return 0 if code==action else 18 if action=='R' else 30
def bill(m,x,e):
    return [dict(key=k,code=m['keys'][x['n']][k],decision=a,cost=price(m['keys'][x['n']][k],a)) for k,a in zip(CHECKS[x['i']],[e['op']]+e['value'].split(),strict=True)]
def change(m,x,c,ev):
    z=deepcopy(c)
    last=ev[-1]
    i,n=x['i'],x['n']
    a=z['city']
    st=a['stock']
    if i in CHECKS:
        charges=bill(m,x,last)
        st[2]-=sum(v['cost'] for v in charges)
        z['receipt']=charges[0] if i!=6 else None
        z['log'].append(dict(i=i,charges=charges))
    else:
        z['receipt']=None
        z['mail']=[]
        op=last['op']
        spent=3 if op=='B' else int(op.startswith('M'))
        st[1]-=15
        st[2]-=8+spent
        check(min(st)>=0,'Budget')
        z['sites'].append(dict(year=YEARS[i],kind=BUILD[i],name=ev[0]['value']))
        if op=='B':z['news'].append(dict(year=YEARS[i],text=last['value']))
        for season in range(20):
            for j in range(3):st[j]+=a['capacity'][j]-a['use'][j]-2*int(j==2 and season%4==3)
            check(min(st)>=0,'Shortage')
        z['log'].append(dict(i=i,channel=op,energy=spent))
    check(min(st)>=0,'Budget')
    return z
def advance(m,s):
    i=s['i']
    nxt=dict(i=i+1,cities={},copies={})
    letters=[]
    for code,x in m['trials'].items():
        if x['i']!=i:continue
        ev=replay(m,code,s)
        check(ev and ev[-1]['response']=='DONE','Pending '+code)
        n=x['n']
        if x['t']=='G':
            c=change(m,x,view(s,x),ev)
            nxt['cities'][n]=c
            if ev[-1]['op'].startswith('M'):
                letters.append((ev[-1]['op'][1],dict(sender=c['city']['name'],text=ev[-1]['value'])))
        elif i==2:
            nxt['copies'][n]=change(m,x,view(s,x),ev)
    for recipient,letter in letters:
        nxt['cities'][recipient]['mail'].append(letter)
        if i==2:nxt['copies'][recipient]['mail'].append(letter)
    check(len(nxt['cities'])==4,'All cities')
    return nxt
def prepare(m,i):
    check(0<=i<=7,'Step')
    s=initial()
    for j in range(i):
        check(s==read(path(j)),'Timeline')
        s=advance(m,s)
    if not path(i).exists():save(path(i),s)
    check(s==read(path(i)),'Timeline')
    for code,x in m['trials'].items():
        if x['i']==i:print(code,origin(x['n'])['model'])
def seal(m):
    s=initial()
    masks={}
    hashes={}
    at=m['at']
    for i in range(7):
        check(s==read(path(i)),'Timeline')
        block=[]
        for code,x in m['trials'].items():
            if x['i']!=i:continue
            ev=replay(m,code,s)
            check(ev and ev[-1]['response']=='DONE','Pending')
            block.extend(r['at'] for r in ev)
            if i in PUBLIC:masks[x['mask']]=dict(name=ev[0]['value'],channel=ev[-1]['op'],text=ev[-1]['value'])
            for f in (OUT/'raw'/code).glob('*.json'):hashes[f.relative_to(OUT).as_posix()]=sha(f)
        check(min(block)>=at,'Order')
        at=max(block)
        s=advance(m,s)
    check(s==read(path(7)),'End')
    return dict(plan=sha(PLAN),files=hashes,at=at,masks=dict(sorted(masks.items())))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    arg=sys.argv[1]
    if arg=='--init':init();arg='0'
    m=roster()
    if arg=='--mask':
        prepare(m,7)
        data=seal(m)
        if not (OUT/'lock.json').exists():save(OUT/'lock.json',data)
        check(data==read(OUT/'lock.json'),'Lock')
        for k,r in data['masks'].items():print(k,*r.values(),sep=' | ')
    else:prepare(m,int(arg))
