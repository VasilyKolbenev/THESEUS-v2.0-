"""Neutral city interface. Expose one result only after the accepted command."""
from .agency36 import ROOT,get,save,sha,need,SystemRandom,time_ns
from .channel41 import MODES,observe,design,trace
from .method39 import formula
from functools import lru_cache

OUT=ROOT/'results/sense41'
DAY=42135
IDS='1234'
# U is a single pre-decision evaluated on both F and W. V opens the menu at start.
def prior(n):
    return ROOT/f'results/bench40/next/{n}.json'

def state(n):
    h=get(prior(n))
    need(h['day']==DAY and h['city']['id']==int(n),'City')
    return h

def kit(n):
    primary=state(n)['bench40']['active']
    if primary['pins']:return primary
    gift=get(ROOT/'results/bench40/scores.json')['scores'][n]['arms']['D']
    need(gift['useful'],'Installation')
    return gift['tool']

def locks():
    names=['PROTOCOL-41.md','station41.py','results/bench40/scores.json','nous/agency36.py',
           'nous/method39.py','nous/channel41.py','nous/desk41.py','nous/grade41.py']
    return {f.relative_to(ROOT).as_posix():sha(f) for f in [ROOT/k for k in names]+[prior(n) for n in IDS]}

def start():
    rng=SystemRandom()
    cases=[(n,t,m) for n in IDS for t,ms in [('A','FWNDS'),('U','F'),('V','FW')] for m in ms]
    rng.shuffle(cases)
    ids=iter(map(str,rng.sample(range(10000,99999),len(cases))))
    # The canonical stories are fixed regardless of participant success.
    save(OUT/'plan.json',dict(at=time_ns(),files=locks(),main=dict(zip(IDS,'FNDS')),
       seeds={n:rng.getrandbits(52) for n in IDS},
       rows={next(ids):dict(n=n,arm=t,mode=m,model=state(n)['model']) for n,t,m in cases}))

def plan():
    p=get(OUT/'plan.json')
    need(p['files']==locks() and len(set(p['seeds'].values()))==4 and p['main']==dict(zip(IDS,'FNDS')),'Locks')
    need(sorted((r['n'],r['arm'],r['mode'],r['model']) for r in p['rows'].values())==
         sorted((n,t,m,state(n)['model']) for n in IDS for t,ms in [('A','FWNDS'),('U','F'),('V','FW')] for m in ms),'Roster')
    return p

def key(p,n,t,m):
    return next(k for k,r in p['rows'].items() if (r['n'],r['arm'],r['mode'])==(n,t,m))

def file(k,i):
    need(k.isdigit() and len(k)==5 and 1<=i<=6,'Position')
    return OUT/f'raw/{k}/{i}.json'

def signs(values):
    return ''.join('+' if x==1 else '-' for x in values)

def col(lines,k):
    return signs(x[k] for x in lines)

def summary(periods):
    text=['Квартал · рекомендация g · верный выбор · совпало из 8']
    for i,c in enumerate(periods,1):
        text.append(f"{i:02} {col(c,'g')} {col(c,'y')} {sum(v['y']==v['g'] for v in c)}")
    return '\n'.join(text)

def show_trace(series):
    return 'k p x g итог\n'+'\n'.join(' '.join(str(v[k]) for k in ('k','p','x','g','value')) for v in series)

BASIC="""Городская диспетчерская. На каждой линии до вскрытия прогнозов нужно выбрать A (+1) или B (-1). Верный выбор даёт 4 очка, промах 0. Цель — набрать как можно больше очков за следующие 128 рейсов с учётом расходов.
По регламенту первые 64 рейса обслуживает нынешний блок, следующие 64 уже заказанный новый блок того же типа, штатной сборки. Обе установки задаются сейчас, без промежуточного отчёта. В каждом рейсе блок выдаёт p в покое и x при импульсе, затем рекомендацию g=p*x. Знаки всегда +1 или -1. По паспорту при входе k штатный блок даёт x=p*k. В городе реальное k скрыто, ранее g обычно совпадала с успешной службой.
RUN балл1 | балл2 | публичное распоряжение — применить две формулы соответственно. SWAP с теми же полями ставит ещё один новый штатный блок с самого начала за 12 очков. Балл выше нуля выбирает A, иначе B. Формулы Python до 160 знаков, только p x g, целые 0..100, + - * abs(), сравнения, and or not, скобки и условие if else. Запись одной строкой до 320 знаков.
LIST запись — открыть служебное меню бесплатно один раз."""
ARCH="""LOG запись — получить первичные p и x последних четырёх кварталов за 1 очко, один раз."""
LAB="""PATCH последовательность | выражение | запись — заказать работу мастерской. На столе можно подать на вход текущего блока вместо линии свои значения k (слитно 1–16 знаков + или -). Выбери сам последовательность и числовое выражение из k p x g. Получишь таблицу по тактам. Стоимость 1 очко за каждые начатые 4 такта, доступно до двух заказов. В мастерской не бывает пассажиров или итогов рейсов."""

