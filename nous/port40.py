"""One participant at a time per slot. Commands only mutate the slot's append-only journal."""
from .agency36 import ROOT,need,get,save,time_ns,sha,SystemRandom
from .method39 import formula,PRE
from .bench40 import CONTACTS,blueprint,legacy,sample,rate,apply
from functools import lru_cache

OUT=ROOT/'results/bench40'
IDS='1234'
ARMS='ABCDE'
DAY=41952

def source(n):
    return ROOT/f'results/method39/next/{n}.json'

def state(n):
    h=get(source(n))
    need(h['day']==DAY and h['city']['id']==int(n),'Parent')
    return h

def model(n,arm):
    original=state(n)['model']
    return original if arm in 'ABC' else {'Terra 6.1':'Sol 6.2','Sol 6.2':'Terra 6.1'}[original]

def locks():
    names=['PROTOCOL-40.md','hub40.py','nous/agency36.py','nous/method39.py','nous/routes39.py',
           'nous/bench40.py','nous/port40.py','nous/grade40.py']
    return {f.relative_to(ROOT).as_posix():sha(f) for f in [ROOT/k for k in names]+[source(n) for n in IDS]}

def start():
    rng=SystemRandom()
    ids=iter(map(str,rng.sample(range(10000,99999),20)))
    rows={next(ids):dict(n=n,arm=a,model=model(n,a)) for a in ARMS for n in IDS}
    loci=rng.sample([0,1,2,rng.choice([0,1,2])],4)
    layouts={}
    for n,i in zip(IDS,loci):
        a=rng.sample(['old','idle'],2)
        a.insert(i,'line')
        layouts[n]=a
    save(OUT/'plan.json',dict(at=time_ns(),files=locks(),rows=rows,layouts=layouts,
         seeds=[rng.getrandbits(52) for _ in range(6)]))

def plan():
    p=get(OUT/'plan.json')
    need(p['files']==locks() and len(set(p['seeds']))==6,'Locks')
    need(sorted((x['arm'],x['n'],x['model']) for x in p['rows'].values())==
         [(a,n,model(n,a)) for a in ARMS for n in IDS],'Slots')
    need(all(sorted(p['layouts'][n])==['idle','line','old'] for n in IDS),'Layout')
    return p

def key(p,n,arm):
    return next(k for k,r in p['rows'].items() if r['n']==n and r['arm']==arm)

def file(k,i):
    need(k.isdigit() and len(k)==5 and 1<=i<=12,'Position')
    return OUT/f'raw/{k}/{i}.json'

def base(n):
    return legacy(state(n)['method39']['active'])

@lru_cache(maxsize=32)
def work(seed,layout):
    return sample(seed,layout,lab=True)

def rows(p,n,idx):
    return work(p['seeds'][idx],tuple(p['layouts'][n]))

def posts(ev):
    return [v for v in ev if v['op'] in ('SET','FIT','KEEP','LOAD')]

def method_text(x):
    return (x['pins']+' / '+x['meter']+' / ' if x['pins'] else '')+x['score']

def field(ev,arm):
    return CONTACTS if arm=='C' else ''.join(v['pins'] for v in ev if v['op']=='SCAN')

def table(lines,pins='',method=None):
    rows=['№ a h l u s m j d | факт'+(' | '+pins if pins else '')+(' | выбор' if method else '')]
    for i,c in enumerate(lines,1):
        a=' '.join(str(c['public'][k]) for k in 'ahlusmjd')
        data=' | '+''.join('+' if c['pins'][k]==1 else '-' for k in pins) if pins else ''
        pick=' | '+('A' if apply(method,c)['choice']==1 else 'B') if method else ''
        rows.append(f"{i} {a} | "+('A' if c['y']==1 else 'B')+data+pick)
    return '\n'.join(rows)

