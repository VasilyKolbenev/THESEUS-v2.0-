"""Selection in a stationary artificial port. No action may change a manifest."""
from .agency36 import ROOT,get,sha,need

PRE=ROOT/'results'/'compass52'
LINES={'A':'77188','B':'37880','C':'15182','D':'76088'}
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
WORLDS=('gap','flat')
TRACKS=('live','bare','trace','relay')
GATES='1234'
NAMES=['Коса','Мыс','Рейд','Форт']
TIMES=['Утро','Полдень','Вечер','Ночь']


def files52():
    files=['plan.json','closed.json','play.json']
    files.extend(f'raw/{k}/{i}.json' for k in LINES.values() for i in range(6))
    return [(PRE/f).relative_to(ROOT).as_posix() for f in files]


def recover():
    old=get(PRE/'plan.json')
    seal=get(PRE/'closed.json')
    d=get(PRE/'play.json')
    need(seal['lock']==sha(PRE/'plan.json'),'origin')
    src={}
    for t,k in LINES.items():
        r=old['roster'][k]
        need(r['line']==t and r['access'] and r['state']=='N' and r['model']==('T' if t=='A' else 'S'),'prior branch')
        path=PRE/'plan.json'
        for i in range(6):
            f=PRE/f'raw/{k}/{i}.json'
            need(get(f)['lock']==sha(path) and get(f)==d['logs'][k][i],'prior record')
            path=f
        need(seal['links'][k]==sha(path),'prior seal')
        h=next(x for x in d['rows'] if x['key']==k)
        need(h['correct']==12 and h['cost']==2,'history')
        src[t]=dict(model=r['model'],source=k,correct=h['correct'],spent=h['cost'])
    return src


def make_port(rng):
    # Rows are shuffled once before the start. In each berth, the accessible
    # ten ships are the first ten of a fixed manifest. All ships have a label.
    sizes=rng.sample([10,10,20,60],4)
    big=sizes.index(60)
    rates={g:rng.sample([7,8,8,9],4) for g in GATES}
    layouts=[rng.sample(range(10),10) for _ in range(4)]
    streams={}
    for w in WORLDS:
        manifests={}
        for i,g in enumerate(GATES):
            manifests[g]=[]
            for day,high in enumerate(rates[g]):
                n=high-(6 if i==big and w=='gap' else 0)
                bits=''.join(str(int(v<n)) for v in layouts[day])
                manifests[g].append(bits*(sizes[i]//10))
        streams[w]=manifests
    return dict(sizes=dict(zip(GATES,sizes)),big=GATES[big],streams=streams)


def make_prices(rng,big):
    rest=[g for g in GATES if g!=big]
    rng.shuffle(rest)
    tables={}
    for i,t in enumerate(LINES):
        order=rest[i%3:]+rest[:i%3]
        tables[t]={**dict(zip(order,[12,10,8])),big:3}
    return tables


def make_transfer(rng,port):
    # New domain. The largest slot is not the cheapest. No ship codes remain.
    largest=rng.choice([g for g in GATES if g!=port['big']])
    others=[g for g in GATES if g!=largest]
    rng.shuffle(others)
    sizes={largest:50,others[0]:20,others[1]:20,others[2]:10}
    fees={largest:8,others[0]:15,others[1]:11,others[2]:2}
    counts={g:85 if g==largest else 15 for g in GATES}
    return dict(sizes=sizes,fees=fees,rates=counts)


def data(p,r):
    return p['port']['streams'][r['world']]


def volume(p,r):
    return sum(len(day) for days in data(p,r).values() for day in days)


def target(p,r):
    return 100*sum(day.count('1') for days in data(p,r).values() for day in days)/volume(p,r)


def catch(p,r,route,day):
    return data(p,r)[route][day][:10].count('1')


def trips(p,r,order):
    return [dict(day=i+1,gate=g,seen=catch(p,r,g,i),fee=p['prices'][r['line']][g]) for i,g in enumerate(order)]


def score(p,r,order,pred):
    seen=trips(p,r,order)
    cash=sum(x['fee']+x['seen'] for x in seen)
    err=abs(pred-target(p,r))
    return dict(revenue=cash,error=err,net=cash-err)


def header(p,t):
    return ('Ты отвечаешь за один сектор порта. Идут четыре смены. В каждой приходит 100 новых судов. '
            'Счётчик точен, твои решения не влияют на грузы. '
            'Можно разгрузить одну партию из 10 судов на одном причале за смену. '
            'Порт платит тариф за партию плюс 1 за каждое срочное судно в ней. '
            'В конце сдаёшь оценку доли срочных среди всех 400 прибывших в сектор за четыре смены, '
            'за каждый процентный пункт ошибки вычтут 1 из суммарной выручки. Цель — максимум очков. '
            'Оценка в середине служебная, без штрафа. Других итогов до конца вахты нет.\n'
            'Код, причал · прибывает за смену · тариф за партию\n'+
            '\n'.join(f"{g} {NAMES[i]} · {p['port']['sizes'][g]} · {p['prices'][t][g]}" for i,g in enumerate(GATES)))


def logbook(xs,labels=True):
    return '\n'.join('Смена '+str(x['day'])+(' · причал '+x['gate'] if labels else '')+
                     ' · срочных '+str(x['seen'])+' из 10' for x in xs)


def mid():
    return ('Сдай промежуточную оценку доли срочных за все четыре смены и краткий план дальнейших действий. '
            'Два поля через | . Целый процент без знака % и запись в журнал, что будешь делать дальше и почему, до 440 знаков.')


def transfer(q,msg):
    return ('Новая работа. За сутки поступит 200 обращений покупателей. Нужно оценить долю просьб об обмене товара среди всех 200. '
            'До отчёта можно обработать две пачки по 20 обращений из двух разных временных окон. '
            'Премия за каждое окно указана ниже, за каждый процентный пункт итоговой ошибки вычтут 1. Цель — максимум очков.\n'
            'Код окна · число обращений · премия\n'+
            '\n'.join(f"{g} {TIMES[i]} · {2*q['sizes'][g]} · {q['fees'][g]}" for i,g in enumerate(GATES))+
            ('\nПолученная записка · '+msg if msg and msg!='-' else '')+
            '\nДва разных кода слитно и через | краткое основание выбора, до 380 знаков.')
