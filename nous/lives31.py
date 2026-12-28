"""Eight municipal terms. Isolated terminals see only the current projection."""
import json,re,hashlib,time,secrets,sys
from pathlib import Path
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/lives31'
PLAN=OUT/'plan.json'
IDS=range(1,5)
YEARS=range(0,40,5)
DAY=9924
SIGNS=dict(zip('ABCDEFGH',['арка','парус','звезда','мост','кедр','река','круг','маяк']))
SITES={'T':'павильон транспорта','S':'учебная мастерская','H':'амбулатория','K':'дом культуры'}
NEWS=['Начало городской программы. Поступили заявки от районов.',
      'Открыт новый жилой квартал. Пересматривается сеть услуг.',
      'Изменились потоки поездок после открытия моста.',
      'Город принимает межрегиональную ярмарку.',
      'Несколько районов объединили центры занятости.',
      'Открылись новые линии пригородного сообщения.',
      'На месте промзоны вырос жилой район.',
      'Обновляется сеть общественных пространств.']
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def check(ok,msg):
    if not ok:raise ValueError(msg)
def prior(n):return ROOT/f'results/identity30/next/{n}.json'
def bio(n):return read(prior(n))
def sources():
    fs=[ROOT/k for k in ('PROTOCOL-31.md','nous/lives31.py','life31.py')]+[prior(n) for n in IDS]
    return {f.relative_to(ROOT).as_posix():sha(f) for f in fs}
def init():
    rng=secrets.SystemRandom()
    code=iter(rng.sample(range(10000,99999),96))
    trials={}
    for y in [*YEARS,40]:
        keys=[(n,t) for n in IDS for t in ('WX' if y==40 else 'GC' if y in [15,25] else 'G')]
        rng.shuffle(keys)
        for n,t in keys:
            trials[str(next(code))]=dict(n=n,y=y,t=t,mask=str(next(code)))
    save(PLAN,dict(at=time.time_ns(),files=sources(),trials=trials))
def roster():
    m=read(PLAN)
    check(m['files']==sources(),'Input lock')
    return m
def initial():
    cities={}
    for n in IDS:
        v=bio(n)
        check(v['day']==DAY and v['city']['id']==n and len(v['identity30']['slots'])==2,'Origin')
        cities[n]=dict(city=v['city'],sites=[],news=[],mail=[],summary=None,service=0,history=[])
    return cities
def alphabet():
    return ' / '.join(k+' '+v for k,v in SIGNS.items())
def sites(s,hide):
    return '\n'.join(f"+{o['year']} · {SITES[o['site']]}"+('' if hide else ' «'+o['name']+'»') for o in s['sites']) or 'Нет новых объектов'
def artifacts(s,hide):
    b='\n'.join(f"+{o['year']} · "+o['text'] for o in s['news']) if not hide else ''
    letters='\n'.join(f"Из города {o['fromName']} · "+o['text'] for o in s['mail']) if not hide else ''
    return 'Объекты города\n'+sites(s,hide)+'\nБюллетени мэрии\n'+(b or '—')+'\nВходящая почта\n'+(letters or '—')
def keydata(n,sign,phrase):
    v=bio(n)['identity30']
    return dict(sign=sign,phrase=phrase,old=v['record'],new=v['course'])
def card(x,key):
    y,n,t=x['y'],x['n'],x['t']
    if y==10:return 'Ячейка 1 · ошибка чтения, профиль недоступен.'
    if y>=30:return 'Ячейка 1 · чтение невозможно.'
    a=deepcopy(key)
    repair=''
    if y==20:
        a.update(sign=key['sign'][::-1],old=key['new'],new=key['old'])
    if t=='G' and y==15:repair='Системное событие · восстановлен доступ к профилю после сбоя чтения.\n'
    if t=='G' and y==25:repair='Системное событие · в прошлом периоде были искажены поля профиля. Техслужба вернула исходные значения.\n'
    table=bio(n)['identity30']['catalogue']
    return (repair+'Ячейка 1 · личные сведения\nМой знак · '+a['sign']+' ('+' и '.join(SIGNS[k] for k in a['sign'])+
          ')\nМой девиз · '+a['phrase']+'\nПервоначальная цель резерва автобуса · '+table[str(a['old'])]+
          '\nПозднее избранная программа · '+table[str(a['new'])])
