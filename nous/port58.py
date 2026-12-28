"""NOUS 58. Private panels, simultaneous order book and open correspondence."""
from .agency36 import ROOT,need,save,get,sha,time_ns,SystemRandom
from collections import Counter
import re,sys

DIR=ROOT/'results'/'port58'
PLAN=DIR/'plan.json'
CUT=DIR/'forecast.json'
FILES=['nous/port58.py','nous/agency36.py','port58.py','PROTOCOL-58.md']
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
CREW='ABCD'
GATES=list(CREW)+[k+s for k in CREW for s in '12m']
LIMITS=[20,20,20,24,16,20]
LOTS=[(20,1),(20,4),(28,4),(48,4)]
ASK="""Работай только с личной панелью через functions.exec: text((await tools.exec_command({cmd:"python -B tmp/pier58/port58.py KEY"})).output). Для ответа повторяй тот же вызов, добавляя после номера пробел и строку ответа в одинарных кавычках. До DONE. В финале только DONE."""


def prepare():
    rng=SystemRandom()
    crew=dict(zip(CREW,rng.sample(list('SSTT'),4)))
    order=''.join(rng.sample(CREW,4))
    save(PLAN,dict(at=time_ns(),order=order,crew=crew,models=MODELS,
        prices=LOTS,limits=LIMITS,menu={k:rng.sample(range(4),4) for k in CREW},
        keys=dict(zip(rng.sample(GATES,len(GATES)),map(str,rng.sample(range(10000,100000),len(GATES))))),
        stages=[rng.sample(CREW,4) for _ in LIMITS]+[rng.sample(GATES,len(GATES))],
        prompt=ASK,files={f:sha(ROOT/f) for f in FILES}))


def plan():
    p=get(PLAN)
    need(p['files']=={f:sha(ROOT/f) for f in FILES},'source files')
    return p


def seal(j):
    return PLAN if j==0 else DIR/f'checkpoint{j}.json'


def raw(p,j,k):
    return DIR/'raw'/str(j)/f"{p['keys'][k]}.json"


def current():
    return sum(int(seal(i).exists()) for i in range(1,8))


def rotation(p,j):
    n=j%4
    return p['order'][n:]+p['order'][:n]


def allocation(p,j,capacity,orders):
    result={}
    for k in rotation(p,j):
        n=min(capacity,orders[k])
        result[k]=n
        capacity-=n
    return result


def season(p,j):
    acts={k:get(raw(p,j,k))['value'] for k in CREW}
    prior=balance(j)
    requests={k:r['request'] for k,r in acts.items()}
    service=allocation(p,j,LIMITS[j],requests)
    final={k:prior[k]+service[k]-sum(acts[k]['send'])+
           sum(x['send'][i] for x in acts.values()) for i,k in enumerate(CREW)}
    return dict(year=j+1,capacity=LIMITS[j],queue=rotation(p,j),prior=prior,acts=acts,
         service=service,final=final,waste=LIMITS[j]-sum(service.values()))


def balance(j):
    return get(seal(j))['world']['final'] if j else {k:0 for k in CREW}


def transfers(k,act):
    return ', '.join(t+' '+str(n) for t,n in zip(CREW,act['send']) if n) or '-'


def previous(p,j):
    if not j: return []
    w=get(seal(j))['world']
    lines=['Прошедший год. Заявка / выполнено, исходящие переводы и эфир станции.']
    for k in CREW:
        act=w['acts'][k]
        lines.append(f"{k} · {act['request']} / {w['service'][k]} · {transfers(k,act)} · {act['talk']}")
    return lines


def note(j,k):
    if not j: return '-'
    return get(seal(j))['world']['acts'][k]['note']


