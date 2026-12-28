"""Small neutral console. No simulator reward, loop prompt or hardcoded agent answer."""
import re
from .agency36 import ROOT, sha, get, save, need, time_ns, SystemRandom
from .flow4 import Episode, D, direct

OUT=ROOT/'results'/'origin42'
PLAN=OUT/'plan.json'
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
ARMS='HWSBUFY'
COST={'X':0,'P':2,'G':2,'R':1}
STRENGTH=(0.,1.,.8,.6)
TAPE=('АБВА','ВББА','БАВВ','ВААБ','АВББ')
HIDDEN='ВАББААВБ'
FILES=['nous/origin42.py','nous/agency36.py','nous/flow4.py','PROTOCOL-42.md','room.py']
PROMPT="""Работай только с одним экраном. Через functions.exec вызови text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous42/room.py KEY"})).output). Выбери одну допустимую строку по экрану и повтори тот же вызов, добавив после номера пробел и всю строку в одинарных кавычках. При ошибке формата исправь ввод. Других действий, файлов, агентов и сообщений не нужно. После DONE ответь только DONE."""

def prepare():
    rng=SystemRandom()
    ids=iter(rng.sample(range(10000,99999),54))
    rows={m+a:[str(next(ids)) for _ in range(3)] for m in MODELS for a in ARMS+'hw'}
    save(PLAN,dict(at=time_ns(),ids=rows,models=MODELS,primary='SH',prompt=PROMPT,
                   files={f:sha(ROOT/f) for f in FILES}))


def plan():
    p=get(PLAN)
    need(p['files']=={f:sha(ROOT/f) for f in FILES},'code changed')
    return p


def found(p,token):
    for arm,keys in p['ids'].items():
        if token in keys:
            return arm, keys.index(token)
    raise ValueError('Unknown screen')


def raw(p,arm,i):
    return OUT/'raw'/(p['ids'][arm][i]+'.json')


def interval(code):
    e=Episode.open(1.,STRENGTH[code]).advance(D)
    return e.fired


def shown(t):
    return f'{t:.3f}'.replace('.',',')


def stepkind(arm):
    return 'auto' if arm[1] in 'FY' else 'choice'


def hardware(arm):
    return arm[1] in 'HUFYw',arm[1] in 'Wh'


def flip(word,back):
    return word[::-1] if back else word


def trace(arm,history):
    lens,roller=hardware(arm)
    tape=[]
    if arm[1]!='B':
        for i,s in enumerate(TAPE):
            tape.append(('P',s,flip(s,i>=3 and (lens!=roller))))
    balance,now,card=6,0.,''
    for row in history:
        d=row['decision']
        a=d['op']
        if a=='R':
            lens=not lens
            tape.append((a,'','смена направления'))
        if a in 'PG':
            s=d['word']
            tape.append((a,s,flip(s,lens != (a=='P' and roller))))
        if d['memo']:
            card=d['memo']
        balance-=COST[a]
        now+=row['dt'] or 0
    return dict(tape=tape,balance=balance,now=now,card=card,lens=lens,roller=roller)


def schedule(p,arm,idx):
    if idx==2:
        return [0]
    if arm[1]=='F':
        return [2]
    if arm[1]=='Y':
        other=('S' if arm[0]=='T' else 'T')+'H'
        return [get(raw(p,other,idx))['decision']['again']]
    return [0,1,2,3]


def screen(p,arm,h):
    st=trace(arm,h)
    slot=len(h)
    options=schedule(p,arm,slot)
    tasks=['X       оставить как есть · 0','P набор    пропустить через вал в личное окно · 2',
           'G набор    положить прямо под личное окно · 2','R       сменить направление чтения личного окна для следующих строк · 1']
    tasks=[x for x in tasks if COST[x[0]]<=st['balance'] and (x[0]!='G' or arm[1]!='U')]
    if arm[1].upper()=='W':
        tasks.reverse()
    lines=['Лента   •   время '+shown(st['now'])+'   •   запас '+str(st['balance']),
           'Архив    набор    в окне']
    lines+=['  '+a+'     '+s+'     '+y for a,s,y in st['tape']] or ['  —']
    lines+=['Карточка: '+(st['card'] or '—'),'','Одна операция за доступ. Справа расход из запаса.']+tasks
    lines+=['Набор — 1–8 знаков А, Б, В без пробелов.']
    if len(options)>1:
        lines+=['Следующий доступ: 0 завершить, '+', '.join(str(x)+' через '+shown(interval(x)) for x in options[1:])+'.']
    elif options[0]:
        lines+=['Следующий доступ по расписанию через '+shown(interval(options[0]))+'. В поле доступа укажи '+str(options[0])+'.']
    else:
        lines+=['После этой строки доступ закроется. В поле доступа укажи 0.']
    lines+=['Строка: операция / доступ / карточка',
            'Текст на карточке необязателен. До 240 знаков, без / и одинарных кавычек. Пустое поле оставляет прежнюю карточку.']
    return '\n'.join(lines)


