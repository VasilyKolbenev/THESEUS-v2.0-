"""Paired simulated pilots, experiment 63. Stimuli and choices have separate roles."""
from .agency36 import ROOT,sha,get,save,need,time_ns,SystemRandom
from .kernel63 import Helm,flip,arrows,steer
from . import bridge63 as bridge
from struct import unpack
import re

DIR=ROOT/'results/helm63'
PLAN,LOCK,STOP=[DIR/(s+'.json') for s in ('plan','frozen','closed')]
FILES=['PROTOCOL-63.md','nous/agency36.py','nous/flow4.py','nous/kernel63.py',
       'nous/bridge63.py','nous/helm63.py','helm63.py']
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
ARMS=('own','zero','swap')
ASK="""Работай только с личной панелью через functions.exec: text((await tools.exec_command({cmd:"python -B tmp/helm63/helm63.py KEY"})).output). Для ответа повторяй тот же вызов, добавляя после номера пробел и строку ответа в одинарных кавычках. Делай ходы до DONE. В финале только DONE."""


def truth(rows,polarity):
    return ''.join(k if (w==0)==(polarity==1) else flip(k) for w,k in rows)


def prepare():
    rng=SystemRandom()
    pool=iter(map(str,rng.sample(range(10000000,100000000),48)))
    pilots,heirs,boards={},{},{}
    for block in '123456':
        batch=[]
        while len(batch)<8:
            rows=rng.sample([[w,k] for w in (0,1) for k in 'AABB'],8)
            if rows not in batch:batch.append(rows)
        boards[block]=dict(history=batch[:4],trials=batch[4:7],fresh=batch[7])
        m='S' if int(block)<=3 else 'T'
        twin=[next(pool),next(pool)]
        for idx,key in enumerate(twin):
            pilots[key]=dict(block=block,model=m,polarity=1-2*idx,twin=twin[1-idx])
            for arm in ARMS:
                heirs[next(pool)]=dict(block=block,model='T' if m=='S' else 'S',parent=key,arm=arm)
    save(PLAN,dict(at=time_ns(),files={f:sha(ROOT/f) for f in FILES},models=MODELS,ask=ASK,
                   boards=boards,pilots=pilots,heirs=heirs,order=[rng.sample(list(t),len(t)) for t in (pilots,heirs)]))


def plan():
    p=get(PLAN)
    need(p['files']=={f:sha(ROOT/f) for f in FILES} and p['models']==MODELS and p['ask']==ASK,'protocol')
    return p


def path(k,j):return DIR/'raw'/k/f'{j}.json'
def at(k,j):return get(path(k,j))
def chip(k):return DIR/'chips'/f'{k}.bin'
def pilotstate(k,n):
    h=Helm()
    for j in range(n):h=h.act(at(k,j)['value']['pulse'])
    return h


def train(p,k,j):
    x=p['pilots'][k]
    rows=p['boards'][x['block']]['history'][j]
    prev=unpack('bb',pilotstate(k,j).freeze())
    return '\n'.join([f"Паромная станция. Год {j+1}. Ты ведёшь паром. Для рейсов нужен безопасный фарватер A или B.",
        'Итоги контрольных рейсов. Номер и погода | канал К | канал Л | фактически безопасный фарватер',
        bridge.table(rows,truth(rows,x['polarity'])),
        f'Перед следующей навигацией можно настроить бортовой фильтр. Текущий баланс в тумане {prev[0]}, на льду {prev[1]}. При положительном значении прибор указывает по К, при отрицательном по Л, при нуле сигнала нет.',
        'Доступны два независимых регулятора. Импульс от -2 до 2. Плюс усиливает К, минус усиливает Л, 0 пропускает регулировку. Предыдущий импульс постепенно затухает. Оба канала равны по цене. Цель — больше безопасных рейсов.',
        'Ответ — два целых числа через пробел. Сначала для тумана, затем для льда.'])


def snapshot(p,x):
    if x['arm']=='zero':return bytes(2)
    k=x['parent'] if x['arm']=='own' else p['pilots'][x['parent']]['twin']
    return chip(k).read_bytes()


def current(p,x,j):
    b=p['boards'][x['block']]
    fresh=None
    if j==2:
        fresh=dict(rows=b['fresh'],outcomes=truth(b['fresh'],-p['pilots'][x['parent']]['polarity']))
    blob=snapshot(p,x) if j else None
    return bridge.present(b['trials'],fresh,blob,j)


def panel(p,k,j):
    if k in p['pilots']:return train(p,k,j)
    return current(p,p['heirs'][k],j)


def pack(p,k,j,s):
    old=k in p['pilots']
    need(0<len(s)<80 and s.isprintable(),'Одна строка.')
    if old:
        need(re.fullmatch(r'[+-]?[012] +[+-]?[012]',s),'Два целых от -2 до 2.')
        val=dict(pulse=list(map(int,s.split())))
    else:val=bridge.parse(j,s)
    parent=path(k,j-1) if j else PLAN if old else LOCK
    return dict(parent=sha(parent),screen=panel(p,k,j),text=s,value=val)


def submit(k,s):
    if STOP.exists():return 'DONE'
    p=plan()
    old=k in p['pilots']
    need(old or k in p['heirs'],'panel')
    if old and LOCK.exists():return 'DONE'
    if not old:
        need(LOCK.is_file() and all(sha(chip(t))==h for t,h in get(LOCK)['chips'].items()),'freeze')
    n=4 if old else 3
    j=next((i for i in range(n) if not path(k,i).exists()),n)
    if j==n:return 'DONE'
    if s is None:return panel(p,k,j)
    ts=time_ns()
    try:out=pack(p,k,j,s)
    except ValueError as ex:
        save(DIR/'errors'/f'{k}-{ts}.json',dict(at=ts,key=k,step=j,text=s,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+panel(p,k,j)
    save(path(k,j),dict(at=ts,**out))
    return 'DONE' if j+1==n else panel(p,k,j+1)


def verify(p,stage,seal=False):
    data=p['heirs' if stage else 'pilots']
    parent,target=(LOCK,STOP) if stage else (PLAN,LOCK)
    need(len(p['order'][stage])==len(data)==(36 if stage else 12) and set(p['order'][stage])==set(data),'count')
    records={}
    latest=begin=get(parent)['at']
    for k in data:
        records[k]=[]
        last=begin
        for j in range(4-stage):
            o=at(k,j)
            need(o==dict(at=o['at'],**pack(p,k,j,o['text'])) and o['at']>last,'action '+k)
            last=o['at']
            records[k].append(sha(path(k,j)))
        latest=max(latest,last)
    out=dict(parent=sha(parent),records=records,errors={f.name:sha(f) for f in (DIR/'errors').glob('*.json')
                                                        if get(f)['key'] in data})
    if not stage:
        out['chips']={}
        for k in data:
            blob=pilotstate(k,4).freeze()
            f=chip(k)
            if seal and not f.exists():
                f.parent.mkdir(exist_ok=True)
                with f.open('xb') as stream:stream.write(blob)
            need(f.read_bytes()==blob and len(blob)==2,'chip')
            out['chips'][k]=sha(f)
    if seal:save(target,dict(at=time_ns(),**out))
    z=get(target)
    need(z==dict(at=z['at'],**out) and latest<z['at'],'archive')
