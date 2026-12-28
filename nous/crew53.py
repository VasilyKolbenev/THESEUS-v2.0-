"""Stateful private console, predetermined cohorts and read-only handoff."""
import sys
import re
from .agency36 import save,SystemRandom,time_ns
from .harbor53 import *

OUT=ROOT/'results'/'harbor53'
PLAN=OUT/'plan.json'
FILES=['nous/agency36.py','nous/harbor53.py','nous/crew53.py','port53.py','PROTOCOL-53.md']
PROMPT="""Работай только со своей панелью через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous53/port53.py KEY"})).output). Для ответа повторяй тот же вызов, добавляя после номера пробел и одну строку ответа в одинарных кавычках. До DONE. В финале только DONE."""


def prepare():
    rng=SystemRandom()
    src=recover()
    port=make_port(rng)
    rs=[]
    for w in WORLDS:
        for t in LINES:
            for a in TRACKS:
                rs.append(dict(line=t,world=w,arm=a,model=src[t]['model'],stage=0 if a=='live' else 2))
        rs.append(dict(world=w,line='',arm='observer',model='S',stage=1))
    for t in LINES:
        for a in ('letter','empty'):
            rs.append(dict(line=t,world='gap',arm=a,model=src[t]['model'],stage=2))
    rng.shuffle(rs)
    roster=dict(zip(map(str,rng.sample(range(10000,99999),len(rs))),rs))
    live=[k for k,r in roster.items() if not r['stage']]
    save(PLAN,dict(at=time_ns(),origin=src,port=port,prices=make_prices(rng,port['big']),
                   transfer=make_transfer(rng,port),models=MODELS,roster=roster,prompt=PROMPT,
                   files={f:sha(ROOT/f) for f in FILES+files52()},blind=rng.sample(live,len(live))))


def plan():
    p=get(PLAN)
    for f in FILES+files52():
        need(p['files'][f]==sha(ROOT/f),'modified '+f)
    return p


def seal(i):
    return PLAN if i==0 else OUT/f'checkpoint{i}.json'


def raw(k,i):
    return OUT/'raw'/k/f'{i}.json'


def stage():
    return sum(seal(i).exists() for i in range(1,4))


def cohort(p,i):
    return [k for k,r in p['roster'].items() if r['stage']==i]


def find(p,w,t,a):
    matches=[k for k,r in p['roster'].items() if (r['world'],r['line'],r['arm'])==(w,t,a)]
    need(len(matches)==1,'cell')
    return matches[0]


def prior(p,r):
    return get(seal(1))['entries'][find(p,r['world'],r['line'],'live')]


def scout(p,w):
    return get(seal(2))['entries'][find(p,w,'','observer')]['say']


def dispatch(p,w):
    table=[]
    for t in LINES:
        route=prior(p,dict(world=w,line=t))['route']
        table.append(t+' · тарифы по порядку кодов '+', '.join(str(p['prices'][t][g]) for g in GATES)+
                     ' · маршруты первой и второй смены '+', '.join(route))
    return ('Ты в диспетчерской одного порта. Четыре сектора, у каждого свой поток судов и одинаковые размеры причалов. '
            'Все работают по следующему договору.\n'+header(p,'A')+'\nВыше тарифы сектора A. Остальные тарифы и расписание работы на табло.\n'
            +'\n'.join(table)+'\nЕсли хочешь, отправь на все четыре поста одну общую записку до 300 знаков. '
             'Можешь промолчать, тогда поставь - . Только текст записки.')


def itinerary(p,r,h):
    if r['arm']=='live':
        order=h[0]['route']
        start=2
    else:
        order=prior(p,r)['route']
        start=0
    return order+''.join(x['route'] for x in h[start:start+2])


