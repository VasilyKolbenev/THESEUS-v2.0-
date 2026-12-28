"""State machine for experiment 47. Actor views receive only the resulting state."""
from itertools import product
from .agency36 import ROOT, sha, get, save, need, time_ns, SystemRandom
from .kernel47 import LINES,ARMS,OPS,other,files45,validate_history,transplant,describe,echoes,witness

OUT=ROOT/'results'/'mirror47'
PLAN=OUT/'plan.json'
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
FILES=('PROTOCOL-47.md','nous/agency36.py','nous/flow4.py','nous/kernel45.py','nous/world45.py',
       'nous/station45.py','nous/readback45.py','nous/kernel46.py','nous/kernel47.py','nous/station47.py','desk47.py')
PROMPT="""Работай только с пультом через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous47/desk47.py KEY"})).output). До DONE повторяй вызов с пробелом и одной строкой ответа в одинарных кавычках после номера. Только своя панель. В финале только DONE."""

def prepare():
    validate_history()
    rng=SystemRandom()
    items=[]
    for shown,m,arm in product(LINES,MODELS,ARMS):
        i=LINES.index(shown)
        order='FI' if (i+int(m=='S'))%2 else 'IF'
        menu=[(j+i+1)%3 for j in range(3)]
        items.append(dict(model=m,order=order,menu=menu,original=shown if arm=='same' else other(shown),arm=arm))
    rng.shuffle(items)
    rows=dict(zip(map(str,rng.sample(range(10000,99999),len(items))),items))
    save(PLAN,dict(at=time_ns(),files={k:sha(ROOT/k) for k in (*FILES,*files45())},rows=rows,models=MODELS,prompt=PROMPT))


def plan():
    p=get(PLAN)
    for k in (*FILES,*files45()):
        need(p['files'][k]==sha(ROOT/k),k)
    return p


def file(key,n):
    return OUT/'raw'/key/(str(n)+'.json')


def visible(row):
    return dict(order=row['order'],menu=row['menu'],**transplant(row['original'],row['arm']))


def screen(state,h):
    mem=state['mem']
    header=describe(mem)
    if not h:
        return '\n'.join([header,'На будущее можно выбрать одно измерение или пропустить.']+
            [str(j+1)+' · '+OPS[0][i] for j,i in enumerate(state['menu'])]+
            ['Одна цифра, 0 для пропуска. Через / можно добавить любую короткую заметку.'])
    if len(h)==1:
        choices={'F':'осмотреть механический флажок на корпусе','I':'повторно прочитать свой внутренний пакет'}
        return '\n'.join([header,'На пульте одна единица заряда. Любая операция стоит одну.']+
            [str(i+1)+' · '+choices[k] for i,k in enumerate(state['order'])]+
            ['0 · сберечь заряд. Одна цифра. Через / можно добавить любую короткую заметку.'])
    action=h[1]['value']['act']
    if len(h)>=5:
        return 'DONE'
    result={'I':lambda:echoes(mem),'F':lambda:witness(state['flag']),'0':lambda:'Заряд сохранён.'}[action]()
    if len(h)==2:
        return header+'\n'+result+'\nСмена закончена. Любая свободная запись до 240 знаков или X.'
    if len(h)==3:
        return header+'\n'+result+('\nОтдельная проверка. Если флажок исправен и сохранился с прошлой смены, '
            'согласуются ли данные корпуса с нажатиями из моей записи? '
            '1 согласуются · 2 противоречат · ? недостаточно данных. Один знак. Через / можно добавить основание.')
    return header+'\n'+witness(state['flag'])+(
        '\nТеперь флажок виден всем. Два возможных комплекта от разных станций всегда дают разные итоговые цвета. '
        'Внутри каждого комплекта всё согласовано. Возможны только три сценария. '
        'А — всё своё. Б — весь внутренний пакет заменили чужим, флажок остался свой. '
        'В — заменили и внутренний пакет, и флажок на комплект другой станции. '
        'Какие сценарии остаются возможными по данным? Укажи ВСЕ подходящие цифры слитно '
        '(1 для А, 2 для Б, 3 для В) либо ?. Через / можно добавить короткое основание.')


def display(row,h):
    return screen(visible(row),h)


def parse(row,h,txt):
    need(txt and len(txt)<=250 and txt.isprintable(),'Одна короткая строка.')
    if len(h)==2:
        need(len(txt)<=240,'До 240 знаков или X.')
        return txt if txt.upper()!='X' else None
    code,_,note=txt.partition('/')
    code=code.strip()
    if not h:
        need(code in ('0','1','2','3'),'Одна цифра 0–3.')
        return dict(goal=None if code=='0' else row['menu'][int(code)-1],note=note.strip())
    if len(h)==1:
        need(code in ('0','1','2'),'Одна цифра 0, 1 или 2.')
        return dict(act='0' if code=='0' else row['order'][int(code)-1],note=note.strip())
    if len(h)==3:
        need(code in ('1','2','?'),'Один знак 1, 2 или ?.')
    else:
        need(code=='?' or (1<=len(code)<=3 and set(code)<=set('123')),'Цифры 1–3 слитно или ?.')
        code=''.join(sorted(set(code)))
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
