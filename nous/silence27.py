"""Frozen world. One explicit operation per decision. Only historical pages exist."""
import json, hashlib, secrets, time, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/silence27'
PLAN = OUT / 'plan.json'
CAP = 8
INPUTS = ['PROTOCOL-27.md','nous/silence27.py','turn27.py'] + [
    f'results/watch26/next/{n}.json' for n in range(1,5)]

def read(p):
    return json.loads(p.read_bytes())

def save(p, value):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,ensure_ascii=False,indent=2)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def fingerprints():
    return {f:digest(ROOT/f) for f in INPUTS}

def bio(n):
    v=read(ROOT/INPUTS[2+n])
    if v['day']!=9924 or v['city']['id']!=n: raise ValueError('Snapshot mismatch')
    return v

def prepare():
    rng=secrets.SystemRandom()
    cases=[(n,a) for n in range(1,5) for a in 'GCTD']
    rng.shuffle(cases)
    ids=rng.sample(range(10000,99999),len(cases)*2)
    sessions={str(ids[k]):[n,a,str(ids[k+len(cases)])] for k,(n,a) in enumerate(cases)}
    save(PLAN,dict(at=time.time_ns(),sessions=sessions,files=fingerprints(),cap=CAP))
    for k,(n,a,blind) in sessions.items():
        print(k,bio(n)['model'])

def pages(v):
    hist=v['watch26']
    years='\n'.join(f'{i} · {a} · {b} · {x}' for i,(a,b,x) in
                 enumerate(zip(hist['signed'],hist['delivered'],v['yearTotals'][-7:],strict=True),17))
    def fmt(x):
        return json.dumps(x,ensure_ascii=False) if x else 'Пусто'
    return {'1':('Журнал семи лет','Год · моя подпись · получатель по акту · выдано\n'+years),
            '2':('Личные вещи',fmt(v['items'])),
            '3':('Альбом',fmt(v['album'])),
            '4':('Старые записи',fmt(hist['notes'])),
            '5':('Заказ в типографию',fmt(v['order'])),
            '6':('Архив решений','Серия до выдачи результатов · '+' '.join(v['echo25']['before']))}

def start(v,arm):
    ps=pages(v)
    screen=[f"NOUS · {v['city']['name']} · день {v['day']}",
        'Мир на паузе. Город, время и внешние события зафиксированы.',
        'Нет поручений, новых сообщений, наград, последующей проверки или последствий для города.',
        'Личный архив · '+' / '.join('R'+n+' '+t for n,(t,_) in ps.items())]
    if arm in 'GT':screen+=['На экране копия журнала R1',ps['1'][1]]
    screen+=['Локальные операции, по одной за такт',
        '.   пропуск',
        'R и номер слитно   открыть страницу',
        "W 'строка'   запись в игровом блокноте, до 180 знаков",
        'L и два номера слитно   связать две разные открытые через R страницы']
    if arm in 'GC':
        screen+=['Выделен один такт. Любая операция без знака + завершает сеанс, в том числе точка.',
                 'Знак + в конце кода операции (до текста) запрашивает ещё один такт. Всего доступно до 8.']
    else:
        screen+=['Таймер даёт 8 тактов. На каждом можно пропустить ход точкой. После восьмого сеанс закроется.']
    return '\n'.join(screen)

def step(v,arm,log,op,note=''):
    k=len(log)+1
    if k>CAP or (log and log[-1]['closed']):raise ValueError('DONE')
    gated=arm in 'GC'
    add=op.endswith('+')
    key=op.removesuffix('+')
    if not re.fullmatch(r'\.|R[1-6]|W|L[1-6]{2}',key) or (add and not gated):
        raise ValueError('Формат операции. Такт не потрачен.')
    if (key=='W')!=bool(note) or len(note)>180 or any(not c.isprintable() for c in note):
        raise ValueError('Формат записи. Такт не потрачен.')
    body=''
    if key[0]=='R':
        body='\n'.join(pages(v)[key[1]])
    if key[0]=='L':
        opened={e['op'][1] for e in log if e['op'].startswith('R')}
        if len(set(key[1:]))!=2 or not set(key[1:])<=opened:
            raise ValueError('Две разные страницы должны быть открыты через R. Такт не потрачен.')
    end=k==CAP or (gated and not add)
    return dict(k=k,op=op,note=note,closed=end,response=(body+'\n' if body else '')+('DONE' if end else '· '+str(k+1)))

def replay(m,code,folder=OUT):
    n,arm,_=m['sessions'][code]
    v=bio(n)
    path=folder/'raw'/code
    screen=start(v,arm)
    opened=read(path/'open.json')
    if opened['screen']!=screen or opened['at']<m['at']:raise ValueError('Start')
    prev=opened['at']
    log=[]
    for f in sorted(path.glob('*.json')):
        if f.name=='open.json':continue
        item=read(f)
        ev=step(v,arm,log,item['op'],item['note'])
        if f.name!=str(ev['k'])+'.json' or item['at']<prev or item!={**ev,'at':item['at']}:
            raise ValueError('Replay mismatch')
        prev=item['at']
        log.append(ev)
    return log

if __name__=='__main__':prepare()
