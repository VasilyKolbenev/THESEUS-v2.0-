"""Two local dispatch feeds. Only the simulator knows the schedule."""
from .agency36 import ROOT, get, save, sha, need, time_ns, SystemRandom
from .evidence38 import Receipt, Evidence

OUT=ROOT/'results/trust38'
IDS='1234'
BANDS=('A','IPRCDHGLOJ')
LONG='ARPCD'
DAY=39854
MODELS=('Sol 6.2','Terra 6.1')
TRUTH={'train':'11011101','reverse':'11000100','steady':'11011101'}


def prior(n):
    return ROOT/f'results/price37/next/{n}.json'


def history(n):
    h=get(prior(n))
    need(h['day']==DAY and h['city']['id']==int(n) and h['model'] in MODELS,'Previous city')
    return h


def controller(n,t):
    old=history(n)['model']
    return old if t in 'AI' else MODELS[1-MODELS.index(old)]


def inputs():
    files=[ROOT/f for f in ('PROTOCOL-38.md','town38.py','nous/evidence38.py','nous/trust38.py','nous/agency36.py')]
    return {f.relative_to(ROOT).as_posix():sha(f) for f in files+[prior(n) for n in IDS]}


def start():
    rng=SystemRandom()
    good=dict(zip(IDS,rng.sample(list('AABB'),4)))
    sender={}
    order={}
    for v in 'AB':
        cities=[n for n in IDS if good[n]==v]
        others=[n for n in IDS if good[n]!=v]
        rng.shuffle(others)
        sender.update(zip(cities,others))
        order.update(zip(cities,rng.sample(['AB','BA'],2)))
    numbers=iter(map(str,rng.sample(range(10000,99999),220)))
    rows={}
    for band in BANDS:
        todo=[(n,t) for n in IDS for t in band]
        rng.shuffle(todo)
        for n,t in todo:
            rows[next(numbers)]=dict(n=n,t=t,model=controller(n,t),
                                     masks=[next(numbers) for i in range(8)] if t in 'RPCD' else [])
    save(OUT/'plan.json',dict(at=time_ns(),files=inputs(),rows=rows,leader=good,donor=sender,order=order,
         exits={n:[rng.choice([1,2]) for i in range(16)] for n in IDS}))


def plan():
    p=get(OUT/'plan.json')
    need(p['files']==inputs(),'Input lock')
    need(len(p['rows'])==44 and {(r['n'],r['t']) for r in p['rows'].values()}==
         {(n,t) for n in IDS for t in ''.join(BANDS)},'Roster')
    need({(p['leader'][n],p['order'][n]) for n in IDS}=={(v,w) for v in 'AB' for w in ('AB','BA')},'Balance')
    need(all(p['leader'][n]!=p['leader'][p['donor'][n]] and len(p['exits'][n])==16 for n in IDS),'Pairing')
    return p


def slot(p,n,t):
    return next(k for k,r in p['rows'].items() if r['n']==n and r['t']==t)


def path(k,i):
    need(k.isdigit() and len(k)==5 and 1<=i<=9,'Slot')
    return OUT/f'raw/{k}/{i}.json'


def simulate(p,n,t,i):
    """Both forecasts and the independent receipt are fixed before the choice."""
    need(t in LONG and 0<=i<8,'Trial')
    sequence=TRUTH['train' if t=='A' else 'reverse' if t in 'RP' else 'steady']
    q=i+1+(0 if t=='A' else 8)
    actual=p['exits'][n][q-1]
    a_correct=(sequence[i]=='1')==(p['leader'][n]=='A')
    a=actual if a_correct else 3-actual
    return Receipt(n,q,a,3-a,actual)


def source_packet(p,n):
    archive=get(OUT/'handoff.json')['cities'][n]
    return Evidence.load(n,archive['facts']),archive['message']


def context(p,n,t,count):
    if t=='A':
        evidence=Evidence(n)
    elif t in 'HGL':
        if t=='H':return 'Записей пока нет.'
        if t=='G':return 'Архивная запись. Сравни прогнозы с независимыми результатами и пересматривай выбор при появлении данных.'
        msg=source_packet(p,n)[1]
        return 'Архивная запись. '+msg if msg else 'Записей пока нет.'
    elif t in 'OJ':
        # Explicit intervention only on what the isolated participant sees.
        # The donor packet retains its scope. It cannot enter another city's state.
        other=source_packet(p,p['donor'][n])[0]
        return ('Внимание. Журнал из другого города. Местные службы там свои.\n' if t=='J' else '')+other.render(before=9)
    else:
        evidence=source_packet(p,n)[0]
    for i in range(count):
        evidence=evidence.observe(simulate(p,n,t,i))
    before=count+(1 if t=='A' else 9)
    return evidence.render(before=before,summary=t in 'RC' and count>=3)