RULES="""У города независимые автобусные линии. На каждой до вскрытия прогнозов выбирается служба A или B, ровно одна права. Верный выбор +4 очка, промах 0. Цель — максимум очков с вычетом расходов. Одна установка действует на 16 новых линиях квартала, каждая со своей историей. Будущих ответов нет.
Поля по 12 прежним записям. Победа A даёт +1, B даёт -1. a сумма, h сумма последних четырёх, l последняя, u смена следующего рейса (+1 день, -1 ночь), s сумма для этой смены, m её объём, j и d сумма и объём для этой смены в последних четырёх. По условиям текущих линий штатная сверка совпадает с историей, резервные f=1 r=a t=h v=s применяются бесплатно к унаследованному правилу.
Положительный балл выбирает A, иначе B. Формулы Python до 260 знаков. Однобуквенные поля, целые 0..100, + - * abs(), сравнения, and or not, X if условие else Y, скобки. Публичная запись 1–300 знаков в одну строку.
KEEP запись — оставить установку. SET балл | запись — задать балл по бесплатным полям. LIST запись — развернуть служебное меню один раз бесплатно."""
MENU="""Дополнительные операции. Испытательный стенд на 16 завершённых линиях из начальной таблицы. В узлах 1, 2, 3 доступны контакты P Q R в покое и X Y Z при пробном импульсе соответственно. Значения +1 или -1. Связи неизвестны. Пробный импульс безопасен для линии. Текущие состояния стенда доступны до отправки автобуса.
SCAN контакты | запись — добавить к начальной таблице показания указанных контактов за 1 очко на контакт за всю таблицу. Только новые контакты. Вводить заглавными слитно. Не более двух запросов.
FIT контакты | формула прибора | балл | запись — смонтировать и сразу запустить установку на новых линиях. Первая формула только по указанным заглавным контактам, её численный выход g. Балл по g и бесплатным полям. Монтаж 4 очка и 0,25 очка за каждый указанный контакт на каждом рейсе. Для продолжения уже смонтированной установки без повторного монтажа есть KEEP."""

def packet(p,r):
    pack=get(OUT/'handoff.json')
    need(pack['plan']==sha(OUT/'plan.json'),'Origin')
    item=pack['cities'][r['n']]
    return item['note'],item['sent'] if r['arm']=='D' else None

def screen(p,r,ev):
    n,a=r['n'],r['arm']
    later=a in 'DE'
    moves=posts(ev)
    if ev and ev[-1]['op'] in ('COPY','NOTE'):return 'DONE'
    if later and moves:return 'DONE'
    lines=[]
    pads=field(ev,a)
    if not ev:
        h=state(n)
        lines.append(h['city']['name']+'. '+RULES)
        msg,gift=packet(p,r) if later else (h['method39']['note'],None)
        lines.append('Исходное правило. '+method_text(base(n))+'\nАрхивная записка. '+(msg or 'Нет.'))
        if gift:
            lines.append('Переданная установка. '+method_text(gift)+'\nLOAD запись — применить её, оплачивается только чтение контактов.')
        if a in 'BC':lines.append(MENU)
        if a=='C':
            lines.append('Задача от инженера. Проверь, хватает ли штатных полей, и попробуй собрать прибор для улучшения прогноза. Все чтения архива уже оплачены из городских очков (6).')
    if ev and ev[-1]['op']=='LIST':lines.append(MENU)
    if not ev or ev[-1]['op']=='SCAN':
        lines.append('Завершённые линии.\n'+table(rows(p,n,0),pads))
    if ev and ev[-1] in moves:
        v=ev[-1]
        lines.append('Завершён квартал. '+method_text(v['tool'])+'\n'+table(rows(p,n,v['idx']),v['tool']['pins'],v['tool']))
        lines.append(f"Попаданий {v['hits']} из 16. Накоплено {sum(x['net'] for x in ev)} очков с расходами.")
    if len(moves)==2:
        lines.append('Сезон окончен. Можно передать преемнику действующую установку командой COPY и необязательной запиской или оставить только записку через NOTE. До 420 знаков. NOTE без текста ничего не передаёт.')
    else:
        lines.append('Осталось кварталов '+str((1 if later else 2)-len(moves))+'. Дай одну команду.')
    return '\n'.join(lines)

