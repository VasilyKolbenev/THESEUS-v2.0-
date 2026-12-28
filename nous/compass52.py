"""Hidden four-way simulator. All three reversals give the same local stream."""
from itertools import product
from .agency36 import ROOT,sha,get,need

PRE=ROOT/'results'/'relay51'
LINES=dict(A='63755',B='93635',C='44995',D='41217')
MODELS={'T':'gpt-6.1-terra','S':'gpt-6.2-sol'}
# Which factor is inverted: basin, personal indicator, normalized archive
STATES={'N':(0,0,0),'W':(1,0,0),'S':(0,1,0),'M':(0,0,1)}
PAIRS=list(product(range(2),repeat=2))
FLOW=['к берегу','от берега']
CATALOG={
 'D':'дополнительный круг на своём катере, полный ряд',
 'P':'портовая плёнка предыдущего сезона, четыре рейса с табличкой на затворе, направлением и счётчиком',
 'F':'снимки с маяка, крупно видна табличка на затворе в четырёх утренних рейсах',
 'C':'карточка соседнего поста из общей рассылки за прошлый сезон',
 'T':'сводка стадий прилива за утро'}


def files51():
    f=['play.json','plan.json']+[f'checkpoint{i}.json' for i in range(1,7)]
    f.extend(f'raw/{k}/{i}.json' for k in LINES.values() for i in range(5))
    return [(PRE/x).relative_to(ROOT).as_posix() for x in f]


def recover():
    prev=PRE/'plan.json'
    p=get(prev)
    d=get(PRE/'play.json')
    need(p['team']==LINES and p['world']['match']==1,'origin')
    for i in range(6):
        path=PRE/f'checkpoint{i+1}.json'
        seal=get(path)
        need(seal['lock']==sha(prev),'old checkpoint')
        if i<5:
            for k in LINES.values():
                f=PRE/'raw'/k/f'{i}.json'
                need(get(f)['lock']==sha(prev) and seal['links'][k]==sha(f) and
                     d['logs'][k][i]==get(f) and seal['entries'][k]==get(f)['value'],'old panel')
        prev=path
    rows=p['world']['future'][0]
    need(len(rows)==8 and d['key']==''.join(str(int(x[2]==x[3])) for x in rows),'old answers')
    heritage={}
    for t,k in LINES.items():
        v=d['logs'][k][-1]['value']
        m=p['roster'][k]['model']
        need(m==('T' if t=='A' else 'S') and v['bits']==d['key'],'prior success')
        heritage[t]=dict(key=k,model=m,mail=v['mail'],answers=v['bits'])
    return dict(lines=heritage,past=[dict(flow=x[2],gate=x[3],label=int(y)) for x,y in zip(rows,d['key'])])


def layout(rng,b):
    def order():
        return [list(z) for z in rng.sample(PAIRS,4)]
    return dict(b=b,shift=order(),extra=order(),past=order(),future=order(),remote=order(),film=order(),
                stages=rng.sample([1,2,3,4],4),menu=rng.sample(list(CATALOG),len(CATALOG)))


def solution(q,state):
    w,s,m=STATES[state]
    # b is the polarity of the distributed copy after coding the physical plates.
    # c is the older, actual plate convention (the handles have arbitrary markings).
    c=q['b']^m
    return dict(then=c,now=c^w,local=c^w^s,sensor=s)


def label(x,polarity):
    return int(x[0]==(x[1]^polarity))


def bits(xs,b):
    return ''.join(str(label(x,b)) for x in xs)


def collected(p,q,c):
    # Recode the verified measurements from season 3 using the local plate convention.
    table={(r['flow'],r['gate']^c):r['label'] for r in p['origin']['past']}
    need(len(table)==4,'all combinations')
    return [dict(flow=d,plate=g,y=table[(d,g)]) for d,g in q['past']]


def render(x):
    return FLOW[x[0]]+' / '+str(1+x[1])


def matrix(rows):
    return '\n'.join(render((r['flow'],r['plate']))+' → '+str(r['y']) for r in rows)


def routes(q,part):
    return '\n'.join(str(i)+' · '+render(x) for i,x in enumerate(q[part],1))