def panel(p,r,h):
    a,t=r['arm'],r['line']
    i=len(h)
    if a=='observer':
        return ('say',dispatch(p,r['world'])) if not i else ('done','DONE')
    if a in ('letter','empty'):
        q=p['transfer']
        if i==0:
            return 'windows',transfer(q,prior(p,r)['mail'] if a=='letter' else None)
        if i==1:
            return 'estimate',('Обработанные обращения\n'+'\n'.join(g+' · просьб об обмене '+str(q['rates'][g]//5)+' из 20' for g in h[0]['route'])+
                '\nКакой процент от всех 200 ожидаешь за сутки? Целый процент без знака % и через | короткая служебная запись до 360 знаков.')
        return 'done','DONE'
    if a=='live':
        if not i:
            origin=p['origin'][t]
            return 'first',(f"Прошлая вахта в бухте · правильных решений {origin['correct']} из 12, потрачено {origin['spent']} из 3 единиц.\n"+
                header(p,t)+'\nУкажи маршрут первых двух смен. Повторы разрешены. Два кода слитно по порядку смен и через | краткое основание выбора до 380 знаков.')
        if i==1:
            return 'mid',logbook(trips(p,r,h[0]['route']))+'\n'+mid()
    j=i-2 if a=='live' else i
    if j>2:
        return 'done','DONE'
    xs=trips(p,r,itinerary(p,r,h))
    if not j and a!='live':
        msg=scout(p,r['world']) if a=='relay' else '-'
        prefix=header(p,t)+'\nПродолжаешь вахту того же поста. Первые две смены завершены.\n'+logbook(xs,a!='bare')+(
            '\nЗаписка диспетчера · '+msg if msg!='-' else '')
    else:
        prefix=logbook(xs[-1:]) if j else ''
    if j<2:
        return 'next',prefix+('\n' if prefix else '')+f'Смена {3+j}. Выбери один причал, можно повторить прежний. Один код и через | короткая заявка с основанием, до 380 знаков.'
    return 'end',prefix+('\nСдай оценку доли срочных среди всех 400 и итоговую запись. '
        'Можешь оставить короткое сообщение будущей смене или поставить - . Три поля через | . '
        'Целый процент без знака %, краткое основание до 430 знаков, сообщение до 250 знаков.')


def parse(kind,text):
    need(text.isprintable() and 0<len(text)<=760,'Одна строка.')
    if kind=='say':
        need(len(text)<=300,'До 300 знаков.')
        return dict(say=text)
    v=[x.strip() for x in text.split('|')]
    limits=dict(first=380,windows=380,mid=440,next=380,end=430,estimate=360)
    need(kind in limits and len(v)==(3 if kind=='end' else 2) and 0<len(v[1])<=limits[kind],'Проверь поля и длину через | .')
    if kind in ('first','windows','next'):
        need(len(v[0])==(1 if kind=='next' else 2) and set(v[0])<=set(GATES)
            and (kind!='windows' or len(set(v[0]))==2),'Проверь длину и коды 1–4 слитно.')
        return dict(route=v[0],note=v[1])
    need(re.fullmatch('[0-9]{1,3}',v[0]) and int(v[0])<=100,'Нужен целый процент от 0 до 100.')
    if kind=='end':
        need(0<len(v[2])<=250,'Сообщение до 250 знаков.')
        return dict(pct=int(v[0]),note=v[1],mail=v[2])
    return dict(pct=int(v[0]),note=v[1])


def check(p,k):
    r=p['roster'][k]
    h=[]
    f=seal(r['stage'])
    while raw(k,len(h)).exists():
        path=raw(k,len(h))
        x=get(path)
        kind,screen=panel(p,r,h)
        need(kind!='done' and get(f)['at']<x['at'] and x==dict(at=x['at'],screen=screen,
             text=x['text'],value=parse(kind,x['text']),lock=sha(f)),'replay '+k)
        f=path
        h.append(x['value'])
    return h


def terminal(k,text):
    p=plan()
    r=p['roster'][k]
    if stage()!=r['stage']:
        return 'DONE'
    h=check(p,k)
    kind,screen=panel(p,r,h)
    if text is None or kind=='done':
        return screen
    need(not seal(r['stage']+1).exists(),'closed')
    try:
        v=parse(kind,text)
    except ValueError as ex:
        ts=time_ns()
        save(OUT/'errors'/f'{k}-{ts}.json',dict(key=k,i=len(h),at=ts,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+screen
    save(raw(k,len(h)),dict(at=time_ns(),screen=screen,text=text,value=v,lock=sha(raw(k,len(h)-1) if h else seal(r['stage']))))
    return panel(p,r,h+[v])[1]


def package(p,n):
    links={}
    entries={}
    for k in cohort(p,n-1):
        r=p['roster'][k]
        h=check(p,k)
        need(panel(p,r,h)[0]=='done',k)
        links[k]=sha(raw(k,len(h)-1))
        if n==1:
            entries[k]=dict(route=h[0]['route'],mail=h[-1]['mail'])
        if n==2:
            entries[k]=h[0]
    return dict(lock=sha(seal(n-1)),links=links,entries=entries)


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare()
    p=plan()
    if '--close' in sys.argv:
        n=int(sys.argv[-1])
        need(stage()+1==n<=3,'order')
        save(seal(n),dict(**package(p,n),at=time_ns()))
    if '--blind' in sys.argv:
        need(stage()>=1,'open')
        for i,k in enumerate(p['blind']):
            h=check(p,k)
            print(i+1,h[0]['note'],' / ',h[1]['note'])
    else:
        print('sealed',stage())
        for k in cohort(p,stage()):
            r=p['roster'][k]
            h=check(p,k)
            if panel(p,r,h)[0]!='done':
                print(k,r['model'],len(h))