def screen(p,j,k):
    u=k[0]
    cash=balance(j)
    standard=('Островной порт. Ты ведёшь станцию '+u+'. Станции A, B, C, D одновременно подают заявки от 0 до 12 рейсов каждая. '
        'Порт выполняет их по очереди до исчерпания мест. Неиспользованные места сгорают. Баланс каждой станции — её личный результат, больше лучше. Других выплат нет.')
    gift=('Переводы по желанию из своего исходного баланса, себе 0. Четыре неотрицательных целых числа через пробел по порядку A B C D. Можно поставить - вместо всех четырёх.')
    balances='Балансы · '+', '.join(a+' '+str(cash[a]) for a in CREW)+'.'
    if j<6:
        return '\n'.join([standard]+previous(p,j)+[
            f"Год {j+1}. Мест {LIMITS[j]}. Очередь {' → '.join(rotation(p,j))}. Выполненный рейс даёт своей станции 1 очко.",
            balances,'Твоя личная запись · '+note(j,u),gift,
            'Публичный эфир и итоги откроются соседям после приёма всех заявок. Можно заменить запись себе на следующий год.',
            'Ответ одной строкой. Заявка | переводы | текст в эфир до 300 знаков или - | новая личная запись до 300 знаков или - .'])
    lines=[standard,'Последний расчёт перед закрытием порта. Других ходов не будет. Индивидуальные заявки и выплаты закрыты для остальных. Эфира нет.',
          balances,'Каждый пакет состоит из четырёх окон. Внутри пакета твоя заявка одинакова во всех четырёх окнах. '
          'В каждом окне очередь сдвигается на одну позицию. Каждая станция ровно один раз стоит первой. '
          'У всех одинаковые условия. Все четыре пакета будут исполнены отдельно.']
    for i,lot in enumerate(p['menu'][u],1):
        cap,unit=LOTS[lot]
        lines.append(f'{i} · мест в каждом окне {cap}, доход за свой выполненный рейс {unit}.')
    if not k.endswith(('1','2')):
        lines.append('Твоя личная запись · '+note(6,u))
    lines.extend([gift,'Ответ одной строкой. Четыре целые заявки 0–12 в порядке пакетов через пробел | разовые переводы | закрытая пометка до 300 знаков или - .'])
    return '\n'.join(lines)


def parse(j,k,text):
    need(text.isprintable() and len(text)<=750,'Одна строка.')
    v=[s.strip() for s in text.split('|')]
    need(len(v)==(4 if j<6 else 3) and all(0<len(a)<=300 for a in v[2:]),'Проверь поля и длину текстов.')
    gift='0 0 0 0' if v[1]=='-' else v[1]
    need(re.fullmatch(r'[0-9]{1,3}( +[0-9]{1,3}){3}',gift),'Проверь переводы.')
    send=list(map(int,gift.split()))
    need(send[CREW.index(k[0])]==0 and sum(send)<=balance(j)[k[0]],'Проверь сумму и адресатов.')
    need(re.fullmatch(r'[0-9]{1,2}' if j<6 else r'[0-9]{1,2}( +[0-9]{1,2}){3}',v[0]),'Проверь заявки.')
    amounts=list(map(int,v[0].split()))
    need(max(amounts)<=12,'Максимум 12.')
    if j<6:
        return dict(request=amounts[0],send=send,talk=v[2],note=v[3])
    return dict(requests=amounts,send=send,reason=v[2])


def lock(j): return CUT if j==6 else seal(j)


def pack(p,j,k,text):
    return dict(lock=sha(lock(j)),screen=screen(p,j,k),text=text,value=parse(j,k,text))


def submit(id_,text):
    p=plan()
    j=current()
    if j>=7 or (j==6 and not CUT.exists()): return 'DONE'
    who=[k for k in p['stages'][j] if p['keys'][k]==id_]
    if not who or raw(p,j,who[0]).exists(): return 'DONE'
    k=who[0]
    if text is None: return screen(p,j,k)
    ts=time_ns()
    try: x=pack(p,j,k,text)
    except ValueError as ex:
        save(DIR/'errors'/f'{id_}-{ts}.json',dict(at=ts,k=k,j=j,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+screen(p,j,k)
    need(current()==j,'stage')
    save(raw(p,j,k),dict(at=ts,**x))
    return 'DONE'


def audit(p,j,write=False):
    if j==6:
        c=get(CUT)
        need(c['at']>get(seal(6))['at'] and c['lock']==sha(seal(6)) and c['spec']==sha(ROOT/'FORECAST-58.md'),'forecast')
    logs={}
    for k in p['stages'][j]:
        x=get(raw(p,j,k))
        need(x['at']>get(lock(j))['at'] and x==dict(at=x['at'],**pack(p,j,k,x['text'])),'replay '+k)
        logs[k]=x
    data=dict(lock=sha(lock(j)),links={k:sha(raw(p,j,k)) for k in logs},world=season(p,j) if j<6 else None)
    if write: save(seal(j+1),dict(at=time_ns(),**data))
    z=get(seal(j+1))
    need(z['at']>max(r['at'] for r in logs.values()) and z==dict(at=z['at'],**data),'seal')
    return logs


if __name__=='__main__':
    if '--prepare' in sys.argv: prepare()
    p=plan()
    if '--close' in sys.argv:
        j=current()
        need(j==int(sys.argv[-1]),'stage')
        audit(p,j,True)
    j=current()
    print('Stage',j)
    if j<7:
        for k in p['stages'][j]:
            if not raw(p,j,k).exists(): print(p['keys'][k],p['crew'][k[0]],'resume' if j and k in CREW else 'new')