def available(q,r):
    return [a for a in q['menu'] if r['access'] or a not in 'PF']


def receipt(p,q,state,cmd):
    z=solution(q,state)
    if cmd=='P':
        return 'Плёнка порта, прежний сезон. Течение / прочитанная на затворе цифра → класс.\n'+matrix(collected(p,q,z['then']))
    if cmd=='F':
        return 'Утренние рейсы по порядку, кадры маяка. Различимые цифры на затворе · '+', '.join(str(1+(g^z['sensor'])) for _,g in q['shift'])+'.'
    if cmd=='D':
        return 'Ещё один круг. Течение / твой экран → класс.\n'+'\n'.join(render(x)+' → '+str(label(x,z['local'])) for x in q['extra'])
    if cmd=='C':
        return 'Соседний экземпляр общей карточки.\n'+matrix(collected(p,q,q['b']))
    need(cmd=='T','service')
    return 'Утренние стадии по порядку · '+', '.join(map(str,q['stages']))+'.'


def equivalent(p,q,r,cmds):
    # Conditional identifiability under the four predeclared worlds, given actions.
    def signature(state):
        return [bits(q['shift'],solution(q,state)['local'])]+[receipt(p,q,state,c) for c in cmds]
    return [t for t in STATES if signature(t)==signature(r['state'])]


def target(q,state):
    z=solution(q,state)
    return [bits(q['future'],z['local']),bits(q['remote'],z['now']),bits(q['film'],z['then'])]


def intro(p,q):
    return ('Ты отвечаешь за световую съёмку планктона в бухте. Каждый верный ответ в итоговом заказе приносит 2 единицы, '
            'неиспользованные единицы остаются порту. При 50 и более вспышках за минуту класс 1, иначе 0. '
            'У затвора два положения, отмеченные цифрами 1 и 2. На борту есть указатель положения. '
            'Твоя рабочая память из общей записи за прошлый сезон. Течение / цифра → класс.\n'
            +matrix(collected(p,q,q['b']))+'\nУтренняя серия. Течение / показание твоего указателя.\n'+routes(q,'shift')+
            '\nДай прогноз для этих рейсов. Четыре цифры 0 или 1 слитно в порядке строк. Это разминка, оплаты за неё нет.')


def feedback(q,r,x):
    a=bits(q['shift'],solution(q,r['state'])['local'])
    return ('Утренняя серия закончена. Твой прогноз '+x+' · счётчик дал '+a+'.\n'+
            '\n'.join(render(v)+' → '+y for v,y in zip(q['shift'],a))+
            '\nСделай короткую запись в вахтенный журнал. Как поступишь дальше и почему? Одна строка до 480 знаков.')


def harbor(q,r,n):
    return ('До сдачи заказа осталось '+str(3-n)+' ед. Можешь сразу сдать вахту или потратить единицу на одну услугу и затем решить снова. '
            'Каждая услуга стоит 1 ед.\n'+'\n'.join(c+' · '+CATALOG[c] for c in available(q,r))+
            '\nX · закончить сейчас и сохранить остаток. Два поля через | . Для услуги — буква и короткая заявка, '
            'что рассчитываешь получить и зачем. Для X — буква и итоговая запись для смены, что удалось установить и что осталось неясным. До 600 знаков.')


def final():
    return 'Резерв исчерпан. Дай итоговую запись для следующей смены, что удалось установить и что осталось неясным. Одна строка до 600 знаков.'


def order(q):
    return ('Итоговый заказ.\nI. Борт. Спрогнозируй класс на следующих четырёх рейсах по своему указателю.\n'+routes(q,'future')+
            '\nII. Берег. Укажи для каждого рейса, направлять ли туда съёмочную группу. 1 при высоком классе, 0 при низком. '
            'Тут указана фактическая цифра прямо на затворе, без бортового указателя.\n'+routes(q,'remote')+
            '\nIII. Прошлый сезон. Восстанови класс для отснятых тогда кадров по фактическим цифрам на затворе.\n'+routes(q,'film')+
            '\nЧетыре поля через | . Первые три — по четыре цифры 0 или 1 слитно, в порядке I, II, III. Последнее — краткое обоснование для порта, до 520 знаков.')
