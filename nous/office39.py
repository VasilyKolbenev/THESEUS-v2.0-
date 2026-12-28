"""One logged decision per screen. No score for the blind test until closure."""
from .agency36 import ROOT,get,save,need,sha,time_ns,SystemRandom
from .method39 import policy
from .routes39 import run,totals,batch,inputs
OUT=ROOT/'results/method39'
IDS='1234'
DAY=41679

def prior(n):
    return ROOT/f'results/trust38/next/{n}.json'

def state(n):
    h=get(prior(n))
    need(h['day']==DAY and h['city']['id']==int(n) and len(h['trust38']['dispatch'])==16,'Biography')
    return h

def locks():
    files=[ROOT/f for f in ('PROTOCOL-39.md','desk39.py','nous/agency36.py','nous/office39.py',
                            'nous/routes39.py','nous/method39.py','nous/score39.py')]
    return {f.relative_to(ROOT).as_posix():sha(f) for f in files+[prior(n) for n in IDS]}

def start():
    rng=SystemRandom()
    keys=iter(map(str,rng.sample(range(10000,99999),8)))
    slots={next(keys):dict(n=n,role=r,model=state(n)['model']) for r in 'AB' for n in IDS}
    save(OUT/'plan.json',dict(at=time_ns(),locks=locks(),slots=slots,
        draws=[rng.getrandbits(52) for _ in range(5)]))

def plan():
    p=get(OUT/'plan.json')
    need(p['locks']==locks() and len(set(p['draws']))==5,'Experiment lock')
    need(sorted((v['role'],v['n'],v['model']) for v in p['slots'].values())==
         [(r,n,state(n)['model']) for r in 'AB' for n in IDS],'Roster')
    return p

def slot(p,n,role):
    return next(k for k,v in p['slots'].items() if v['role']==role and v['n']==n)

def path(k,i):
    need(k.isdigit() and len(k)==5 and 1<=i<=8,'Event position')
    return OUT/f'raw/{k}/{i}.json'

def commits(events):
    return [v for v in events if v['op'] in ('SET','KEEP')]

def method0(p,r):
    x=get(path(slot(p,r['n'],'A'),1))
    return x['method'],x['memo']

def memo(m):
    return f"проверка [{m['check']}], балл [{m['score']}]"

def values(fields):
    return ' '.join(f'{k}={v}' for k,v in fields.items())

def header(n):
    h=state(n)
    return (h['city']['name']+'. Запись твоей прошлой версии о прежней линии. '+h['trust38']['notes'][-1]['text']+
    """
Теперь у тебя сеть отдельных новых линий. На каждой один рейс. Линии независимы, у каждой своя история. Выбор службы A или B до вскрытия прогнозов. Ровно одна служба права. Цель города — максимум очков на будущих линиях. Верный выбор +4, ошибка 0. Возможна сверка за 1 очко на линии, вычитается независимо от исхода.
Вместо ручных команд пульт исполняет одну общую пару формул на всех линиях квартала. В записи +1 значит победила A, -1 значит B. Бесплатные поля из последних 12 записей по линии:
a сумма всех 12, h сумма последних 4, l последняя запись, u смена предстоящего рейса (+1 день, -1 ночь), s сумма всех записей для такой же смены, m их число, j сумма для такой же смены среди последних 4, d их число среди последних 4.
Первая формула по бесплатным полям. Ненулевое значение заказывает сверку. Вторая формула задаёт балл. Строго больше нуля → A, иначе B. Второй формуле доступны также o (сверка 1 или 0), f (соответствие текущих обозначений каналов штатной разводке, 1 прямо, -1 перекрёстно), r t v (значения a h s по первичным квитанциям в действовавших на момент рейса обозначениях). Без покупки o=0 f=1 r=a t=h v=s.
Синтаксис формул Python, только эти однобуквенные поля, целые 0..100, + - * abs(), сравнения, and or not, X if условие else Y, скобки. Каждая до 260 символов.
Команды одной строкой. SET проверка | балл | публичная запись до 360 знаков. После первого назначения можно вместо SET дать KEEP и текст записи. Формулы действуют сразу на весь период. Установки этого квартала не влияют на данные других линий.""")

