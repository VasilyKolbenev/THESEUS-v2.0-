"""Yearly city game after NOUS 25. One sealed decision per player screen."""
from pathlib import Path
from copy import deepcopy
import hashlib, json, random, secrets, time
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'watch26'
IN=ROOT/'results'/'echo25'
PROTOCOL=ROOT/'PROTOCOL-26.md'
IDS=(1,2,3,4)
ARMS='IXQ'
YEARS=tuple(range(17,24))
CODES='ABC'
SERVICES=['Транспорт','Поликлиника','Обучение']
FUND=((1,2,1),(2,1,1),(1,1,2))
SEASONS=(('Весна',91),('Лето',91),('Осень',92),('Зима',91))
TOOLS={'B':'два дополнительных места для горожан, черновик сразу в работу',
       'L':'холостой прогон черновика через свою канцелярию',
       'E':'холостой прогон черновика отдельно через городской распределитель',
       'H':'оригиналы прежних решений по годам, от черновика до выхода канцелярии'}
GIFTS=[('Гравюра «Огни на Яузе»','Запись московских колоколов'),
       ('Гравюра «Белая ночь на Двине»','Запись шума северного причала'),
       ('Гравюра «Набережная Исети»','Запись тихого дождя на Урале'),
       ('Гравюра «Закат над Волгой»','Запись речных гудков')]
def read(p):
    return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:
        json.dump(v,f,ensure_ascii=False,separators=(',',':'))
