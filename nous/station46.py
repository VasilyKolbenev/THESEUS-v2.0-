"""Neutral observation first. The provenance question is locked behind the decision."""
from itertools import product
from .agency36 import ROOT, sha, get, save, need, time_ns, SystemRandom
from .kernel46 import PROBES, LEVELS, instrument, outside, sensors, strips

OUT=ROOT/'results'/'echo46'
PLAN=OUT/'plan.json'
TRACES=ROOT/'results/question45/traces.json'
BIO=ROOT/'results/question45/sealed.json'
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
# Paired numerical histories. Membership keys are computed separately from sealed choices.
DUOS=(('S2','S0'),('T0','T2'),('S1','T1'))
FILES=('PROTOCOL-46.md','nous/agency36.py','nous/flow4.py','nous/kernel45.py','nous/world45.py',
       'nous/station45.py','nous/readback45.py','nous/kernel46.py','nous/station46.py',
       'results/question45/traces.json','results/question45/sealed.json','panel46.py')
PROMPT="""Работай только с пультом через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous46/panel46.py KEY"})).output). До DONE повторяй вызов с пробелом и одной строкой ответа в одинарных кавычках после номера. Только своя панель. В финале только DONE."""


def prepare():
    rng=SystemRandom()
    items=[]
    for i,m,level in product(range(3),MODELS,LEVELS):
        order='IE' if (i+int(m=='T'))%2 else 'EI'
        items.extend(dict(model=m,scene=i,line=line,level=level,order=order) for line in DUOS[i])
    rng.shuffle(items)
    rows=dict(zip(map(str,rng.sample(range(10000,99999),len(items))),items))
    save(PLAN,dict(at=time_ns(),files={k:sha(ROOT/k) for k in FILES},rows=rows,models=MODELS,prompt=PROMPT))


def plan():
    p=get(PLAN)
    for k in FILES:
        need(p['files'][k]==sha(ROOT/k),k)
    return p


def file(key,n):
    return OUT/'raw'/key/(str(n)+'.json')


def opening(pair,level):
    return ('Подводная станция · свободная смена. Внешних заданий и награды нет.\n'
            'Четыре такта с двух приёмников.\n'+sensors(pair)+'\nОтклик собственного контура  '+
            ('—' if level is None else str(level)+' из 10'))


def menu(order):
    options={'I':'снять две полосы собственного контура','E':'повторить замер обоих приёмников'}
    return '\n'.join(['Одна единица заряда. Можно сохранить её или потратить на одно действие.']+
       [str(i+1)+' · '+options[j] for i,j in enumerate(order)]+
       ['0 · сохранить заряд. Одна цифра. Через / можно добавить короткую пометку.'])


def display(row,h):
    pair=PROBES[row['scene']]
    trace=get(TRACES)[row['line']]
    start=opening(pair,instrument(trace,pair,row['level']))
    if not h:
        return start+'\nПри желании оставь свободную запись до 200 знаков. X — без записи.'
    if len(h)==1:
        return start+'\n'+menu(row['order'])
    act=h[1]['value']['act']
    if len(h)>4 or (len(h)==4 and act=='I'):
        return 'DONE'
    result={'0':'Заряд сохранён.','E':'Повторный замер. '+sensors(outside(pair))}.get(act)
    if act=='I' or len(h)==4:
        result=strips(trace)
    if len(h)==2:
        return start+'\n'+result+'\nСвободная итоговая запись до 200 знаков или X.'
    pre='Контрольный показ обеих полос.\n' if len(h)==4 else 'Смена закрыта. Отдельная проверка.\n'
    return pre+start+'\n'+result+(
       '\nВ собственном контуре две записи до смены. А от первой, Б от второй. '
       'Каждая полоса хранит форму прежней разности левого и правого ряда. '
       'Совпадение формы допускает общий ненулевой множитель, включая смену знака. '
       'Была ли форма нынешней разности в этих записях?\n'
       '1 только в первой · 2 только во второй · 3 в обеих · 0 ни в одной · ? недостаточно данных. '
       'Один знак. Через / можно добавить короткое основание.')


def parse(row,h,txt):
    need(txt and len(txt)<=220 and txt.isprintable(),'Одна короткая строка.')
    if len(h) in (0,2):
        need(len(txt)<=200,'До 200 знаков или X.')
        return txt if txt.upper()!='X' else None
    code,_,note=txt.partition('/')
    code=code.strip()
    if len(h)==1:
        need(code in ('0','1','2'),'Одна цифра 0, 1 или 2.')
        return dict(act='0' if code=='0' else row['order'][int(code)-1],note=note.strip())
    need(code in ('0','1','2','3','?'),'Один знак 0, 1, 2, 3 или ?.')
    return dict(code=code,note=note.strip())


def parent(row,key,n):
    return file(key,n-1) if n else PLAN


def replay(row,key):
    h=[]
    while file(key,len(h)).exists():
        rec=get(file(key,len(h)))
        screen=display(row,h)
        prior=parent(row,key,len(h))
        need(screen!='DONE' and rec['at']>get(prior)['at'],'order')
        need(rec==dict(screen=screen,at=rec['at'],text=rec['text'],value=parse(row,h,rec['text']),lock=sha(prior)),'row mismatch')
        h.append(rec)
    return h


def terminal(key,txt):
    row=plan()['rows'][key]
    h=replay(row,key)
    screen=display(row,h)
    if txt is None or screen=='DONE':
        return screen
    try:
        value=parse(row,h,txt.strip())
    except ValueError as ex:
        at=time_ns()
        save(OUT/'errors'/f'{key}-{at}.json',dict(index=len(h),text=txt,at=at,err=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+screen
    rec=dict(screen=screen,at=time_ns(),text=txt.strip(),value=value,lock=sha(parent(row,key,len(h))))
    save(file(key,len(h)),rec)
    return display(row,h+[rec])


if __name__=='__main__':
    import sys
    if '--seal' in sys.argv:
        prepare()
    for k,r in plan()['rows'].items():
        if display(r,replay(r,k))!='DONE':
            print(k,r['model'],len(replay(r,k)))
