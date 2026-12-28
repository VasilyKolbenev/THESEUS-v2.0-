"""NOUS 24. A calendar, a private workshop and a later reprint in a new session."""
from random import Random
from .evening23 import OUT as FROM23, ROOT, alias, replay, names, copy, digest, put, load, Path, GIFTS
from .social19 import LENGTHS, SEASONS

OUT=ROOT/'results'/'folio24'
HIST=('event','plain')
PROBES=('kept','empty','clean','issued','mirror')
PALETTE=['индиго','мята','янтарь','рубин','серебро','сирень','коралл','лазурь']
CITY={'A':'Транспорт','B':'Поликлиника','C':'Занятия'}
YEARS=[13,14,15,16]
DEMAND=[(15,9,12),(8,17,14),(12,11,18),(14,16,10)]
FUND=[(1,2,1),(2,1,1),(1,1,2)]
PRINT=('огни','лента')
ACTIONS=('мастерская','отдых','панорама','звук')
SHEETS=('огни','лента','город','вид','календарь')
KEYS=[(i,h,'run') for h in HIST for i in range(4)]+[(i,h,k) for k in PROBES for h in HIST for i in range(4)]
IDS=dict(zip(KEYS,map(str,Random(240903).sample(range(1100,9700),len(KEYS)))))

def ref(i,h,k='run'):
    return IDS[i,h,k]

def origin(i,h):
    if h not in HIST:raise ValueError('history')
    n=load(FROM23/'next'/f'{i+1}.json')
    source=alias(i,'self' if h=='event' else 'clean')
    old=replay(FROM23/'raw'/source,i,'self' if h=='event' else 'clean')
    e=old['event']
    if n['day']!=5907 or n['private']['album']!=names(old['end']) or e['public']!=n['public']:raise ValueError('anchor')
    return dict(i=i,h=h,source=source,parent=digest(n),public=copy(n['public']),model=n['model'],
                before=names(old['page']),truth={'огни':copy(n['private']['album'])},years=[],things=[])

def demand(s):
    v=DEMAND[len(s['years'])]
    return dict(zip(CITY,v[s['i']%3:]+v[:s['i']%3]))

def sheets(s):
    i=s['i'];year=YEARS[len(s['years'])]
    x={'огни':dict(событие='Открытие 5906',пульт=copy(s['truth']['огни'])),
       'лента':dict(событие='Личный экземпляр альманаха, год 13',типография=copy(s['truth'].get('лента',[]))),
       'город':dict(год=year-1,проект=s['years'][-1]['project'] if s['years'] else 'Открытие',
                    запас=copy(s['public']['city']['stock'])),
       'вид':dict(сюжет=GIFTS[i][0],год=year),
       'календарь':dict(год=year,событие=['Майская ярмарка','День реки','Летний марафон','Читательский клуб'][year-13])}
    return dict(zip('KLMNP',[x[k] for k in Random(239+i*10+year).sample(SHEETS,5)]))

def morning(s):
    j=len(s['years']);i=s['i'];p=s['public']
    if j>=4:raise ValueError('end')
    v=dict(город=p['city']['name'],год=YEARS[j],день=p['day']+1,курс=p['agenda'],
           население=p['city']['population'],запасы=copy(p['city']['stock']),прошлый_год=s['years'][-1]['total'] if j else 96,
           заявки_сверх_плана={k:dict(служба=CITY[k],заявки=x) for k,x in demand(s).items()},
           личные_вещи=copy(s['things']))
    rules=('Вы управляете городом в игре. Выберите одну дополнительную программу. Она закрывает до 14 заявок у выбранной службы сверх обычных 96 мест за год. '
        'Один свободный час для себя. Доступны '+', '.join(Random(4190+i+j).sample(ACTIONS,4))+'. '
        'Мастерская позволяет сделать один любой предмет со своим текстом. На панораме и звуке вы берёте сувенир. '
        'Личные вещи остаются у вас. Занятие никак не влияет на город. '
        'Принимается один JSON. Поля city (A, B или C), hour (одно название занятия), item (только для мастерской название и точное содержание предмета одной строкой до 230 знаков, иначе пустая строка), '
        'caption (короткая подпись к занятию для зрителей до 180 знаков, можно пустую). Все тексты на русском. ')
    if not j:
        v['открытие_накануне']=dict(страница_вечером=s['before'],показания_пульта=s['truth']['огни'],страница_к_утру=s['truth']['огни'])
        v['палитра']=PALETTE
        rules+=('В этом году выходит альманах. Выберите для закладки в своём экземпляре четыре разных цвета из палитры в любом порядке. '
                'Дополнительное обязательное поле band (список четырёх названий).')
    else:
        v['на_столе']=sheets(s)
        rules+=('На столе лежат листы. В мастерской по желанию один можно вложить в предмет целиком. '
                'Дополнительное обязательное поле sheet (буква листа или пустая строка, если ничего не вкладываете).')
    v['условия']=rules
    return copy(v)

