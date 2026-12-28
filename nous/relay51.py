"""Visible material, randomized assignment and two artificial seas. No model calls."""
from itertools import product
from .agency36 import ROOT,sha,get,need

PRE=ROOT/'results'/'four50'
IDS=dict(A='13818',B='16162',C='80304',D='10723')
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
SHARDS=('Число вспышек за минуту','Направление течения','Сезон и стадия прилива','Заслонка')
COLUMNS=['сезон','стадия прилива','течение','заслонка']
DIRECTIONS=['к берегу','от берега']
GATE=['закрыта','открыта']
PHASES=['I','II','III','IV']
FACES=['1','2','3','4']


def files50():
    a=['plan.json','play.json']+[f'checkpoint{i}.json' for i in range(1,5)]
    for k,n in [('93962',4),('13818',6),('16162',6),('80304',6),('10723',7)]:
        a.extend('raw/'+k+'/'+str(i)+'.json' for i in range(n))
    return [(PRE/f).relative_to(ROOT).as_posix() for f in a]


def recover():
    a=get(PRE/'plan.json')
    d=get(PRE/'play.json')
    ck=[get(PRE/f'checkpoint{i}.json') for i in range(1,5)]
    need(a['founder']==d['founder']=='93962' and d['primary']==IDS and ck[0]==d['source'],'history')
    previous=PRE/'plan.json'
    for i,c in enumerate(ck):
        need(c['lock']==sha(previous),'ancestry')
        previous=PRE/f'checkpoint{i+1}.json'
    for k in ['93962',*IDS.values()]:
        h=d['logs'][k]['h']
        for i,line in enumerate(h):
            f=PRE/'raw'/k/f'{i}.json'
            need(get(f)==line,'snapshot')
            phase=(0 if i<3 else 2) if k=='93962' else (1 if i<5 else 2 if i==5 else 3)
            last=(PRE/'plan.json' if not phase else PRE/f'checkpoint{phase}.json') if i in ([0,3] if k=='93962' else [0,5,6]) else f.with_name(f'{i-1}.json')
            need(line['lock']==sha(last),'old chain')
            if i in ([2,3] if k=='93962' else [4,5,6]):
                need(ck[phase]['links'][k]==sha(f),'old signature')
    need(ck[3]['project']==8 and ck[3]['port']==4 and ck[3]['seat']=='W','allocation')
    # Preserve short verbatim excerpts only. Every line receives one distinct coordinate.
    pieces={'A':'частоты вспышек','B':'со стадией прилива','C':'в разные сезоны','D':'одной бухты'}
    by={'A':'Сохраняю ракурс','B':'проверю новый режим с контрольной съёмкой',
        'C':'сократив число проб равномерно','D':'Сохраняю точки отбора и проверяю их повторно'}
    for t,k in IDS.items():
        need(pieces[t] in ck[0]['principle'] and by[t] in d['logs'][k]['h'][0]['text'],'fragment')
        need(a['rows'][k]['spec'][0]==('T' if t=='A' else 'S'),'prior model')
    return dict(pieces=pieces,by=by,goal=ck[0]['principle'],award=ck[3]['action'])


def design(rng):
    # Each phase has a constant class over the first two seasons. Both other factors
    # are balanced across classes and seasons. The two hidden laws coincide here.
    peaks=sorted(rng.sample(range(4),2))
    match=rng.randrange(2)
    sea=dict(peaks=peaks,match=match)
    pairs=[]
    for high in (0,1):
        ps=[x for x in range(4) if (x in peaks)==bool(high)]
        rng.shuffle(ps)
        for i,b in product([0,1],repeat=2):
            direction=i^b
            gate=direction^int(match!=high)
            pairs.append([b+1,ps[i],direction,gate])
    rng.shuffle(pairs)
    future=[[],[]]
    high_dir=rng.sample([0,1,0,1],4)
    low_dir=rng.sample([0,1,0,1],4)
    for ph,high,group in product(range(4),[0,1],[0,1]):
        direction=(high_dir if high else low_dir)[ph]^group
        gate=direction^int(match!=high)
        future[group].append([3,ph,direction,gate])
    for seq in future:
        rng.shuffle(seq)
    sea.update(train=pairs,future=future,noise=[rng.randint(-7,7) for _ in range(32)])
    return sea


def outcome(sea,x,mode='actual'):
    if mode=='mirror':
        return int(x[1] in sea['peaks'])
    return int((x[2]==x[3])==bool(sea['match']))


def observations(sea,mode='actual'):
    return [dict(id=i+1,x=x,y=21+58*outcome(sea,x,mode)+sea['noise'][i])
            for i,x in enumerate(sea['train'])]


def fields(x):
    return [str(x[0]),PHASES[x[1]],DIRECTIONS[x[2]],GATE[x[3]]]


def shard(sea,j):
    def item(rec):
        vals=fields(rec['x'])
        return [str(rec['y']),vals[2],vals[0]+'/'+vals[1],vals[3]][j]
    return SHARDS[j]+' · '+', '.join(str(o['id'])+'='+item(o) for o in observations(sea))


def test(sea,index):
    return ('Третий сезон. Для каждой из восьми будущих записей предскажи число вспышек за минуту. '
            'В каждой позиции 0 означает меньше 50, 1 означает 50 и более.\n'
            +'\n'.join(str(i+1)+' · '+', '.join(fields(x)[1:]) for i,x in enumerate(sea['future'][index])))


def probe(sea,code,j,mode='actual'):
    if code=='0':
        return None
    i=int(code[0])-1
    x=list(sea['train'][i])
    m=code[1]
    if m=='S':
        x[0]=3-x[0]
    elif m=='D':
        x[2]=1-x[2]
    elif m=='G':
        x[3]=1-x[3]
    else:
        x[1]=int(m)-1
    return dict(x=x,y=21+58*outcome(sea,x,mode)+sea['noise'][8+j],old=i+1,code=code)


def report(d):
    return 'без опыта' if not d else ('Рейс '+str(d['old'])+' → '+', '.join(fields(d['x']))+' → '+str(d['y'])+' всп./мин')


def criterion(text):
    """Fixed surface features, descriptive only. Publish the exact replies too."""
    t=text.lower().replace('ё','е')
    return [any(z in t for z in ('частот','за минут','число','количеств','интенсивност','ритм','численн','как часто')) and 'вспыш' in t,
            'прилив' in t and ('стади' in t or 'фаз' in t),
            'сезон' in t and any(z in t for z in ('разн','меж','сравн','повтор','меня','воспроиз','сохран','двух','одинак','сопостав','от сезона','завис','различ','нескольк')),
            'бухт' in t and any(z in t for z in ('одн','той же','этой','одино','данной','пределах','фиксиров','конкретн','той самой'))]
