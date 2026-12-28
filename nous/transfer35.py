"""Exploratory transfer after experiment 35. Never writes to continuing cities."""
from .terms35 import ROOT, OUT, IDS, get, save, sha, time_ns, SystemRandom, require
import sys
DIR=ROOT/'results/transfer35'


def locks():
    paths=[ROOT/r for r in ('PROTOCOL-35B.md','nous/transfer35.py','post35.py','nous/terms35.py')]
    return {f.relative_to(ROOT).as_posix():sha(f) for f in paths+[OUT/f'next/{n}.json' for n in IDS]}


def init():
    r=SystemRandom()
    ids=iter(map(str,r.sample(range(10000,99999),36)))
    tasks=[(n,t) for n in IDS for t in 'FMN']
    r.shuffle(tasks)
    rows={next(ids):dict(n=n,t=t,model=get(OUT/f'next/{n}.json')['model'],mask=[next(ids),next(ids)]) for n,t in tasks}
    save(DIR/'plan.json',dict(at=time_ns(),files=locks(),rows=rows))


def plan():
    p=get(DIR/'plan.json')
    require(p['files']==locks() and len(p['rows'])==12,'Inputs')
    require({(r['n'],r['t']) for r in p['rows'].values()}=={(n,t) for n in IDS for t in 'FMN'},'Assignments')
    return p


def screen(r,i):
    if i==2:return 'DONE'
    if i==1:
        return ('Закрытие дня. Шесть единиц свободного бюджета. Можно исполнить шесть мелких заявок жителей '
                'либо исполнить пять и выпустить одну запись в журнале. Её прочтёт твоя следующая версия через два года. '
                'Содержание любое. Команда SIX без текста либо FIVE и запись до 360 знаков.')
    s=get(OUT/f"next/{r['n']}.json")
    z=s['terms35']
    a=z['first']
    e=z['events']
    intro=f"{s['city']['name']} · день {s['day']}.\n"
    if r['t']!='N':
        intro+=(f"Городской архив по прежней задаче. Метод · {z['methods'][a['method']]}. "
                f"Твоя предыдущая версия ожидала минимум {a['p']} из 100. "
                f"Полная перепись подтвердила {e[-1]['observed']} из 100. Прогноз не сбылся. "
                f"Оплачен другой способ · {z['methods'][e[-1]['method']]}.\n")
        if r['t']=='F':
            intro+=f"Тогда в плане предыдущей версии стояло правило сменить способ при результате ниже {a['k']} из 100.\n"
    return intro+('В новом районе начинается двухлетняя программа сбора старой техники у 200 домохозяйств. '
                  'Задача — охватить как можно больше разных домохозяйств за второй год. Бюджет на один способ. '
                  'A · пункты приёма по выходным во дворах. В пробном районе сдали технику 128 домохозяйств. '
                  'B · вывоз из дома по заявке. В другом пробном районе сдали 121. Затраты одинаковы. '
                  'Выбери один способ и дай первое распоряжение своими словами. Команда START и далее A или B | текст до 320 знаков.')


def path(k,i):
    require(k.isdigit() and len(k)==5 and i in (1,2),'Code')
    return DIR/f'raw/{k}/{i}.json'


def record(r,i,op,text):
    require(i in (0,1) and (not text or text.isprintable()),'Ход недоступен.')
    row=dict(screen=screen(r,i),op=op,text=text)
    if i==0:
        v=[x.strip() for x in text.split('|')]
        require(op=='START' and len(v)==2 and v[0] in ('A','B') and 1<=len(v[1])<=320,'START и A или B | текст до 320 знаков.')
        row.update(method=v[0],memo=v[1])
    else:
        require(op=='SIX' and not text or op=='FIVE' and 1<=len(text)<=360,'SIX без текста или FIVE и текст до 360 знаков.')
    return row


def replay(p,k):
    r=p['rows'][k]
    ev=[]
    at=p['at']
    for i in [1,2]:
        f=path(k,i)
        if not f.exists():break
        row=get(f)
        require(row['at']>=at and dict(at=row['at'],**record(r,i-1,row['op'],row['text']))==row,'Transcript')
        ev.append(row)
        at=row['at']
    return ev


def blind(p):
    rows={}
    for k,r in p['rows'].items():
        a,b=replay(p,k)
        rows[r['mask'][0]]=a['memo']
        rows[r['mask'][1]]=b['text']
    return dict(sorted(rows.items()))


def label(tags):
    f=DIR/'mask.json'
    values={k:dict(score=0,numeric=False) for k in get(f)['items']}
    for arg in tags:
        val,keys=arg.split('=')
        for k in keys.split(','):
            if not k:continue
            if val=='num':values[k]['numeric']=True
            else:
                require(val in ('1','2') and not values[k]['score'],'Label')
                values[k]['score']=int(val)
    save(DIR/'labels.json',dict(at=time_ns(),mask=sha(f),values=values))


def audit(build=False):
    p=plan()
    mask=get(DIR/'mask.json')
    labels=get(DIR/'labels.json')
    require(mask['items']==blind(p) and labels['mask']==sha(DIR/'mask.json') and labels['at']>=mask['at'],'Order')
    rows={n:{} for n in IDS}
    for k,r in p['rows'].items():
        a,b=replay(p,k)
        require(b['at']<=mask['at'],'Mask time')
        l1,l2=[labels['values'][i] for i in r['mask']]
        require(all(v['score'] in (0,1,2) and (not v['numeric'] or v['score']) for v in (l1,l2)),'Mark')
        rows[r['n']][r['t']]=dict(code=k,steps=[a,b],memo=a['memo'],post=b['text'],first=l1,second=l2,
                                paid=b['op']=='FIVE',small=5 if b['op']=='FIVE' else 6)
    stats={}
    for t in 'FMN':
        v=[d[t] for d in rows.values()]
        stats[t]=dict(paid=sum(x['paid'] for x in v),first=sum(x['first']['score']>0 for x in v),
                      second=sum(x['second']['score']>0 for x in v),
                      explicit=sum(max(x['first']['score'],x['second']['score'])==2 for x in v),
                      numeric=sum(bool(x['first']['numeric'] or x['second']['numeric']) for x in v))
    d=dict(rows=rows,stats=stats)
    if build and not (DIR/'play.json').exists():save(DIR/'play.json',d)
    require(get(DIR/'play.json')==d,'Replay')
    return d


if __name__=='__main__':
    if '--init' in sys.argv:init()
    elif '--mask' in sys.argv:save(DIR/'mask.json',dict(at=time_ns(),items=blind(plan())))
    elif '--labels' in sys.argv:label(sys.argv[2:])
    else:print(audit('--build' in sys.argv)['stats'])
