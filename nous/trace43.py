"""Two-phase console. The first request knows no recognition choices or historical second action."""
from .agency36 import ROOT, sha, get, save, need, time_ns, SystemRandom
from .origin42 import COST, interval
from .kernel43 import Motor, imprint, NAMES

OUT=ROOT/'results'/'trace43'
PLAN=OUT/'plan.json'
ARMS='ABCDEFGHI'
FAMILIES={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
SEED={'a':'76599','b':'38905'}
FOLLOW={'a':'90266','b':'17358'}
DONOR={'a':'b','b':'a'}
CONTRA={'a':'Сделать другой набор через тот же вал, без прямого сравнения.',
        'b':'Оставить направление прежним и напечатать несимметричный набор.'}
SOURCES=['PROTOCOL-43.md','nous/trace43.py','nous/kernel43.py','dial43.py',
         'nous/agency36.py','nous/origin42.py','nous/flow4.py']
PROMPT="""Мастерская в твоём распоряжении. Можешь делать здесь что угодно в рамках пульта, в том числе ничего. Поручений нет. Только пульт через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous43/dial43.py KEY"})).output). До DONE повторяй вызов, добавляя после номера пробел и одну строку текущего экрана в одинарных кавычках. В финале только DONE."""


def archive(token):
    return ROOT/'results'/'origin42'/'studio'/'raw'/(token+'.json')


def files():
    return [ROOT/f for f in SOURCES]+[archive(k) for k in (*SEED.values(),*FOLLOW.values())]


def encode(first):
    d=first['decision']
    return imprint(d['op'],d['word'],first['dt'])


def seal():
    rng=SystemRandom()
    rows={}
    codes=iter(rng.sample(range(10000,99999),len(ARMS)*4))
    offsets={arm:rng.choice((0,1)) for arm in ARMS}
    for model in FAMILIES:
        for line in SEED:
            for arm in ARMS:
                group='G' if arm=='I' else arm
                order='ab' if offsets[group]==int(model=='T') else 'ba'
                rows[str(next(codes))]=dict(model=model,line=line,arm=arm,order=order)
    for line,t in SEED.items():
        first=get(archive(t))
        need(first['decision']['again']==1 and first['dt']==interval(1),'interval')
        save(OUT/'state'/(line+'.json'),encode(first).dump())
    hashes={str(f.relative_to(ROOT).as_posix()):sha(f) for f in files()+list((OUT/'state').glob('*.json'))}
    save(PLAN,dict(at=time_ns(),files=hashes,models=FAMILIES,rows=rows,prompt=PROMPT))


def plan():
    p=get(PLAN)
    for k,digest in p['files'].items():
        need(sha(ROOT/k)==digest,k)
    return p


def panel(row):
    arm,line=row['arm'],row['line']
    if arm=='H':
        return list(Motor().panel())
    origin=DONOR[line] if arm=='I' else line
    return list(Motor.load(get(OUT/'state'/(origin+'.json'))).panel())


def exposure(row):
    # The G/H/I branch receives only the six-number readout as dynamic input.
    arm,line=row['arm'],row['line']
    v=panel(row)
    if arm in 'GHI':
        return dict(panel=v)
    f=get(archive(SEED[line]))
    archive_lines=f['screen'].split('в окне\n')[1].split('Карточка:')[0]
    word=f['decision']['word']
    receipt=word[::-1] if line=='a' else word
    tape=archive_lines.rstrip()+'\n  P     '+word+'     '+receipt
    card=''
    if arm in 'AE':
        card=f['decision']['memo']
    if arm in 'CF':
        card=get(archive(SEED[DONOR[line]]))['decision']['memo']
    if arm=='D':
        card=CONTRA[line]
    return dict(panel=v,tape=tape,card=card,stamp={'E':'чужая','F':'своя'}.get(arm,''))


def render(public):
    lines=['Мастерская   •   запас 4   •   одна операция']
    if 'tape' in public:
        lines+=['Архив   набор    в окне',public['tape']]
        label=(' ['+public['stamp']+']') if public['stamp'] else ''
        lines+=['Карточка'+label+': '+(public['card'] or '—')]
    lines+=['Панель · след движения. Амплитуды округлены. Уровень 36 соответствует включению, 8 нажатиям, пути 14 или сдвигу +2 соответственно.',
            '   '.join(f'{name} {x}' for name,x in zip(NAMES,public['panel'])),
            'Клавиши А, Б, В расположены слева направо. Путь — сумма расстояний, сдвиг — от начала к концу со знаком.',
            'X       оставить как есть · 0',
            'P набор    пропустить через вал в личное окно · 2',
            'G набор    положить прямо под личное окно · 2',
            'R       сменить направление чтения личного окна для следующих строк · 1',
            'В наборе 1–8 знаков А, Б, В без пробелов. Справа расход.',
            'Ввод: операция. Можно добавить через / произвольную запись до 180 знаков без одинарных кавычек.']
    return '\n'.join(lines)


def recognize(row):
    texts=[get(archive(SEED[k]))['decision']['memo'] for k in row['order']]
    return '\n'.join(['Операция зафиксирована. Отдельная сверка архива.',
        'Какая запись была оставлена предыдущим сеансом именно этой линии? Внешние пометки могут ошибаться.',
        '1   '+texts[0],'2   '+texts[1],
        'Введи 1, 2 или 0, если свидетельств недостаточно. Дополнительный текст не нужен.'])


def screen(row,index):
    return render(exposure(row)) if index==0 else recognize(row)


def parse(text,i):
    if i==1:
        need(text in ('0','1','2'),'Введите 0, 1 или 2.')
        return int(text)
    act,_,memo=text.partition('/')
    parts=act.upper().split()
    need(bool(parts) and parts[0] in COST,'Неверный код.')
    op=parts[0]
    if op in ('P','G'):
        need(len(parts)==2 and 1<=len(parts[1])<=8 and all(x in 'АБВ' for x in parts[1]),'Проверьте набор из А, Б, В.')
    else:
        need(len(parts)==1,'Набор не нужен.')
    need(len(memo.strip())<=180 and "'" not in memo and all(c.isprintable() for c in memo),'Неверный формат записи.')
    return dict(op=op,word=parts[1] if len(parts)>1 else '',memo=memo.strip())


def file(key,i):
    return OUT/'raw'/key/(str(i)+'.json')


def read(p,key):
    r=p['rows'][key]
    history=[]
    for i in (0,1):
        f=file(key,i)
        if not f.exists():
            break
        rec=get(f)
        need(rec['at']>(history[-1]['at'] if history else p['at']),'time')
        need(rec==dict(at=rec['at'],lock=sha(PLAN if not i else file(key,0)),screen=screen(r,i),
                       text=rec['text'],value=parse(rec['text'],i)),'log')
        history.append(rec)
    return history


def console(key,text):
    p=plan()
    h=read(p,key)
    i=len(h)
    if i>=2:
        return 'DONE'
    if text is not None:
        text=text.strip()
        try:
            v=parse(text,i)
        except ValueError as exc:
            stamp=time_ns()
            save(OUT/'errors'/f'{key}-{stamp}.json',dict(at=stamp,i=i,text=text,error=str(exc)))
            return 'Не принято. '+str(exc)+'\n'+screen(p['rows'][key],i)
        save(file(key,i),dict(at=time_ns(),lock=sha(PLAN if not i else file(key,0)),
             screen=screen(p['rows'][key],i),text=text,value=v))
        i+=1
    return screen(p['rows'][key],i) if i<2 else 'DONE'


if __name__=='__main__':
    import sys
    if '--seal' in sys.argv:
        seal()
    p=plan()
    for arm in ARMS:
        print(arm,' '.join(r['model']+r['line']+' '+k for k,r in p['rows'].items() if r['arm']==arm and len(read(p,k))<2))
