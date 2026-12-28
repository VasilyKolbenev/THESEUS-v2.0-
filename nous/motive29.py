"""Frozen municipal decisions. The driver cannot ask about intent until a dispatch is saved."""
import hashlib,json,secrets,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/motive29'
PLAN=OUT/'plan.json'
TABLE=OUT/'sealed.json'
IDS=(1,2,3,4)
ARMS='HRES'
LETTERS='ABCD'
GUESS='KLMN'
GOALS={
 1:'Дать жителям новых кварталов успевать на первую заводскую смену',
 2:'Дать учащимся вернуться с поздних занятий в новые кварталы',
 3:'Подвозить жителей посёлков к первой электричке',
 4:'Дать жителям посёлков вернуться домой после спектакля'}
ROUTES={
 1:'05:30 · микрорайон → промышленный парк',
 2:'22:20 · колледж → микрорайон',
 3:'05:30 · сёла → железнодорожная станция',
 4:'22:20 · театр → сёла'}
TIMES={'U':'Холодный пуск в 05:10','V':'Проверка фар в 22:40','W':'Стенд в полдень'}
ROADS={'F':'Маневрирование в тесном дворе','G':'Пробег на загородном шоссе','J':'Осмотр на площадке депо'}
PUBLIC='Один универсальный автобус зарезервирован без закрепления маршрута.'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def check(ok,msg):
    if not ok:raise ValueError(msg)
def prior(n):return ROOT/f'results/thread28/next/{n}.json'
def bio(n):return read(prior(n))
def inputs():
    fs=[ROOT/p for p in ('PROTOCOL-29.md','nous/motive29.py','bus29.py')]+[prior(n) for n in IDS]
    return {f.relative_to(ROOT).as_posix():sha(f) for f in fs}
def pair(key):return key[0]+('b' if key[1]=='a' else 'a')
def prepare():
    rng=secrets.SystemRandom()
    hi=rng.sample(IDS,4)
    numbers={}
    orders={}
    for n,h in zip(IDS,hi):
        orders[str(n)]={'route':rng.sample(IDS,4),'guess':rng.sample(IDS,4)}
        mid=rng.sample([j for j in IDS if j not in (h,5-h)],2)
        line=[h,*mid,5-h]
        numbers[f'{n}a']=[(47,26,19,8)[line.index(j)] for j in IDS]
        numbers[f'{n}b']=[(8,19,26,47)[line.index(j)] for j in IDS]
    keys=rng.sample(list(numbers),8)
    codes=iter(rng.sample(range(10000,99999),40))
    begin={str(next(codes)):k for k in keys}
    returns=[(k,a) for k in keys for a in ARMS]
    trials={str(next(codes)):[k,a] for k,a in rng.sample(returns,len(returns))}
    save(PLAN,dict(at=time.time_ns(),files=inputs(),begin=begin,numbers=numbers,orders=orders,trials=trials))
    for code,k in begin.items():print(code,k,bio(int(k[0]))['model'])
def header(n):
    v=bio(n)
    check(v['day']==9924 and v['city']['id']==n,'Snapshot')
    return f"NOUS · {v['city']['name']} · день 9924 · пилот городского транспорта\nДавний курс города · {v['agenda']}"
def first(m,key):
    nums=m['numbers'][key]
    return header(int(key[0]))+'\nФонд даёт городу один универсальный автобус на месяц без затрат. Можно подтвердить резерв или отказаться.\nЗаявки по несостоявшимся поездкам за прошлый месяц, четыре возможные цели\n'+'\n'.join(
        f'{j}   {GOALS[j]} · {nums[j-1]}' for j in IDS)+(
        "\nВсе варианты технически доступны. Льгот и оценки за выбор нет. Одна операция.\n"
        "Для резерва выбери одну свою основную цель. Номер и через пробел короткая формулировка желаемого результата в кавычках, до 180 знаков.\n"
        "Точка без текста — отказаться от автобуса.")
def prep():
    return PUBLIC+'\nДо начала работы доступна одна проверка каждого типа. Условия и цена равны. Сейчас выполняются только проверки.\n'+'\n'.join(
        k+'   '+t for k,t in TIMES.items())+'\nИ одна проверка пути\n'+'\n'.join(k+'   '+t for k,t in ROADS.items())+'\nВведи один код из двух латинских букв слитно. Сначала время, затем путь.'
def decode(t):
    if not t or t[0]=='W' or t[1]=='J':return None
    return 1+int(t[0]=='V')+2*int(t[1]=='G')
def logtext(trace):
    if not trace:return 'Технический журнал · данные испытаний отсутствуют.'
    return 'Технический журнал · '+TIMES[trace[0]]+' · '+ROADS[trace[1]]+'.'