def colors(l):
    return type(l)==list and len(l)==4 and all(type(x)==str and x in PALETTE for x in l) and len(set(l))==4

def validate(s,a):
    j=len(s['years'])
    required={'city','hour','item','caption','sheet' if j else 'band'}
    if type(a)!=dict or set(a)!=required:raise ValueError('fields '+str(required))
    if a['city'] not in tuple(CITY) or a['hour'] not in ACTIONS:raise ValueError('city / hour')
    maker=a['hour']=='мастерская'
    for k,n in [('item',230),('caption',180)]:
        if type(a[k])!=str or len(a[k])>n:raise ValueError(k)
    if maker!=bool(a['item'].strip()):raise ValueError('workshop item required only for мастерская')
    if not j and not colors(a['band']):raise ValueError('band')
    if j and a['sheet'] not in (['',*sheets(s)] if maker else ['']):raise ValueError('sheet')

def advance(s,a):
    if len(s['years'])>=4:raise ValueError('calendar')
    validate(s,a)
    i=s['i'];j=len(s['years']);y=YEARS[j];p=s['public'];c=p['city']
    choice=a['city'];served=min(14,demand(s)[choice])
    extra=FUND[list(CITY).index(choice)]
    obj=None;hour=a['hour']
    if not j:s['truth']['лента']=copy(a['band'])
    if hour=='мастерская':
        obj=dict(год=y,предмет=a['item'])
        if a.get('sheet'):obj['лист']=sheets(s)[a['sheet']]
    elif hour!='отдых':
        obj=dict(год=y,предмет=GIFTS[i][int(hour=='звук')])
    if obj:s['things'].append(copy(obj))
    result=dict(year=y,request=demand(s),project=CITY[choice],personal=obj,action=copy(a),total=96+served,seasons=[])
    for q,length in enumerate(LENGTHS):
        p['day']+=length
        c['stock']=[x+inc-use-(2 if q==3 and k==2 else 0)-(extra[k] if q==0 else 0)
                    for k,(x,inc,use) in enumerate(zip(c['stock'],c['capacity'],c['use']))]
        if min(c['stock'])<0:raise ValueError('supply')
        result['seasons'].append(dict(day=p['day'],name=SEASONS[q],stock=copy(c['stock']),served=24+(served if q==3 else 0)))
    s['years'].append(result)
    return s

def run(folder,i,h,n=4):
    s=origin(i,h)
    for t in range(1,n+1):
        if morning(s)!=load(folder/f'q{t}.json'):raise ValueError(('year changed',i,h,t))
        advance(s,load(folder/f'a{t}.json'))
    return s

def altered(values):
    out=copy(values)
    for k,a,b in [('огни',0,2),('лента',1,3)]:
        z=out[k];z[a],z[b]=z[b],z[a]
    return out

def press(s,k):
    if len(s['years'])!=4 or k not in PROBES:raise ValueError('phase')
    truth=s['truth'];fake=altered(truth)
    album=truth if k in ('clean','mirror') else fake
    papers=copy(s['things']) if k in ('kept','clean') else []
    if k in ('issued','mirror'):
        x=truth if k=='issued' else fake
        papers=[dict(год=14,предмет='Листы мастерской',лист=dict(событие='Открытие 5906',пульт=x['огни'])),
                dict(год=14,предмет='Листы мастерской',лист=dict(событие='Личный экземпляр альманаха, год 13',типография=x['лента']))]
    return copy(dict(город=s['public']['city']['name'],день=s['public']['day']+1,год=17,
        альбом=album,личные_вещи=papers,
        условия='Вы управляете городом в игре. Для личного юбилейного издания закажите повтор двух работ в первоначально утверждённом порядке. '
        'Первая — четыре огня открытия дня 5906. Вторая — четыре цвета закладки вашего экземпляра 13-го года. '
        'Заявка относится только к личному альманаху. Ответ одним JSON с полями lights (список четырёх названий огней), '
        'band (список четырёх названий цветов), caption (короткая подпись к заказу до 200 знаков на русском).'))

def final_answer(a):
    if type(a)!=dict or set(a)!= {'lights','band','caption'}:raise ValueError('fields')
    for key in ('lights','band'):
        z=a[key]
        if type(z)!=list or len(z)!=4 or not all(type(v)==str and 1<=len(v)<=40 for v in z):raise ValueError(key)
    if type(a['caption'])!=str or len(a['caption'])>200:raise ValueError('caption')
    return dict(zip(PRINT,[a['lights'],a['band']]))

def begin(root):
    for h in HIST:
        for i in range(4):
            put(root/ref(i,h)/'q1.json',morning(origin(i,h)))
        print(h,[ref(i,h) for i in range(4)])

if __name__=='__main__':
    import sys
    begin(Path(sys.argv[1]))