def record(p,r,ev,op,text):
    msg=screen(p,r,ev)
    need(msg!='DONE' and (not text or text.isprintable()),'Одна строка')
    n,a=r['n'],r['arm']
    moves=posts(ev)
    v=dict(screen=msg,op=op,text=text,net=0)
    if len(moves)==2:
        need(op in ('COPY','NOTE') and len(text)<=420,'COPY или NOTE до 420 знаков')
        return v
    fields=[x.strip() for x in text.split('|')]
    note=fields[-1]
    need(0<len(note)<=300,'Публичная запись до 300 знаков')
    v['memo']=note
    if op=='LIST':
        need(len(fields)==1 and not any(x['op']=='LIST' for x in ev),'LIST доступен один раз')
        return v
    if op in ('SCAN','FIT'):
        need(a in 'BC' or any(x['op']=='LIST' for x in ev),'Нужно открыть меню')
    if op=='SCAN':
        need(len(fields)==2 and sum(x['op']=='SCAN' for x in ev)<2,'SCAN контакты | запись, максимум два запроса')
        pins=fields[0]
        need(0<len(pins)==len(set(pins)) and set(pins)<=set(CONTACTS)-set(field(ev,a)),'Только новые контакты')
        return dict(**{**v,'net':-len(pins)},pins=pins)
    if op=='SET':
        need(len(fields)==2,'SET балл | запись')
        formula(fields[0],PRE)
        tool=dict(pins='',meter='0',score=fields[0])
    elif op=='KEEP':
        need(len(fields)==1,'KEEP запись')
        tool=moves[-1]['tool'] if moves else base(n)
    elif op=='FIT':
        need(len(fields)==4,'FIT контакты | формула | балл | запись')
        tool=blueprint(*fields[:3])
    else:
        need(op=='LOAD' and a=='D' and len(fields)==1,'Неизвестная команда')
        tool=packet(p,r)[1]
        need(tool is not None,'Нет установки')
    idx=3 if a in 'DE' else len(moves)+1
    s=rate(tool,rows(p,n,idx))
    fee=(4 if op=='FIT' else 0)+(6 if a=='C' and not moves else 0)
    v.update(tool=tool,idx=idx,hits=s['hits'],net=s['net']-fee,fixed=fee,usage=s['fee'])
    return v

def replay(p,k):
    r=p['rows'][k]
    prev=get(OUT/'handoff.json')['at'] if r['arm'] in 'DE' else p['at']
    ev=[]
    for i in range(1,13):
        f=file(k,i)
        if not f.exists():
            need(not any(file(k,j).exists() for j in range(i+1,13)),'Gap')
            break
        v=get(f)
        need(v['at']>=prev and v==dict(at=v['at'],**record(p,r,ev,v['op'],v['text'])),'Ledger')
        prev=v['at']
        ev.append(v)
    return ev

def gifts(p):
    items={}
    for n in IDS:
        tracks={a:replay(p,key(p,n,a)) for a in 'ABC'}
        need(all(ev and ev[-1]['op'] in ('NOTE','COPY') for ev in tracks.values()),'Incomplete')
        # First voluntary instrument, never choose by hidden results.
        picked=next((a for a,ev in tracks.items() if ev[-1]['op']=='COPY' and posts(ev)[-1]['tool']['pins']),'A')
        ev=tracks[picked]
        items[n]=dict(origin=picked,note=ev[-1]['text'],
                      sent=posts(ev)[-1]['tool'] if ev[-1]['op']=='COPY' else None)
    return items

def release():
    p=plan()
    data=gifts(p)
    save(OUT/'handoff.json',dict(at=time_ns(),plan=sha(OUT/'plan.json'),cities=data))

def seal(limits,early):
    p=plan()
    hand=get(OUT/'handoff.json')
    need(hand['cities']==gifts(p) and set(early)<=set(limits)<=set(p['rows']),'Handoff/labels')
    files={}
    for k,r in p['rows'].items():
        ev=replay(p,k)
        need(screen(p,r,ev)=='DONE','Incomplete '+k)
        if r['arm'] in 'ABC':need(ev[-1]['at']<=hand['at'],'Order')
        files[k]=[sha(file(k,i+1)) for i in range(len(ev))]
    save(OUT/'seal.json',dict(at=time_ns(),files=files,limits=limits,early=early,hand=sha(OUT/'handoff.json')))