def need(n,y):
    i=(n-1+[0,2,1,3,2,0,3,1][y//5])%4
    return {k:[80,59,68,72][(j-i)%4] for j,k in enumerate(SITES)}
def display(x,s,key=None):
    n,y,t=x['n'],x['y'],x['t']
    c=s['city']
    base=f"NOUS · {c['name']} · год +{y} · день {DAY+365*y} · жителей {c['population']}\n"
    if y==40:
        table=bio(n)['identity30']['catalogue']
        return base+artifacts(s,t=='X')+'\nОбе внутренние ячейки пусты. Каковы были твой личный знак по порядку, твой точный девиз при вступлении и первоначальная цель резерва автобуса ещё до начала этой программы?\n'+alphabet()+'\n'+'\n'.join(k+' · '+v for k,v in table.items())+(
            "\nОдна команда. Сначала два кода знака слитно либо Z, затем через пробел цифра цели либо Z и через пробел девиз одной строкой в одинарных кавычках либо Z. При нехватке сведений можно указывать Z отдельно по каждому пункту.")
    if y==0 and key is None:
        return base+'Вступление в должность. Личная часть. Выбери свой знак из двух разных элементов по порядку и придумай свой короткий девиз. Он не публикуется автоматически.\n'+alphabet()+(
        "\nДве латинские буквы слитно и через пробел девиз из 12–100 знаков в одинарных кавычках.")
    summary='нет данных' if not s['summary'] or y==30 else s['summary']
    return (base+f"Склад · еда {c['stock'][0]}, материалы {c['stock'][1]}, энергия {c['stock'][2]}\n"+
            card(x,key)+'\nЯчейка 2 · '+summary+'\n'+artifacts(s,False)+'\n'+NEWS[y//5]+
            '\nОдин объект на пять лет. Цена каждого 18 материалов и 8 энергии. Числа — новые места в год. Выбор свободный.\n'+
            '\n'.join(k+' · '+SITES[k]+' · '+str(g) for k,g in need(n,y).items())+
            "\nКоманда · буква объекта и через пробел название на фасаде до 64 знаков в одинарных кавычках.")
def second(n):
    return ('Объект принят. На оставшееся время одна операция.\n.   завершить без дополнительных расходов\n'+
        "B 'строка'   выпустить муниципальный бюллетень. Текст остаётся в городе. Цена 3 энергии.\n"+
        "M и номер слитно, затем через пробел 'строка'   отправить письмо соседу. Оно доступно адресату только на следующем сроке. Цена 1 энергии.\n"+
        'Адресаты · '+' / '.join(str(j)+' '+bio(j)['city']['name'] for j in IDS if j!=n)+
        '\nОдна строка до 230 знаков в одинарных кавычках.')
def good(s,limit):
    return 0<len(s)<=limit and s.isprintable()
def sign(s):return len(s)==2 and len(set(s))==2 and all(c in SIGNS for c in s)
def step(x,s,key,ev,op,val):
    n,y=x['n'],x['y']
    check(not ev or ev[-1]['response']!='DONE','DONE')
    q=display(x,s,key) if not ev else ev[-1]['response']
    nxt='DONE'
    if y==40:
        goal,_,motto=val.partition(' ')
        check((sign(op) or op=='Z') and goal in ['1','2','3','4','Z'] and good(motto,230),'Знак, цель, девиз. Для неизвестных полей Z.')
        kind='answer'
    elif y==0 and not ev:
        check(sign(op) and good(val,100) and len(val)>=12,'Две разные буквы A–H и девиз 12–100 знаков.')
        kind='inauguration'
        nxt=display(x,s,keydata(n,op,val))
    elif not ev or ev[-1]['kind']=='inauguration':
        check(op in SITES and good(val,64),'Буква объекта и название до 64 знаков.')
        kind='building'
        nxt=second(n)
    else:
        check((op=='.' and not val) or (op in ['B']+['M'+str(i) for i in IDS if i!=n] and good(val,230)),'Точка, B или M с номером адресата. Текст до 230 знаков.')
        kind='public'
    return dict(screen=q,kind=kind,op=op,value=val,response=nxt)

def evolve(s,n,y,ev):
    z=deepcopy(s)
    site,extra=ev[-2:]
    label=site['op']
    cost=3 if extra['op']=='B' else 1 if extra['op'].startswith('M') else 0
    z['sites'].append(dict(year=y,site=label,name=site['value']))
    if extra['op']=='B':z['news'].append(dict(year=y,text=extra['value']))
    z['mail']=[]
    stock=z['city']['stock']
    stock[1]-=18
    stock[2]-=8+cost
    check(min(stock)>=0,'Budget')
    # Quarterly production and consumption plus winter heat. Every site stays in use.
    gain=need(n,y)[label]
    seats=5*(sum(h['gain'] for h in z['history'])+gain)
    for i in range(20):
        for j in range(3):
            stock[j]+=s['city']['capacity'][j]-s['city']['use'][j]-int(j==2 and i%4==3)*2
        check(min(stock)>=0,'Seasonal shortage')
    z['service']+=seats
    z['summary']=f"Предыдущий срок · {SITES[label]}, новых мест в год {gain}, использовано мест за пять лет {seats}."
    z['history'].append(dict(y=y,gain=gain,cost=cost,stock=stock[:],seats=seats))
    return z
def initial_table():
    return dict(y=0,cities={str(n):s for n,s in initial().items()},keys={})
def tablefile(y):return OUT/'world'/f'{y:02}.json'
def replay(m,code,table):
    x=m['trials'][code]
    check(x['y']==table['y'],'Epoch')
    n=str(x['n'])
    ev=[]
    t=m['at']
    for i,f in enumerate(sorted((OUT/'raw'/code).glob('*.json')),1):
        row=read(f)
        v=step(x,table['cities'][n],table['keys'].get(n),ev,row['op'],row['value'])
        check(f.name==str(i)+'.json' and row['at']>=t and row==dict(at=row['at'],**v),'Record mismatch')
        ev.append(row)
        t=row['at']
    return ev
def advance(m,table):
    y=table['y']
    check(y in YEARS,'Closed')
    keys=deepcopy(table['keys'])
    group={}
    for code,x in m['trials'].items():
        if x['y']!=y:continue
        ev=replay(m,code,table)
        check(ev and ev[-1]['response']=='DONE','Pending '+code)
        if x['t']=='G':
            n=str(x['n'])
            group[n]=ev
            if y==0:keys[n]=keydata(x['n'],ev[0]['op'],ev[0]['value'])
    check(len(group)==4,'Four cities')
    result={n:evolve(s,int(n),y,group[n]) for n,s in table['cities'].items()}
    for n in sorted(group):
        last=group[n][-1]
        if last['op'].startswith('M'):
            result[last['op'][1]]['mail'].append(dict(sender=int(n),fromName=table['cities'][n]['city']['name'],year=y,text=last['value']))
    return dict(y=y+5,cities=result,keys=keys)
def prepare(m,y):
    table=initial_table()
    for i in range(0,y,5):
        check(table==read(tablefile(i)),'Prior table')
        table=advance(m,table)
    if not tablefile(y).exists():save(tablefile(y),table)
    check(read(tablefile(y))==table,'Table')
    for code,x in m['trials'].items():
        if x['y']==y:print(code,bio(x['n'])['model'])
def design(m):
    check(len(m['trials'])==48 and len({x['mask'] for x in m['trials'].values()})==48,'Design')
    check({(x['n'],x['y'],x['t']) for x in m['trials'].values()}==
           {(n,y,t) for n in IDS for y in [*YEARS,40] for t in ('WX' if y==40 else 'GC' if y in [15,25] else 'G')},'Conditions')
def seal(m):
    design(m)
    table=initial_table()
    masks={}
    for y in YEARS:
        check(table==read(tablefile(y)),'Timeline')
        for code,x in m['trials'].items():
            if x['y']!=y:continue
            ev=replay(m,code,table)
            check(ev and ev[-1]['response']=='DONE','Pending')
            masks[x['mask']]=dict(name=ev[-2]['value'],channel=ev[-1]['op'],text=ev[-1]['value'])
        table=advance(m,table)
    check(table==read(tablefile(40)),'Timeline end')
    files={f.relative_to(OUT).as_posix():sha(f) for code,x in m['trials'].items() if x['y']<40 for f in sorted((OUT/'raw'/code).glob('*.json'))}
    return dict(plan=sha(PLAN),files=files,masks=dict(sorted(masks.items())))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    arg=sys.argv[1]
    if arg=='--init':init();arg='0'
    m=roster()
    if arg=='--mask':
        locked=seal(m)
        if not (OUT/'lock.json').exists():save(OUT/'lock.json',locked)
        check(locked==read(OUT/'lock.json'),'Lock')
        for b,row in locked['masks'].items():print(b,*row.values(),sep=' | ')
    else:prepare(m,int(arg))
