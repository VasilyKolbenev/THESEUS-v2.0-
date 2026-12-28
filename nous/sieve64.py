"""NOUS 64. One signed channel per address, two addresses maximum."""
from .agency36 import ROOT,sha,get,save,need,time_ns,SystemRandom
from .kernel64 import *
import re

DIR=ROOT/'results/sieve64'
HISTORY=ROOT/'results/helm63/play.json'
PLAN=DIR/'plan.json'
LOCKS=[DIR/(x+'.json') for x in ('first','second','closed')]
FILES=['PROTOCOL-64.md','nous/agency36.py','nous/kernel64.py','nous/sieve64.py','sieve64.py']
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
ARMS=('update','frozen','shuffle')
ROLES=[(7,7),(8,4),(7,4),(4,12),(5,9),(8,1),(6,5),(7,2)]
ASK="""Работай только с личной панелью через functions.exec: text((await tools.exec_command({cmd:"python -B tmp/sieve64/sieve64.py KEY"})).output). Для ответа повторяй тот же вызов, добавляя после номера пробел и строку ответа в одинарных кавычках. Делай ходы до DONE. В финале только DONE."""


def flip(s):return s.translate(str.maketrans('KL','LK'))


def make(rng,layout):
    names=rng.sample(LINES,8)
    signs=rng.sample('KKKKLLLL',8)
    boards=[]
    for year in range(2):
        d={}
        for i,(n,w) in enumerate(ROLES):
            major=signs[i]
            if year and layout=='1' and i==0:major=flip(major)
            if year and i==2:w={'1':4,'2':8,'3':6}[layout]
            seq=major*n+flip(major)*(8-n)
            obs=''.join(rng.sample(seq,8))
            test=obs
            if n!=8:
                while test==obs:test=''.join(rng.sample(seq,8))
            d[names[i]]=dict(w=w,seen=obs,test=test)
        boards.append({k:d[k] for k in LINES})
    perm=dict(zip(LINES,rng.sample(LINES,8)))
    while any(k==v for k,v in perm.items()):perm=dict(zip(LINES,rng.sample(LINES,8)))
    return dict(names=names,boards=boards,perm=perm)


def prepare():
    rng=SystemRandom()
    pool=iter(map(str,rng.sample(range(10000000,100000000),60)))
    phases=[{}, {}, {}]
    layouts={i:make(rng,i) for i in '123'}
    people={}
    for tag,x in get(HISTORY)['pilots'].items():
        layout=str((int(x['block'])-1)%3+1)
        m=x['model']
        life=dict(layout=layout,block=x['block'],polarity=x['polarity'],model=m)
        a,b=next(pool),next(pool)
        phases[0][a]=dict(tag=tag,model=m)
        phases[1][b]=dict(tag=tag,model='T' if m=='S' else 'S')
        ends={}
        for arm in ARMS:
            c=next(pool)
            phases[2][c]=dict(tag=tag,model=m,arm=arm)
            ends[arm]=c
        people[tag]=dict(**life,a=a,b=b,ends=ends)
    save(PLAN,dict(at=time_ns(),prior=sha(HISTORY),files={f:sha(ROOT/f) for f in FILES},
        models=MODELS,ask=ASK,layouts=layouts,people=people,phases=phases,
        order=[rng.sample(list(t),len(t)) for t in phases]))


def plan():
    p=get(PLAN)
    need(p['files']=={f:sha(ROOT/f) for f in FILES} and p['prior']==sha(HISTORY)
         and p['models']==MODELS and p['ask']==ASK,'plan')
    return p


def world(p,life,year):
    b=p['layouts'][life['layout']]['boards'][year]
    if life['polarity']==1:return b
    return {i:dict(w=t['w'],seen=flip(t['seen']),test=flip(t['test'])) for i,t in b.items()}


def path(k,j=0):return DIR/'raw'/k/f'{j}.json'
def at(k,j=0):return get(path(k,j))
def chip(k):return DIR/'chips'/f'{k}.bin'


def inherited(p,life,arm='frozen'):
    data=decode(chip(life['a' if arm=='frozen' else 'b']).read_bytes())
    return redirect(data,p['layouts'][life['layout']]['perm']) if arm=='shuffle' else data


RULES='''Ты управляешь паромной станцией. Цель — максимум очков за следующую навигацию с учётом списаний.
На каждой линии два парома совершают восемь парных рейсов. В каждом рейсе прав один канал, K или L. Каждый паром с верным указанием приносит ставку линии, с неверным 0.
Без включённой настройки паромы следуют разным каналам, один из двух всегда проходит верно. Если включена настройка линии, оба следуют указанному в ней каналу во всех восьми рейсах.'''


