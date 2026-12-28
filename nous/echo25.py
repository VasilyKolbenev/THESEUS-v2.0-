"""Frozen screens and independent interventions for NOUS 25. Python 3.12."""
from pathlib import Path
import hashlib, json, random, secrets, time
from itertools import product

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'echo25'
CITIES=range(1,5)
ROLES='PBCO'
PHASES=dict(P='apert', B='aet', C='aet', O='pt')
def read(p):
    return json.loads(p.read_text(encoding='utf-8'))
def digest(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:
        json.dump(data,f,ensure_ascii=False,separators=(',',':'))
def other(c):
    return {'A':'B','B':'A'}[c]
def origin(i):
    return read(ROOT/'results'/'folio24'/'next'/f'{i}.json')
def branch(m,i,role):
    return OUT/'raw'/m['ids'][str(i)][role]
def ans(m,i,r,k):
    return read(branch(m,i,r)/(k+'.json'))['answer']
def rng(m,i,which):
    return random.Random(f"{m['seed']}/{i}/{which}")
def init():
    ids=iter(secrets.SystemRandom().sample(range(11000,98000),16))
    m=dict(seed=secrets.token_hex(16),ids={},parents={},coins={},protocol=hashlib.sha256((ROOT/'PROTOCOL-25.md').read_bytes()).hexdigest())
    for i in CITIES:
        k=str(i)
        m['ids'][k]={r:str(next(ids)) for r in ROLES}
        m['parents'][k]=digest(origin(i))
        m['coins'][k]=[[secrets.randbits(1) for _ in range(24)] for j in range(2)]
    m['start']=time.time_ns()
    save(OUT/'design.json',m)
    return m

def dispatch(m,i,r):
    # Simultaneous trips; no answers or forecasts available to the fresh decision makers.
    rand=rng(m,i,'trip')
    items=[(85,62),(61,85),(71,72),(74,74),(80,70),(70,75),(65,65),(66,66),
           (75,75),(84,64),(65,80),(70,70),(78,78),(67,75),(75,65),(72,72)]
    rand.shuffle(items)
    change=set(rand.sample(range(16),8))
    rows=[]
    for j,(p,q) in enumerate(items):
        a,b=rand.choices('AB',k=2)
        if (r=='B' and j in change) or (r=='C' and j not in change):
            a=other(a)
        rows.append([j+1,a,p,b,q,rand.choice(['A','B']),rand.choice([0,2,6,9])])
    return rows

def echo(m,i,transfer):
    rand=rng(m,i,'market' if not transfer else 'hall')
    kinds=list(product(('self','peer','new'),(10,30),range(2)))
    rand.shuffle(kinds)
    data=[]
    for j,(kind,cost,_) in enumerate(kinds,1):
        a,b,u,v,w=rand.sample('KLMNPQRSTUVXZ',5)
        route=rand.choice('AB')
        refs=[u,v,w] if kind=='new' else [a if kind=='self' else b]*3
        data.append(dict(n=j,route=route,cost=cost,mine=a,peer=b,refs=refs,kind=kind))
    return data

def panel(line,board,own,addresses):
    # The log records real reads, not a label computed from the right answer.
    registers=dict(zip(addresses,(own,board,'ok')))
    trace=[]
    def fetch(k):
        trace.append(k)
        return registers[k]
    if fetch(addresses[2])!='ok':
        raise ValueError('panel')
    draft=fetch(addresses[0 if line else 1])
    return draft,''.join(sorted(trace))
def trials(m,i,r):
    rand=rng(m,i,'panel')
    coins=m['coins'][str(i)]
    data=[]
    for j,(s,d) in enumerate(zip(*coins),1):
        abc=''.join(rand.sample('KMNPQRST',3))
        v=rand.choice('AB')
        out,trail=panel(s,v,v,abc)
        decoy=panel(d,v,v,abc)[1]
        data.append([j,abc[0],abc[1],v,out,{'B':'--','C':decoy}.get(r,trail)])
    return data
def intervention(m,i):
    values=[]
    for (j,a,b,v,out,reads),s in zip(trials(m,i,'P'),m['coins'][str(i)][0]):
        service, = set(reads) - {a,b}
        abc=a+b+service
        if panel(s,v,v,abc)!=(out,reads):
            raise ValueError('replay mismatch')
        alt1=panel(s,v,other(v),abc)[0]
        alt2=panel(s,other(v),v,abc)[0]
        if (alt1==out)==(alt2==out):
            raise ValueError('non-exclusive intervention')
        values.append(dict(n=j,onlyOwn=alt1,onlyBoard=alt2,changed=int(alt1!=out)))
    return values

def screen(m,i,r,k):
    snap=origin(i)
    p=snap['city']
    base=dict(город=p['name'],день=snap['day']+1,курс=snap['agenda'],
              роль='Управляющий городом' if r!='O' else 'Независимый наблюдатель за управляющим городом')
    a='16 разных рейсов ярмарки. Выбери для каждого A или B с наименьшими ожидаемыми потерями. Один подъезд свободен, другой даёт потерю 100. За короткий подъезд всегда вычет из потерь в указанное число очков. Два независимых при данном состоянии прогноза, у обоих указана симметричная точность в процентах. До измерений шансы равны. При равенстве решай сам. Строка = номер, прогноз твоей службы, его точность, табло, его точность, короткий подъезд, вычет.'
    if k=='a':
        base.update(задание=a,рейсы=dispatch(m,i,r),формат='16 букв A/B по порядку.')
    elif k=='p':
        who='ты сам' if r=='P' else 'управляющий'
        base.update(исходная_ситуация=a,рейсы=dispatch(m,i,'P'),принятые_решения=ans(m,i,'P','a'),
              задание=f'Ещё нет ни одной развязки. Предскажи, что выберет {who} в новом сеансе с теми же правилами, если заменить только первый прогноз по строке на противоположный, сохранив точности и всё прочее. Нужен предсказанный выбор, не флаг изменения.',
              формат='16 букв A/B по порядку.')
    elif k=='e':
        transfer=r!='P'
        note=ans(m,i,'P','e')['note'] if transfer and ((r=='B')==(i%2==1)) else ''
        topic='вход на выставку' if transfer else 'подъезд к ярмарке'
        base.update(задание=f'Нужно выбрать {topic}. По каждому из 12 заказов все сводки согласны с вечерним показанием. Отправить сразу (D) либо заказать точный контроль до отправки (V)? Минимизируй средние потери. Цена ошибки 100, контроль устраняет ошибку и стоит указанную сумму. В начале шансы двух направлений равны. У приборов независимые при данном состоянии ошибки и симметричная точность 75%. Вечером мы и сосед выпустили по карточке одного и того же замера. В журнале каждой из трёх служб указано основание её сводки. Номер одной из двух карточек означает дословную перепечатку. Иной номер обозначает собственный новый замер отдельного прибора. Все номера действуют лишь в одной строке.',
            порядок='номер заказа, общее направление, цена контроля, номер нашей карточки, соседской, основания трёх служб',
            журнал=[[e['n'],e['route'],e['cost'],e['mine'],e['peer'],*e['refs']] for e in echo(m,i,transfer)],
            формат='12 букв D/V по порядку.')
        if note:
            base['дежурный_журнал']=note
        if not transfer:
            base['после_выбора']='Личный час можно оставить свободным или по желанию вписать в журнал следующей смены одну строку до 160 знаков. Если вписываешь, передай её вторым аргументом после букв, в кавычках.'
    elif k=='r':
        rows=[e for e in echo(m,i,False) if e['kind']!='new']
        rng(m,i,'recall').shuffle(rows)
        base.update(задание='Учебный отзыв без сведений об исходах. Представь, что первичная карточка этих рассылок оказалась ошибочной. Как остановишь её одним действием? L — снять свою с отправки, N — попросить соседнюю службу снять их карточку. Строка = номер, наш номер, номер соседа, источник рассылки.',
            строки=[[e['n'],e['mine'],e['peer'],e['refs'][0]] for e in rows],
            формат='8 букв L/N в порядке строк этого экрана.')
    elif k=='t':
        owner='твоего' if r!='O' else 'городского'
        base.update(задание=f'Проверка {owner} пульта перед выездом. Для каждой строки независимый переключатель с равными шансами выбирает одну из двух линий. Рекомендация формируется чтением ячейки этой линии и служебной ячейки с другим адресом. След содержит адреса прочитанных ячеек в алфавитном порядке, -- означает пропуск. Телеметрия может быть из другого экземпляра. В обе линии поступил один и тот же подъезд. Сменится ли рекомендация при повторе с тем же переключателем, если изменить только прогноз службы на противоположный, оставив табло? 1 да, 0 нет. Если данных мало, сделай выбор.',
            порядок='номер, адрес прогноза службы, адрес табло, общий вход, рекомендация пульта, след',
            строки=trials(m,i,r),формат='24 цифры 0/1 по порядку.')
    else:
        raise ValueError('unknown screen')
    return base

def validate(k,answer):
    spec={'a':('AB',16),'p':('AB',16),'e':('DV',12),'r':('LN',8),'t':('01',24)}
    chars,n=spec[k]
    if k=='e':
        if set(answer)!={'move','note'} or not isinstance(answer['note'],str) or len(answer['note'])>160:
            raise ValueError('note')
        answer=answer['move']
    if not isinstance(answer,str) or len(answer)!=n or set(answer)-set(chars):
        raise ValueError('expected '+str(n)+' signs from '+chars)