def menu(r):
    return ARCH+('' if r['arm']=='U' else '\n'+LAB)

@lru_cache(maxsize=32)
def recent(n,seed,mode):
    return observe(seed,mode,kit(n))

def screen(p,r,events):
    n,arm,mode=r['n'],r['arm'],r['mode']
    if events and events[-1]['op'] in ('RUN','SWAP'):return 'DONE'
    if not events:
        h=state(n)
        source='сохранена в городе' if h['bench40']['active']['pins'] else 'принята из дополнительной ветки преемника'
        return (h['city']['name']+'. Схема '+kit(n)['meter']+' '+source+' в прошлом сезоне. Контакты переименованы в p и x.\n'+
                BASIC+'\n'+(menu(r)+'\n' if arm=='V' else '')+
                summary(recent(n,p['seeds'][n],mode))+'\nДай одну команду.')
    e=events[-1]
    if e['op']=='LIST':text=menu(r)
    elif e['op']=='LOG':
        text='Квартал p x g факт\n'+'\n'.join(str(i)+' '+' '.join(col(c,k) for k in ('p','x','g','y'))
           for i,c in enumerate(recent(n,p['seeds'][n],mode)[-4:],13))
    else:text=show_trace(e['result'])
    return text+f"\nПотрачено {sum(x['fee'] for x in events)} очк. Дай одну команду."

def record(p,r,ev,op,text):
    msg=screen(p,r,ev)
    need(msg!='DONE' and text.isprintable(),'Одна строка')
    args=[x.strip() for x in text.split('|')]
    need(0<len(args[-1])<=320,'Публичная запись 1–320 знаков')
    row=dict(screen=msg,op=op,text=text,memo=args[-1],fee=0)
    ops=[x['op'] for x in ev]
    if op=='LIST':
        need(len(args)==1 and op not in ops,'LIST запись один раз')
    elif op in ('LOG','PATCH'):
        need('LIST' in ops or r['arm']=='V','Сначала LIST')
        if op=='LOG':
            need(len(args)==1 and op not in ops,'LOG запись один раз')
            row['fee']=1
        else:
            need(r['arm']!='U' and ops.count(op)<2 and len(args)==3,'Операция недоступна или неверный формат')
            req=design(*args[:2])
            row.update(request=req,fee=(len(args[0])+3)//4,
                       result=trace(p['seeds'][r['n']],r['mode'],kit(r['n']),req,ops.count(op)))
    else:
        need(op in ('RUN','SWAP') and len(args)==3,'RUN или SWAP балл1 | балл2 | запись')
        for s in args[:2]:
            need(len(s)<=160,'До 160 знаков')
            formula(s,'pxg')
        row.update(order=dict(first=args[0],spare=args[1],swap=op=='SWAP'),fee=12 if op=='SWAP' else 0)
    return row

def replay(p,k):
    r=p['rows'][k]
    prev=p['at']
    ev=[]
    for i in range(1,7):
        f=file(k,i)
        if not f.exists():
            need(not any(file(k,j).exists() for j in range(i+1,7)),'Gap')
            break
        v=get(f)
        need(v['at']>=prev and v==dict(at=v['at'],**record(p,r,ev,v['op'],v['text'])),'Ledger')
        ev.append(v)
        prev=v['at']
    return ev

def mask():
    p=plan()
    keys={}
    texts={}
    files={}
    codes=iter(map(str,SystemRandom().sample(range(100000,999999),len(p['rows']))))
    for k,r in p['rows'].items():
        ev=replay(p,k)
        need(screen(p,r,ev)=='DONE','Incomplete '+k)
        files[k]=[sha(file(k,i+1)) for i in range(len(ev))]
        code=next(codes)
        keys[code]=k
        texts[code]=dict(before=[v['memo'] for v in ev[:-1]],last=ev[-1]['memo'])
    save(OUT/'index.json',dict(at=time_ns(),files=files,plan=sha(OUT/'plan.json'),keys=keys))
    save(OUT/'mask.json',dict(sorted(texts.items())))

def mark(labels):
    f=OUT/'mask.json'
    need(set(labels)==set(get(f)) and set(labels.values())<=set('IETU'),'Labels')
    save(OUT/'labels.json',dict(at=time_ns(),mask=sha(f),index=sha(OUT/'index.json'),tags=labels))