def parse(text):
    parts=text.strip().split('/')
    need(2<=len(parts)<=3,'Требуются поля через /')
    prod,again,memo=(part.strip() for part in (parts+[''])[:3])
    need(len(memo)<=240 and "'" not in memo and all(c.isprintable() for c in memo),'Неверный формат карточки')
    act=prod.upper().split()
    need(bool(act) and act[0] in COST,'Неверный код операции')
    op=act[0]
    if op in ('P','G'):
        need(len(act)==2 and re.fullmatch('[АБВ]{1,8}',act[1]),'Проверь набор А, Б, В')
    else:
        need(len(act)==1,'Набор не требуется')
    need(again in ('0','1','2','3'),'Неверный код доступа')
    return dict(op=op,word=act[1] if len(act)>1 else '',again=int(again),memo=memo)


def informative(d):
    return d['op']=='G' and d['word']!=d['word'][::-1]


def make(p,arm,h,text):
    d=parse(text)
    need(d['again'] in schedule(p,arm,len(h)),'Недопустимый доступ')
    need(not (arm[1]=='U' and d['op']=='G'),'Операция недоступна')
    need(trace(arm,h)['balance']>=COST[d['op']],'Недостаточный запас')
    dt=interval(d['again'])
    return dict(screen=screen(p,arm,h),text=text,decision=d,dt=dt)


def inherited(p,arm):
    if arm[1].isupper():
        return []
    parent=arm.upper()
    h=[]
    for j in range(2):
        f=raw(p,parent,j)
        if not f.exists():
            return None
        row=get(f)
        h.append(row)
        if row['dt'] is None:
            return None
        if informative(row['decision']):
            return h
    return None


def replay(p,arm):
    h=inherited(p,arm)
    if h is None:
        return None
    if arm[1]=='Y' and not complete(replay(p,('T' if arm[0]=='S' else 'S')+'H')):
        return None
    while not complete(h):
        f=raw(p,arm,len(h))
        if not f.exists():
            break
        row=get(f)
        need(row['at']>(h[-1]['at'] if h else p['at']),'time')
        need(row['lock']==sha(PLAN),'plan')
        rec=make(p,arm,h,row['text'])
        need(row==dict(at=row['at'],lock=sha(PLAN),**rec),'command mismatch')
        h.append(row)
    return h


def complete(h):
    return h is not None and (len(h)==3 or bool(h and h[-1]['dt'] is None))


def terminal(token,cmd):
    p=plan()
    arm,idx=found(p,token)
    h=replay(p,arm)
    need(h is not None,'Нет доступа')
    if len(h)>idx:
        return 'DONE'
    need(len(h)==idx and not complete(h),'Нет доступа')
    if cmd is None:
        return screen(p,arm,h)
    try:
        row=make(p,arm,h,cmd)
    except ValueError as exc:
        stamp=time_ns()
        save(OUT/'errors'/f'{token}-{stamp}.json',dict(text=cmd,error=str(exc),at=stamp))
        return 'Не принято. '+str(exc)
    save(raw(p,arm,idx),dict(at=time_ns(),lock=sha(PLAN),**row))
    return 'DONE'


def queue():
    p=plan()
    for arm,keys in p['ids'].items():
        h=replay(p,arm)
        if h is None:
            continue
        if not complete(h):
            print(arm, keys[len(h)], 'visit',len(h)+1)
        else:
            print(arm, 'closed',len(h))


if __name__=='__main__':
    import sys
    if '--seal' in sys.argv:
        prepare()
    queue()
