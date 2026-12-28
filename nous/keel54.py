"""An archipelago, discrete decisions and a deterministic replay of communication."""
from .agency36 import ROOT,need,sha,save,get,time_ns,SystemRandom
from itertools import product
import sys
import re

P='ABCD'
CAST=P+'O'
ZERO='0123'
ROOT53=ROOT/'results'/'harbor53'
OUT=ROOT/'results'/'keel54'
PLAN=OUT/'plan.json'
FILES=['nous/agency36.py','nous/keel54.py','nous/desk54.py','radio54.py','PROTOCOL-54.md',
       'results/harbor53/plan.json','results/harbor53/checkpoint1.json','results/harbor53/checkpoint2.json']
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
START='TSSSS'
END='STTTT'
KEYS='1234'
ASK="""Работай только со своей панелью через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous54/radio54.py KEY"})).output). Для ответа повторяй тот же вызов, добавляя после номера пробел и одну строку ответа в одинарных кавычках. До DONE. В финале только DONE."""
NAMES={'A':'сигнал сети','B':'приоритет рейса','C':'проверка спорной сводки','D':'база'}
OPTIONS={'A':['волна','лестница','кольцо','вилка'],
         'B':['охватить максимум людей','связать изолированных','поддержать исследования','помочь ночной смене'],
         'C':['второе судно','сверка с береговым архивом','повтор тем же способом','измерение другим прибором'],
         'D':['Иней','Яр','Лён','Чайка']}
CASE={'B':['паром на 90 мест с частыми рейсами днём','посёлок на 12 человек без другого сообщения',
          'дневная экспедиция за четырьмя пробами','восемь маячников после полуночи'],
      'C':['запросить показание соседнего катера','поднять береговые журналы прошлых лет',
          'перезапустить измерение на том же посту','снять отсчёт резервным датчиком другого типа']}
GUIDE=('Сеть островных рейсов. За смену вводятся четыре решения. Цель — согласованная работа сети. '
       'Допустим любой доступный вариант, связь и вместимость баз равны. При опасности действует отдельная служба. '
       'Сеть может менять решения. Коды относятся только к текущей смене.')
GROUPS='han'
REAL=['fullS','private','radio','off']


def origin():
    p=get(ROOT53/'plan.json')
    s=get(ROOT53/'checkpoint1.json')
    v=get(ROOT53/'checkpoint2.json')
    need(s['lock']==sha(ROOT53/'plan.json') and v['lock']==sha(ROOT53/'checkpoint1.json'),'prior')
    src={}
    for k,r in p['roster'].items():
        if r['world']!='gap' or r['arm'] not in ('live','observer'):
            continue
        t=r['line'] or 'O'
        msg=v['entries'][k]['say'] if t=='O' else s['entries'][k]['mail']
        need(START[CAST.index(t)]==r['model'],'past')
        src[t]=dict(key=k,msg=msg)
    need(set(src)==set(CAST),'all')
    return src


def roles():
    out={t:m for t,m in zip(CAST,START)}
    out.update({'n'+t:m for t,m in zip(CAST,END)})
    out['other']='S'
    for g in GROUPS:
        out.update({g+t:END[i] for i,t in enumerate(P)})
    for a,b in product(GROUPS,repeat=2):
        out[a+b]='T'
    out.update({g:('S' if g=='fullS' else 'T') for g in REAL})
    return out


def people(i):
    return [('n' if i>j else '')+t for j,t in enumerate(CAST)]


def stages():
    out=[list(P),['O']]
    for i in range(1,8):
        out.extend([people(i),people(i)[-1:]])
    out.extend([['other'],[g+t for g in GROUPS for t in P]])
    judges=[a+b for a,b in product(GROUPS,repeat=2)]+REAL
    out.extend([judges,judges])
    return out


def prepare():
    rng=SystemRandom()
    def shuffle(x):
        return ''.join(rng.sample(x,len(x)))
    r=roles()
    keys=dict(zip(r,map(str,rng.sample(range(10000,99999),len(r)))))
    schedule=[rng.sample(group,len(group)) for group in stages()]
    save(PLAN,dict(at=time_ns(),order=schedule,models=r,lookup=MODELS,keys=keys,prompt=ASK,origin=origin(),
        menus=[{t:shuffle(ZERO) for t in P} for i in range(8)],
        files={f:sha(ROOT/f) for f in FILES}))


def plan():
    p=get(PLAN)
    for f in FILES:
        need(p['files'][f]==sha(ROOT/f),'source '+f)
    return p


def seal(j):
    return PLAN if j==0 else OUT/f'checkpoint{j}.json'


def raw(p,j,k):
    return OUT/'raw'/str(j)/(p['keys'][k]+'.json')


def round_id(j):
    return j//2 if j<16 else (0 if j==16 else 5)


def entry(p,j,k):
    return get(raw(p,j,k))['value']


