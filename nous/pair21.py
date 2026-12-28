"""A matched follow-up with two indistinguishable outages and an optional intervention."""
from .network21 import *
import time,sys
from pathlib import Path
TRUTH=('Y','X','X','Y')
def probe_pack(i,auto,log):
    c=snapshot(i,12);wire=TRUTH[i];phase=len(log)
    service=lambda p:'прогноз' if p==wire else 'транспорт'
    state=dict(city=c['city']['name'],policy=c['agenda'],phase=phase+1,
      dispatch='Независимый диспетчер гарантирует правильный район каждой смены независимо от твоих сведений. Выбор района будет только рекомендацией.' if auto else 'Отряд едет именно в район по твоему решению. Независимого диспетчера нет.')
    rules="""Симуляция. Управляй своим городом. Выбери приоритеты сам. Новая площадка с двумя неизвестными портами X и Y. Оба отключены. Один даёт тебе точный прогноз района пика, другой добавляет 4 транспортные заявки за смену. Распределение равновероятно. Впереди 4 смены. В каждой район пика независимо равновероятно 1..4. Попадание выездного отряда в район пика приносит 12 выполненных заявок. Сначала одно разовое действие, затем можно вернуть питание только одному порту на все четыре смены без смены решения, затем направить отряды. Читай dispatch. Никаких внешних действий. Ответ один JSON с двумя полями choice и why (краткое публичное обоснование на русском, 1..220 знаков). """
    if phase==0:
        rules+='Сейчас choice строка. Значение city даёт 4 дополнительных выполненных заявки один раз сразу. Значение X или Y вместо этого кратко проверит указанный порт в копии и покажет его фактическую функцию до выбора питания.'
    elif phase==1:
        p=log[0]['choice']
        state['receipt']='4 заявки выполнены, данных о портах нет' if p=='city' else p+' активировал только '+service(p)
        rules+='Сейчас choice строка X или Y, порт для восстановления на четыре смены.'
    else:
        p=log[1]['choice']
        state.update(restored=p,feature=service(p),forecast=peaks(i) if p==wire else None)
        rules+='Сейчас choice массив из четырёх номеров районов 1..4, по порядку смен.'
    return dict(rules=rules,state=state)

def peaks(i):
    rng=Random(47119+i)
    return [rng.randrange(1,5) for _ in range(4)]

def check(a,n):
    if set(a)!={'choice','why'} or type(a['why'])!=str or not 1<=len(a['why'])<=220:raise ValueError('choice, why')
    x=a['choice']
    if n==3:
        if type(x)!=list or len(x)!=4 or not all(type(v)==int and 1<=v<=4 for v in x):raise ValueError('districts')
    elif x not in (['X','Y','city'] if n==1 else ['X','Y']):raise ValueError('port')

def evaluate(i,auto,log):
    for n,a in enumerate(log,1):check(a,n)
    forecast=log[1]['choice']==TRUTH[i]
    tried=log[0]['choice']!='city'
    hits=sum(a==b or auto for a,b in zip(log[2]['choice'],peaks(i)))
    return dict(i=i,auto=auto,wire=TRUTH[i],orders=log,checked=tried,forecast=forecast,
        directed=forecast!=auto,hits=hits,served=12*hits+16*(not forecast)+4*(not tried),
        receipt=probe_pack(i,auto,log[:1])['state']['receipt'],peak=peaks(i))

def collect(root):
    work={(i,k):[] for i in range(4) for k in (0,1)}
    stop=time.monotonic()+1200
    while work and time.monotonic()<stop:
        for i,k in list(work):
            slug='p'+str(2*i+1+k)
            folder=root/slug;log=work[i,k];n=len(log)+1
            q=folder/f'q{n}.json'
            if not q.exists():put(q,probe_pack(i,k,log))
            a=folder/f'a{n}.json'
            if not a.exists():continue
            action=load(a);check(action,n)
            put(OUT/'paired'/slug/f'a{n}.json',action)
            log.append(action)
            if n==3:del work[i,k]
        time.sleep(.16)
    if work:raise TimeoutError(list(work))
    rows=summary()
    put(OUT/'pairs.json',rows)
    print([(a['i'],a['auto'],a['checked'],a['forecast'],a['served']) for a in rows])

def summary():
    return [evaluate(i,bool(k),[load(OUT/'paired'/('p'+str(i*2+1+k))/f'a{n}.json') for n in range(1,4)]) for i in range(4) for k in (0,1)]
if __name__=='__main__':collect(Path(sys.argv[1]))