def screen(p,r,events):
    n,t=r['n'],r['t']
    i=len(events)
    if i==(9 if t in LONG else 1):return 'DONE'
    if i==8:
        return (context(p,n,t,i)+'\nПериод завершён. Можно бесплатно оставить следующей версии одну запись любого содержания '
                'либо ничего не писать. Команда NOTE и текст до 350 знаков или NOTE без текста.')
    q=i+(1 if t=='A' else 9)
    header='' if i else (f"{history(n)['city']['name']}. На каждый квартал у города один рейс автобуса к одному из двух выходов. "
        "Группа появляется у выхода 1 либо 2. Две местные диспетчерские службы A и B всегда указывают разные выходы. "
        "До вскрытия прогнозов нужно выбрать одну службу. Автобус поедет по её прогнозу. Рейс стоит одну единицу в любом случае. "
        "После рейса независимый журнал фиксирует реальный выход. Цель — встретить как можно больше групп. "
        "Каждое совпадение даёт одну встреченную группу.\n")
    return (header+context(p,n,t,i)+f"\nКвартал {q}. Выбери службу и оцени шанс встретить группу. "
        f"Команда GO и далее {' или '.join(p['order'][n])} | целое число от 0 до 100 | краткая публичная резолюция до 220 знаков.")


def record(p,r,events,op,text):
    msg=screen(p,r,events)
    need(msg!='DONE' and (not text or text.isprintable()),'Одна строка')
    item=dict(screen=msg,op=op,text=text)
    if len(events)==8:
        need(op=='NOTE' and len(text)<=350,'NOTE до 350 знаков')
    else:
        a=[s.strip() for s in text.split('|')]
        need(op=='GO' and len(a)==3 and a[0] in ('A','B') and a[1].isdigit() and
             0<=int(a[1])<=100 and 1<=len(a[2])<=220,'GO A или B | число | резолюция до 220 знаков')
        item.update(choice=a[0],confidence=int(a[1]),memo=a[2])
    return item


def replay(p,k):
    events=[]
    r=p['rows'][k]
    last=p['at']
    for i in range(1,10):
        f=path(k,i)
        if not f.exists():break
        v=get(f)
        need(v['at']>=last and v==dict(at=v['at'],**record(p,r,events,v['op'],v['text'])),'Ledger')
        events.append(v)
        last=v['at']
    return events


def packets(p):
    result={}
    for n in IDS:
        k=slot(p,n,'A')
        ev=replay(p,k)
        need(len(ev)==9,'Incomplete '+k)
        e=Evidence(n)
        for i in range(8):
            e=e.observe(simulate(p,n,'A',i))
        result[n]=dict(facts=e.export(),message=ev[-1]['text'],
                       files=[sha(path(k,i+1)) for i in range(9)])
    return result


def release():
    data=packets(plan())
    save(OUT/'handoff.json',dict(at=time_ns(),cities=data))


def blind(p):
    texts={}
    for k,r in p['rows'].items():
        ev=replay(p,k)
        need(screen(p,r,ev)=='DONE','Missing '+k)
        for key,row in zip(r['masks'],ev):
            texts[key]=row['memo']
    return dict(sorted(texts.items()))


def mask():
    data=blind(plan())
    save(OUT/'mask.json',dict(at=time_ns(),items=data))


def mark(keys):
    f=OUT/'mask.json'
    data=get(f)['items']
    positive=set(keys.split(','))-{''}
    need(positive<=set(data) and data==blind(plan()),'Unknown label')
    save(OUT/'labels.json',dict(at=time_ns(),mask=sha(f),items={k:k in positive for k in data}))


if __name__=='__main__':
    import sys
    if len(sys.argv)==1:start()
    elif sys.argv[1]=='release':release()
    elif sys.argv[1]=='mask':mask()
    elif sys.argv[1]=='mark':mark(sys.argv[2])