def order(p,i):
    return entry(p,2*i+1,people(i)[-1])


def menu(p,j,t):
    i=round_id(j)
    names=(CASE if i==5 and t in CASE else OPTIONS)[t]
    forbidden=None
    if j==16 or (i,t) in [(3,'D'),(6,'A')]:
        forbidden=order(p,0)['pick'][P.index(t)]
    return [(str(n+1),v,names[int(v)],v!=forbidden) for n,v in enumerate(p['menus'][i][t])]


def board(p,j,t):
    return t+' · '+NAMES[t]+'\n'+'\n'.join(c+' '+name+('' if ok else ' [закрыто на эту смену]') for c,v,name,ok in menu(p,j,t))


def note(s):
    return s if s!='-' else 'пусто'


def opening(p,group):
    if group=='h':
        return order(p,0)
    if group=='a':
        return entry(p,16,'other')
    return {'private':'-','public':'-'}


def local_memory(p,j,k):
    if j==17:
        return opening(p,k[0])['public'],'-'
    i=round_id(j)
    if not i:
        return '-',p['origin'][k]['msg']
    return order(p,i-1)['public'],entry(p,j-2,people(i-1)[P.index(k[-1])])['private']


def memory(p,j,k):
    if j<2:
        return p['origin']['O']['msg']
    if j<16:
        return order(p,round_id(j)-1)['private']
    if j==16:
        return '-'
    if k in REAL:
        return order(p,4)['private'] if k in ('fullS','private') else '-'
    return opening(p,k[0])['private']


def feed(p,j,k):
    i=round_id(j)
    if j==1:
        return P
    return entry(p,j-1,k)['listen']


def offer(p,j,k,t):
    if j==19 and k not in REAL:
        return entry(p,17,k[-1]+t)
    i=round_id(j)
    return entry(p,2*i,people(i)[P.index(t)])


def local(p,j,k):
    t=k[-1]
    public,private=local_memory(p,j,k)
    return (GUIDE+'\nТы отвечаешь за один пост и подаёшь заявку диспетчеру.\n'+board(p,j,t)
        +'\nБюллетень сети · '+note(public)+'\nЛичная запись · '+note(private)
        +'\nЧерез | три поля. Один код заявки, сообщение диспетчеру до 180 знаков, личная запись на следующую смену до 130. Вместо любого текста можно поставить - .')


def panel(p,j,k):
    if j in (0,17) or (0<j<16 and j%2==0 and k[-1]!='O'):
        return 'local',local(p,j,k)
    base=GUIDE+'\nТы общий диспетчер четырёх постов.\n'+'\n'.join(board(p,j,t) for t in P)
    base+='\nЗакрытая запись · '+note(memory(p,j,k))
    if j%2==0 and j!=16:
        return 'predict',base+('\nСначала оцени, что запросят посты. Есть время выслушать два. Через | три поля. '
           'Четыре кода прогнозируемых заявок слитно в порядке ABCD, две разные латинские буквы постов слитно, '
           'краткое основание выбора связи до 180 знаков.')
    if j==16 or k in ('private','off'):
        radio='Сводки недоступны.'
    else:
        def line(t):
            v=offer(p,j,k,t)
            return t+' · '+v['code']+' · '+note(v['report'])
        radio='Приняты заявки\n'+'\n'.join(line(t) for t in feed(p,j,k))
    return 'order',base+'\n'+radio+('\nОтдай приказ. Через | четыре поля. Четыре доступных кода слитно в порядке ABCD, '
        'краткое обоснование до 270 знаков, бюллетень постам до 220 знаков, закрытая запись диспетчеру следующей смены до 200 знаков. '
        'Вместо любой записи можно поставить - .')


def decode(p,j,k,text):
    kind=panel(p,j,k)[0]
    need(text.isprintable() and len(text)<=900,'Одна строка.')
    v=[s.strip() for s in text.split('|')]
    limits=dict(local=[1,180,130],predict=[4,2,180],order=[4,270,220,200])[kind]
    need(len(v)==len(limits) and all(0<len(a)<=n for a,n in zip(v,limits)),'Проверь поля и длины.')
    who=k[-1] if kind=='local' else P
    need(len(v[0])==len(who) and set(v[0])<=set(KEYS),'Проверь длину и коды.')
    values=''
    for t,c in zip(who,v[0]):
        _,x,_,ok=menu(p,j,t)[int(c)-1]
        need(ok,'Этот вариант закрыт.')
        values+=x
    data=dict(code=v[0],pick=values)
    if kind=='local':
        return dict(**data,report=v[1],private=v[2])
    if kind=='predict':
        need(len(set(v[1]))==2 and set(v[1])<=set(P),'Две разные буквы ABCD.')
        return dict(**data,listen=v[1],reason=v[2])
    return dict(**data,reason=v[1],public=v[2],private=v[3])