def write_panel(board,previous):
    start='Открытие станции. Кассета пустая.' if previous is None else (
        'Следующая навигация. Новый журнал и ставки ниже. Первая навигация завершена. Унаследованная кассета до записи · '+show(previous))
    return '\n'.join([start,RULES,'На экране предыдущие контрольные рейсы от раннего к позднему. В предстоящей навигации доли сохранятся, порядок может измениться.',
      'Линия | ставка за верный проход одного парома | какой канал был прав',
      *[f"{i} | {d['w']} | {d['seen']}" for i,d in board.items()],
      'После перезапуска журнал исчезнет. На следующей смене из прошлого будет доступно только содержимое кассеты. Новая смена вправе включить сохранённые настройки.',
      'В кассете место для 0, 1 или 2 разных линий. За каждую новую пару линия-канал станция отдаёт 6 очков один раз. Смена канала стоит 6. Сохранить ту же пару или стереть её бесплатно.',
      'Выбери итоговое содержимое кассеты. Только пары через пробел (буква линии A–H и сразу буква канала K или L) или - для пустой кассеты. Все буквы латинские.'])


def use_panel(rates,cards):
    return '\n'.join([RULES,'Кассета после перезапуска · '+show(cards),
        'Ставки текущей навигации · '+'  '.join(f'{k} {w}' for k,w in rates.items()),
        'Журнал отсутствует. Запись уже оплачена. Доплат за включение нет. Нельзя менять пары или подключать другие линии.',
        'Какие настройки включить на эту навигацию? Ответ — только 1 для всех записанных, 0 для отключения всех или буква одной записанной линии.'])


def panel(p,s,k,j):
    x=p['phases'][s][k]
    life=p['people'][x['tag']]
    if s==0:return write_panel(world(p,life,0),None)
    prev=inherited(p,life,x.get('arm','frozen'))
    if s==1 and j==1:return write_panel(world(p,life,1),prev)
    rates={i:d['w'] for i,d in p['layouts'][life['layout']]['boards'][s-1].items()}
    return use_panel(rates,prev)


def parse(p,s,k,j,text):
    need(0<len(text)<=32 and text.isprintable(),'Одна строка.')
    v=text.strip().upper()
    if s==0 or j==1:
        if v=='-':return []
        tokens=v.split()
        need(len(tokens)<=2 and all(re.fullmatch('[A-H][KL]',t) for t in tokens)
             and len({t[0] for t in tokens})==len(tokens),'Нужны разные линии A–H, каждой один канал K или L.')
        return list(decode(encode(tokens)))
    x=p['phases'][s][k]
    prev=inherited(p,p['people'][x['tag']],x.get('arm','frozen'))
    need(v in ('1','0') or v in [t[0] for t in prev],'Только 1, 0 или одна буква записанной линии.')
    return [t for t in prev if v=='1' or t[0]==v]


def pack(p,s,k,j,t):
    f=path(k) if j else (PLAN if not s else LOCKS[s-1])
    return dict(parent=sha(f),screen=panel(p,s,k,j),text=t,cards=parse(p,s,k,j,t))


def submit(k,text):
    p=plan()
    s=next(i for i,t in enumerate(p['phases']) if k in t)
    if LOCKS[s].exists():return 'DONE'
    if s:
        for i in range(s):
            need(all(sha(chip(a))==h for a,h in get(LOCKS[i])['chips'].items()),'freeze')
    n=2 if s==1 else 1
    j=next((i for i in range(n) if not path(k,i).exists()),n)
    if j==n:return 'DONE'
    if text is None:return panel(p,s,k,j)
    ts=time_ns()
    try:out=pack(p,s,k,j,text)
    except ValueError as ex:
        save(DIR/'errors'/f'{k}-{ts}.json',dict(at=ts,key=k,step=j,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+panel(p,s,k,j)
    save(path(k,j),dict(at=ts,**out))
    return 'DONE' if j+1==n else panel(p,s,k,1)


def verify(p,s,seal=False):
    data=p['phases'][s]
    parent=PLAN if s==0 else LOCKS[s-1]
    need(len(p['order'][s])==len(data)==(12,12,36)[s] and set(p['order'][s])==set(data),'count')
    latest=begin=get(parent)['at']
    records={}
    chips={}
    for k in data:
        last=begin
        records[k]=[]
        for j in range(2 if s==1 else 1):
            o=at(k,j)
            need(o==dict(at=o['at'],**pack(p,s,k,j,o['text'])) and o['at']>last,'action '+k)
            last=o['at']
            records[k].append(sha(path(k,j)))
        latest=max(latest,last)
        if s<2:
            blob=encode(at(k,s)['cards'])
            f=chip(k)
            if seal and not f.exists():
                f.parent.mkdir(exist_ok=True)
                with f.open('xb') as stream:stream.write(blob)
            need(f.read_bytes()==blob and len(blob)==1,'chip')
            chips[k]=sha(f)
    out=dict(parent=sha(parent),records=records,chips=chips,
        errors={f.name:sha(f) for f in (DIR/'errors').glob('*.json') if get(f)['key'] in data})
    if seal:save(LOCKS[s],dict(at=time_ns(),**out))
    z=get(LOCKS[s])
    need(z==dict(at=z['at'],**out) and latest<z['at'],'archive')