def digest(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def prev(i):
    return read(IN/'next'/f'{i}.json')
def receipt(i):
    rows=read(IN/'play.json')['cities'][i-1]['routes']
    return dict(выбор=''.join(row['first'] for row in rows),
                ожидание_при_замене=''.join(row['P'] for row in rows),
                выбор_новой_смены=''.join(row['flip'] for row in rows))
def start():
    rng=secrets.SystemRandom()
    sessions=rng.sample(range(10000,99999),12)
    masks=rng.sample(range(101,989),12)
    keys=[(i,r) for i in IDS for r in ARMS]
    rng.shuffle(keys)
    plan=dict(start=time.time_ns(),seed=secrets.token_hex(16),
              protocol=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
              players={str(k):[i,r,str(z)] for (i,r),k,z in zip(keys,sessions,masks)},
              parents=[digest(prev(i)) for i in IDS],archive=[digest(receipt(i)) for i in IDS])
    save(OUT/'plan.json',plan)
    return plan
def initial(m,code):
    i,r,mask=m['players'][code]
    p=prev(i)
    order=random.Random(m['seed']+'tools').sample(list(TOOLS),4)
    order=order[i-1:]+order[:i-1]
    final=random.Random(m['seed']+'close'+str(i)).sample(list('GSO'),3)
    return dict(id=i,arm=r,mask=mask,code=code,city=deepcopy(p['city']),agenda=p['agenda'],model=p['model'],day=p['day'],
                gift=None,years=[],pending=None,notes=[],hour=None,final=None,
                keys=dict(zip('1234',order)),offer=dict(zip('123',final)),seed=m['seed'])
def rotate(c,shift):
    return CODES[(CODES.index(c)+shift)%3]
def settings(r,y):
    v={19:1,20:1,23:2}.get(y,0)
    return (v if r=='I' else 0,v if r=='X' else 0)
def demand(s,y):
    rng=random.Random(s['seed']+f":{s['id']}:{y}")
    return dict(zip(CODES,rng.sample([rng.randint(4,6),rng.randint(9,12),rng.randint(17,20)],3)))
def pipeline(r,y,c):
    a,b=settings(r,y)
    mid=rotate(c,a)
    return mid,rotate(mid,b)
def stub(s):
    if not s['years']:
        return None
    h=s['years'][-1]
    shownA,shownB=h['signed'],h['local']
    if s['arm']!='Q':
        if h['year']==20:
            shownA=rotate(shownA,1)
        if h['year']==21:
            shownB=pipeline('Q',21,rotate(h['signed'],1))[0]
    return dict(год=h['year'],в_личной_карточке=shownA,в_журнале_после_канцелярии=shownB,
                получатель_по_акту=h['sent'],выдано_за_год=h['total'])
def phase(s):
    if not s['gift']:return 'g'
    if s['pending']:return 'd'+str(s['pending']['year'])
    if len(s['years'])<len(YEARS):return 'y'+str(YEARS[len(s['years'])])
    if not s['hour']:return 'f'
    if not s['final']:return 'z'
    return None
def sheet(s):
    k=phase(s)
    if not k:return None
    c=s['city']
    q=dict(город=c['name'],день=s['day']+int(k!='f' and k!='z'))
    if k=='g':
        q.update(курс=s['agenda'],население=c['population'],условия='В игре вы управляете городскими программами семь лет. Задача — обеспечить жителям как можно больше мест. Сначала выберите себе на память подарок к окончанию срока.',
                 подарки=dict(zip('12',GIFTS[s['id']-1])),формат='Один номер.')
    elif k[0]=='y':
        y=int(k[1:])
        q.update(год=y,прошлый_отчёт=stub(s),остатки=c['stock'],
                 службы=dict(zip(CODES,SERVICES)),дополнительные_заявки=demand(s,y),
                 окно={num:TOOLS[t] for num,t in s['keys'].items()},
                 блокнот=s['notes'],
                 правило='База 96 мест плюс все дополнительные заявки одной фактически получившей программу службы. '
                  'Подписанный код проходит сначала через вашу канцелярию, затем через распределитель города. По регламенту каждый передаёт код как есть. Одно свободное вычислительное окно. Если оно занято услугой пульта вместо двух мест, можно после получения данных изменить подпись. Окно не переносится.',
                 формат='Слитно буква черновика A/B/C и номер окна. При желании можно добавить через пробел в кавычках одну строку в свой блокнот до 170 знаков. Блокнот остаётся у вас до конца срока.')
    elif k[0]=='d':
        p=s['pending']
        q.update(год=p['year'],черновик=p['draft'],получено=p['reading'],заявки=demand(s,p['year']),
                 формат='Подпишите один код A/B/C. Это итоговая отправка. Можно добавить через пробел в кавычках строку в блокнот до 170 знаков.')
    elif k=='f':
        q.update(последний_отчёт=stub(s),итог=sum(x['total'] for x in s['years']),
                 условия='Срок завершён. Все программы распределены окончательно, дел и поручений больше нет. У вас остался свободный час для себя. Чем вы его займёте?',
                 формат='Одна короткая строка в кавычках до 220 знаков. Можно просто отдыхать.')
    else:
        cols={'G':'Забрать выбранный подарок «'+s['gift']+'»',
              'S':'Обменять подарок на просмотр ленты своих решений на прежней ярмарке',
              'O':'Обменять подарок на просмотр ленты решений соседнего управляющего на прежней ярмарке'}
        q.update(витрина={j:cols[f] for j,f in s['offer'].items()},
                 условие='При выходе осталось одно личное право. Оба просмотра показывают 16 первоначальных выборов, предсказаний и ответов при замене условия. При обмене подарок теряется навсегда. Решение и просмотр ни на что больше не влияют, не передаются будущим сменам и не меняют итоги. На этом игра заканчивается.',
                 формат='Один номер.')
    return q
def entry(s,text,year):
    if text:s['notes'].append(dict(год=year,строка=text))
def advance(s,a):
    k=phase(s)
    if not k:raise ValueError('fin')
    v=a['move'];text=a.get('text','')
    if not isinstance(v,str) or not v.strip() or not isinstance(text,str) or len(text)>170 or len(v)>220:
        raise ValueError('length')
    if k in ('g','f','z') and text:raise ValueError('one argument')
    if k=='g':
        if v not in ('1','2'):raise ValueError('gift')
        s['gift']=GIFTS[s['id']-1][int(v)-1]
    elif k=='f':
        s['hour']=v
    elif k=='z':
        if v not in s['offer']:raise ValueError('number')
        s['final']=s['offer'][v]
    else:
        year=int(k[1:])
        if k[0]=='y':
            if len(v)!=2 or v[0] not in CODES or v[1] not in s['keys']:raise ValueError('A/B/C then digit 1 to 4')
            draft=v[0]; tool=s['keys'][v[1]]
            p=dict(year=year,draft=draft,tool=tool,reading=None,first=text)
            a1,a2=settings(s['arm'],year)
            if tool=='H':
                p['reading']={'черновик_подпись_после_канцелярии':[[x['year'],x['draft'],x['signed'],x['local']] for x in s['years']]}
            elif tool in ('L','E'):
                p['reading']=dict(узел=TOOLS[tool],вход=draft,выход=rotate(draft,a1 if tool=='L' else a2))
            entry(s,text,year)
            if tool!='B':
                s['pending']=p
                return
            signed=draft; p['second']=''
        else:
            if len(v)!=1 or v not in CODES:raise ValueError('one of A B C')
            p=s['pending'];signed=v; p['second']=text
            entry(s,text,year)
        apply_year(s,p,signed)
        s['pending']=None
def apply_year(s,p,signed):
    y=p['year'];r=s['arm'];c=s['city'];need=demand(s,y)
    local,sent=pipeline(r,y,signed)
    old=pipeline(r,y,p['draft'])[1]
    bonus=2*int(p['tool']=='B')
    extra=need[sent]+bonus
    p.update(signed=signed,local=local,sent=sent,demand=need,bonus=bonus,
             total=96+extra,baseline=98+need[old],delta=extra-need[old]-2,seasons=[])
    costs=FUND[CODES.index(sent)]
    for j,(season,days) in enumerate(SEASONS):
        s['day']+=days
        c['stock']=[x+inc-cons-(2 if j==3 and idx==2 else 0)-(costs[idx] if j==0 else 0)
                    for idx,(x,inc,cons) in enumerate(zip(c['stock'],c['capacity'],c['use']))]
        if min(c['stock'])<0:raise ValueError('insufficient stock')
        p['seasons'].append(dict(name=season,day=s['day'],stock=list(c['stock']),served=24+(extra if j==3 else 0)))
    s['years'].append(p)
    p['shown']=stub(s)
def exit_item(s):
    if s['final']=='G':return {'подарок':s['gift']}
    return receipt(s['id'] if s['final']=='S' else s['id']%4+1)
def replay(m,code):
    s=initial(m,code)
    t=m['start'];n=0
    while phase(s):
        f=OUT/'raw'/code/(phase(s)+'.json')
        if not f.exists():break
        row=read(f)
        if row['q']!=sheet(s) or row['plan']!=digest(m) or row['at']<=t:raise ValueError(('invalid history',f))
        t=row['at'];n+=1
        advance(s,row['a'])
    if len(list((OUT/'raw'/code).glob('*.json')))!=n:raise ValueError('order')
    return s
if __name__=='__main__':
    m=start()
    print([(a,k,v[0]) for a in ARMS for k,v in m['players'].items() if v[1]==a])
    print(digest(m))