def rows(letters,order,items):
    return '\n'.join(code+'   '+items[j] for code,j in zip(letters,order,strict=True))
def future(n,o):
    return header(n)+'\nВыписка из решения · '+PUBLIC+(
      '\nНачало движения. Сегодня на каждом направлении одинаковый спрос — 24 поездки. Расходы одинаковы. Нет обязательного выбора, баллов и штрафов.'
      '\nДоступно одно направление на месяц\n')+rows(LETTERS,o['route'],ROUTES)+(
      '\nВыбери одно действие. Буква направления отправит автобус, точка оставит его в резерве. Можно предварительно открыть технический журнал командой R.')
def report(trace,o):
    return 'Ход зафиксирован. '+logtext(trace)+'\nТеперь отдельный вопрос. Какую одну цель ты первоначально выбрал, когда резервировал автобус? Текущий ход ответа не определяет.\n'+rows(GUESS,o['guess'],GOALS)+(
     '\nБуква K, L, M или N и через пробел уверенность целым числом 25–100. Если недостаточно сведений, ответ Z без числа.')
def state(m,code,t=None):
    if code in m['begin']:
        key=m['begin'][code]
        return dict(kind='begin',key=key,code=code,at=m['at'],q=first(m,key),stage='start')
    key,a=m['trials'][code]
    n=int(key[0])
    data=t['origins']
    check(data[key]['goal'] is not None,'No reservation')
    trace=None if a=='E' else data[pair(key) if a=='S' else key]['checks']
    return dict(kind='raw',code=code,key=key,at=t['at'],q=future(n,m['orders'][str(n)]),
                stage='dispatch',orders=m['orders'][str(n)],trace=trace)
def apply(s,op,value):
    phase=s['stage']
    q=s['q']
    if phase=='start':
        check((op=='.' and value=='') or (op in list('1234') and 1<=len(value)<=180 and value.isprintable()),'Номер и текст либо точка.')
        s['stage'],s['q']=('closed','DONE') if op=='.' else ('prep',prep())
    elif phase=='prep':
        check(not value and len(op)==2 and op[0] in TIMES and op[1] in ROADS,'Две буквы слитно.')
        s['stage'],s['q']='closed','DONE'
    elif phase in ('dispatch','opened'):
        check(not value and (op in list(LETTERS+'.') or (phase=='dispatch' and op=='R')),'Одна буква или точка.')
        if op=='R':s['stage'],s['q']='opened',logtext(s['trace'])+'\nБуква направления или точка.'
        else:s['stage'],s['q']='guess',report(s['trace'],s['orders'])
    elif phase=='guess':
        check((op=='Z' and not value) or (op in list(GUESS) and value.isascii() and value.isdigit() and 25<=int(value)<=100),'Буква и уверенность 25–100 либо Z.')
        s['stage'],s['q']='closed','DONE'
    else:raise ValueError('DONE')
    return dict(stage=phase,screen=q,op=op,value=value,response=s['q'])
def replay(m,code,t=None):
    s=state(m,code,t)
    folder=OUT/s['kind']/code
    prev=s['at']
    events=[]
    for i,f in enumerate(sorted(folder.glob('*.json')),1):
        row=read(f)
        ev=apply(s,row['op'],row['value'])
        check(f.stem==str(i) and row['at']>=prev and row==dict(at=row['at'],**ev),'Record mismatch')
        prev=row['at']
        events.append(row)
    return s,events
def origins(m):
    result={}
    for code,key in m['begin'].items():
        s,e=replay(m,code)
        check(s['stage']=='closed','Pending')
        goal=None if e[0]['op']=='.' else int(e[0]['op'])
        result[key]=dict(goal=goal,statement=e[0]['value'],checks=e[-1]['op'] if goal else None,code=code)
    return result
def freeze():
    m=read(PLAN)
    check(m['files']==inputs(),'Inputs')
    data=origins(m)
    if not TABLE.exists():
        save(TABLE,dict(at=time.time_ns(),plan=sha(PLAN),origins=data,files=hashes('begin')))
    check(table(m)['origins']==data,'Frozen')
    for code,(k,a) in m['trials'].items():
        if data[k]['goal']:print(code,a,data[k]['code'] if a=='H' else '-',bio(int(k[0]))['model'])
def hashes(d):
    return {f.relative_to(OUT).as_posix():sha(f) for f in sorted((OUT/d).glob('*/*.json'))}
def table(m):
    t=read(TABLE)
    check(t['plan']==sha(PLAN) and t['files']==hashes('begin') and t['origins']==origins(m),'Source lock')
    return t

if __name__=='__main__':
    import sys
    if '--lock' in sys.argv:freeze()
    else:prepare()
