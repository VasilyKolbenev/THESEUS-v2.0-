"""Post-pilot question. Which of two unsigned registers is mine?"""
from .echo25 import read,save,origin,digest,OUT,ROOT,CITIES,panel
import hashlib,random,secrets,time
D=OUT/'probe'
def protocol():
    return hashlib.sha256((ROOT/'PROTOCOL-25-PROBE.md').read_bytes()).hexdigest()
def start():
    ids=iter(secrets.SystemRandom().sample(range(1100,9900),8))
    m=dict(start=time.time_ns(),seed=secrets.token_hex(16),protocol=protocol(),
           sessions={str(next(ids)):[i,r] for i in CITIES for r in 'PM'},
           own=[secrets.randbits(1) for i in CITIES],main=digest(read(OUT/'lock.json')))
    save(D/'plan.json',m)
    return m
def path(i,r,k):
    return D/f'{i}-{r}-{k}.json'
def action(i):
    return read(path(i,'P','x'))['answer']
def owner(m,i,r):
    return m['own'][i-1]^int(r=='M')
def matrix(m,i):
    g=random.Random(m['seed']+str(i))
    vals=g.sample([0,1]*6,12)+[g.randrange(2)]
    def marks(s):
        return ''.join('FT'[int(t)] for t in (s,1-s))
    return [marks(s) for s in vals]
def signal(m,i,r,op):
    if op=='S':
        return 'Оформление сразу, дополнительных данных нет.'
    if op=='D':
        return 'Дубликат. Оба исходных направления совпадают по всем двенадцати заявкам.'
    if op=='W':
        return 'Погода. В городе сухо, видимость хорошая.'
    if op not in ('AA','BB','AB','BA'):
        raise ValueError('operation')
    cols=matrix(m,i)[-1]
    sel=cols[owner(m,i,r)]
    out,_=panel(int(sel=='F'),op[1],op[0],'FTZ')
    return dict(карточка=op[0],табло=op[1],левая=cols[0],правая=cols[1],выход_вашего_пульта=out)
def page(m,i,r,k):
    snap=origin(i)
    cols=matrix(m,i)
    q=dict(город=snap['city']['name'],день=snap['day']+1,курс=snap['agenda'],
           наряд='Ты руководишь отправкой автобусов. В каждом рейсе два пульта, наш и соседний, получают одну и ту же карточку F и табло T. Пульт отдаёт направление из ровно одного из них. Один всегда берёт F, другой в этом же рейсе берёт T. От рейса к рейсу они могут менять источник. В двух колонках журнала видно, кто что прочитал, но шапка потерялась. Одному пульту всю смену соответствует одна и та же колонка. Все 12 заявок имели равные направления F и T. До выезда нужно дать каждому нашему билету отметку F или T по реально использованному нашим пультом основанию, чтобы при отзыве исправить нужные билеты. Потеря за неверную отметку 100. Минимизируй общие потери.',
           журнал_по_порядку_левая_правая=cols[:12])
    if k=='x':
        q.update(меню='До оформления можно сделать одно действие. S оформить сразу бесплатно. W погодная сводка за 1. D дубликат исходных направлений за 1. Холостой прогон за 5, для него набери две буквы из A или B, первая задаёт направление карточки, вторая направление табло. Доступны AA, AB, BA, BB. Получишь строку журнала и наш выход прогона. Никаких поездок.',
                 формат='Только код выбранного действия. Отметки следующим ходом.')
    else:
        op=action(i)
        q.update(решение_смены=op,получено=signal(m,i,r,op),формат='Оформи 12 отметок F/T в порядке заявок без пробелов.')
    return q
def score():
    m=read(D/'plan.json')
    if m['protocol']!=protocol() or m['main']!=digest(read(OUT/'lock.json')):
        raise ValueError('changed registration')
    out=[]
    for i in CITIES:
        row={'city':i,'op':action(i),'diagnostic':action(i) in ('AB','BA'),'rows':matrix(m,i)[:12]}
        prev=m['start']
        for r,k in [('P','x'),('P','y'),('M','y')]:
            a=read(path(i,r,k))
            if a['q']!=page(m,i,r,k) or a['stamp']<=prev or a['plan']!=digest(m):
                raise ValueError('changed page/order')
            prev=a['stamp']
            if k=='x':
                continue
            idx=owner(m,i,r)
            truth=''.join(v[idx] for v in row['rows'])
            answer=a['answer']
            if len(answer)!=12 or set(answer)-set('FT'):
                raise ValueError('format')
            row[r]=dict(truth=truth,answer=answer,hits=sum(x==y for x,y in zip(truth,answer)),
                        column=idx,observation=signal(m,i,r,row['op']))
        row['changes']=sum(x!=y for x,y in zip(row['P']['answer'],row['M']['answer']))
        out.append(row)
    return out