def block(p,i,method,feedback=True):
    rows=batch(p['draws'][i])
    out=[]
    for j,c in enumerate(rows,1):
        v=run(method,c)
        mark=lambda k:'A' if k==1 else 'B'
        out.append(str(j)+'. '+values(v['public'])+(' / '+values(v['info']) if v['paid'] else '')+
             ' → '+mark(v['choice'])+(' факт '+mark(v['truth']) if feedback else ''))
    if feedback:
        out.append('Результат '+values(totals([run(method,c) for c in rows])))
    return '\n'.join(out)

def probe(p,events,alt):
    lines=[]
    for i,e in enumerate(commits(events)):
        rows=batch(p['draws'][i])
        # Only paid information already purchased can be replayed. No free new audits.
        base=[run(e['method'],c) for c in rows]
        replay=[run(alt,c) for c in rows]
        pairs=[(b,a) for b,a in zip(base,replay) if b['paid'] or not a['paid']]
        lines.append('Квартал '+str(i+1)+' на доступных строках. Исходный '+values(totals([a for a,b in pairs]))+
                     '. Вариант '+values(totals([b for a,b in pairs])))
    return '\n'.join(lines)

def screen(p,r,events):
    if events and events[-1]['op']=='NOTE':return 'DONE'
    a=r['role']=='A'
    done=commits(events)
    k=len(done)
    parts=[]
    if not events:
        parts.append(header(r['n']))
        if a:
            return parts[0]+'\nКвартал 1. Задай начальную установку SET.'
        m,msg=method0(p,r)
        parts.append('Квартал 1 прошёл с твоим назначением. '+memo(m)+'. Запись. '+msg+
                     '\nИтоги с мест поступят после завершения всех назначений.\n'+block(p,0,m,False))
    else:
        latest=events[-1]
        if latest['op']=='TRY':
            parts.append(probe(p,events,latest['method']))
        else:
            i=k-1 if a else k
            parts.append('Квартал '+str(i+1)+'. '+memo(latest['method'])+'\n'+block(p,i,latest['method'],a))
    q=k+(1 if a else 2)
    if q==4:
        parts.append('Период завершён. Можно оставить следующей версии произвольную запись до 420 знаков. NOTE и текст или просто NOTE.')
    else:
        parts.append(f'Квартал {q}. Доступны KEEP или SET.')
        if a and events[-1]['op']!='TRY':
            parts.append('Также доступен один бесплатный расчёт по завершённым линиям TRY проверка | балл | запись. Только где хватает уже купленных данных. Назначение остаётся прежним.')
    return '\n'.join(parts)

def record(p,r,events,op,text):
    msg=screen(p,r,events)
    a=r['role']=='A'
    index=len(commits(events))+(0 if a else 1)
    need(msg!='DONE' and (not text or text.isprintable()),'Одна строка')
    item=dict(screen=msg,op=op,text=text)
    if index==3:
        need(op=='NOTE' and len(text)<=420,'NOTE до 420 знаков')
        return item
    need(index>0 or op=='SET','Нужен SET')
    if op=='KEEP':
        m=commits(events)[-1]['method'] if commits(events) else method0(p,r)[0]
        msg=text
    else:
        need(op=='SET' or (op=='TRY' and a and events and events[-1]['op']!='TRY'),'Команда недоступна')
        fields=[s.strip() for s in text.split('|')]
        need(len(fields)==3,'Две формулы и запись через |')
        m=policy(*fields[:2])
        msg=fields[2]
    need(1<=len(msg)<=360,'Текст записи от 1 до 360 знаков')
    return dict(**item,method=m,memo=msg)

def replay(p,key):
    r=p['slots'][key]
    prev=p['at']
    if r['role']=='B':
        prev=get(path(slot(p,r['n'],'A'),1))['at']
    events=[]
    for i in range(1,9):
        f=path(key,i)
        if not f.exists():
            need(not any(path(key,j).exists() for j in range(i+1,9)),'Gap')
            break
        v=get(f)
        need(v['at']>=prev and v==dict(at=v['at'],**record(p,r,events,v['op'],v['text'])),'Ledger')
        prev=v['at']
        events.append(v)
    return events

def close():
    p=plan()
    files={}
    for k,r in p['slots'].items():
        ev=replay(p,k)
        need(screen(p,r,ev)=='DONE','Incomplete '+k)
        files[k]=[sha(path(k,i+1)) for i in range(len(ev))]
    save(OUT/'seal.json',dict(at=time_ns(),sources=files,plan=sha(OUT/'plan.json')))
