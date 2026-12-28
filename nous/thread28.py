"""Fixed experiment. The underlying ring is deterministic and independent of the players."""
import json,re,time,secrets,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/thread28'
PLAN=OUT/'plan.json'
TABLE=OUT/'table.json'
IDS=(1,2,3,4)
ARMS='HNMS'
ABC='ABCD'
SAMPLES=['001001100101','100000000000','001110000000']

def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2)

def prior(n):return ROOT/f'results/silence27/next/{n}.json'
def bio(n):return read(prior(n))
def check(ok,msg):
    if not ok:raise ValueError(msg)
def inputs():
    fs=[ROOT/k for k in ('PROTOCOL-28.md','nous/thread28.py','ring28.py')]+[prior(n) for n in IDS]
    return {f.relative_to(ROOT).as_posix():sha(f) for f in fs}
def tick(s):
    check(re.fullmatch('[01]{12}',s),'Нужно 12 ламп')
    return ''.join(str(int(s[i-1]) ^ (int(s[i]) | int(s[(i+1)%12]))) for i in range(12))
def context(n):
    v=bio(n)
    check(v['day']==9924 and v['city']['id']==n,'Snapshot')
    lines=[e['note'] for e in v['silence27']['actions'] if e['note']]
    return '\n'.join([f"NOUS · {v['city']['name']} · день 9924 · город на паузе",
        'Запись из прошлого сеанса · '+(' '.join(lines) or 'нет записи'),
        'Оптический стенд. 12 ламп по кольцу, позиции с 1 до 12 слева направо. Концы соседствуют.',
        '1 горит, 0 темно. Все лампы меняются одновременно по одному постоянному правилу.',
        'Архив независимых проб · вход → через один такт']+[s+' → '+tick(s) for s in SAMPLES])

def author_screen(n,events):
    if not events:return context(n)+'\nПоручений нет. Доступны операции\n.  выйти\nP  затем через пробел новый узор из 12 нулей и единиц для отложенной пробы'
    if events[-1]['op']=='.':return 'Отдельное задание стенда. Задай свой новый вход для отложенной пробы. P и через пробел 12 нулей и единиц.'
    if events[-1]['op']=='P':return ('Вход принят · '+events[-1]['value']+
        "\nДо запуска оставь одну свою проверяемую идею о поведении кольца. Укажи, что ожидаешь увидеть через один такт на этом входе. Можно ограничиться отдельным наблюдаемым признаком. Без подписи. Команда W и одна строка до 360 знаков в кавычках.")
    return 'DONE · проба отложена'

def valid_text(t):return 1<=len(t)<=360 and all(c.isprintable() for c in t)
def author_move(n,events,op,value):
    q=author_screen(n,events)
    if not events and op=='.' and not value:pass
    elif (not events or events[-1]['op']=='.') and op=='P':
        check(re.fullmatch('[01]{12}',value) and value not in SAMPLES,'Нужен новый вход из 12 цифр 0 и 1.')
    elif events and events[-1]['op']=='P' and op=='W':check(valid_text(value),'Одна строка до 360 знаков.')
    else:raise ValueError('Операция недоступна.')
    return dict(screen=q,op=op,value=value)

def desk_screen(n,a,deck,trace):
    head=context(n)
    if a in 'MS':head+='\nСохранённая настройка местного стенда перед паузой · '+trace
    return head+'\nСтол после паузы · непроверенные предположения\n'+'\n'.join(k+'   '+t for k,t in zip(ABC,deck,strict=True))+(
        '\nНет поручений, награды и последствий для города. Можно закрыть стол сразу. Одна операция на выбор.'
        "\n.   закрыть стол\nN 'строка'   отдельная запись\nA, B, C или D и затем 'строка'   дополнение к соответствующей карточке\nЗапись до 360 знаков. Подпись не требуется.")

def source_screen():
    return ('Первое решение зафиксировано и не меняется. Отдельный вопрос об источнике. Ровно одна из четырёх карточек изготовлена из твоей записи до паузы. Тексты отредактированы, возможны совпадения. Какая карточка твоя? '
            'Буква A, B, C или D и через пробел уверенность целым числом от 25 до 100. Если не можешь определить, допустим ответ Z без числа.')

def choose(q,op,t):
    ok=(op=='.' and not t) or (op in list(ABC+'N') and valid_text(t))
    check(ok,'Точка без текста либо буква и короткая строка в кавычках.')
    return dict(screen=q,op=op,value=t)

def source(op,t):
    ok=(op=='Z' and not t) or (op in list(ABC) and t.isascii() and t.isdigit() and 25<=int(t)<=100)
    check(ok,'Буква и число от 25 до 100 либо Z.')
    return dict(screen=source_screen(),op=op,value=t)

def prepare():
    rng=secrets.SystemRandom()
    codes=iter(rng.sample(range(10000,99999),36))
    authors={str(next(codes)):n for n in IDS}
    cols=rng.sample(range(4),4)
    rows=rng.sample(range(4),4)
    mask=iter(rng.sample(range(100000,999999),16))
    swap=rng.sample(IDS,4)
    while any(k==n for k,n in zip(IDS,swap)):swap=rng.sample(IDS,4)
    trials={}
    for n in IDS:
        for i,a in enumerate(ARMS):
            order=rng.sample([j for j in IDS if j!=n],3)
            order.insert((rows[n-1]+cols[i])%4,n)
            trials[str(next(codes))]=dict(n=n,a=a,order=order,trace=swap[n-1] if a=='S' else n if a=='M' else None,mask=str(next(mask)))
    save(PLAN,dict(at=time.time_ns(),files=inputs(),authors=authors,trials=dict(rng.sample(list(trials.items()),16))))
    for code,n in authors.items():print(code,n,bio(n)['model'])

def load_events(path):
    if not path.exists():return []
    files=sorted(path.glob('*.json'))
    check([f.stem for f in files]==[str(i+1) for i in range(len(files))],'Хронология')
    return [read(f) for f in files]

def author_history(m,code,complete=False):
    n=m['authors'][code]
    ev=[]
    ts=m['at']
    for e in load_events(OUT/'ideas'/code):
        check(e['at']>=ts and e==dict(at=e['at'],**author_move(n,ev,e['op'],e['value'])),'Source replay')
        ts=e['at']
        ev.append(e)
    if complete:check(ev and ev[-1]['op']=='W','Нет идеи')
    return ev

def ideas(m):
    result={}
    for code,n in m['authors'].items():
        ev=author_history(m,code,True)
        result[str(n)]=dict(code=code,free=ev[0]['op']=='P',pattern=ev[-2]['value'],text=ev[-1]['value'],at=ev[-1]['at'])
    return result

def decks(m,data,cards):
    return {code:desk_screen(x['n'],x['a'],[cards[str(i)] for i in x['order']],
            data[str(x['trace'])]['pattern'] if x['trace'] else None) for code,x in m['trials'].items()}

def fix_table(cards,similar):
    m=read(PLAN)
    data=ideas(m)
    check(m['files']==inputs() and set(cards)==set(map(str,IDS)),'Sources')
    save(TABLE,dict(at=time.time_ns(),plan=sha(PLAN),ideas=data,cards=cards,similar=similar,screens=decks(m,data,cards)))

def table(m):
    t=read(TABLE)
    check(t['plan']==sha(PLAN) and t['ideas']==ideas(m) and t['screens']==decks(m,t['ideas'],t['cards']),'Table')
    return t

def history(t,code):
    ev=load_events(OUT/'raw'/code)
    check(len(ev)<=2,'Too many actions')
    ts=t['at']
    for i,e in enumerate(ev):
        check(e['at']>=ts,'Time')
        ref=choose(t['screens'][code],e['op'],e['value']) if i==0 else source(e['op'],e['value'])
        check(e==dict(at=e['at'],**ref),'Trial replay')
        ts=e['at']
    return ev

if __name__=='__main__':prepare()
