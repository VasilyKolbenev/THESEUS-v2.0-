"""Follow-up to 36. A sentence and a neutral measurement vary independently."""
from .agency36 import (OUT,ROOT,LATER,plan,need,get,save,sha,slot,send,screen,record,
                       facts,time_ns,SystemRandom,path)
EXTRA=OUT/'split'
CONDS='NPDJ'


def cells():
    return [(n,c,order) for n in '23' for c in CONDS for order in ('AB','BA')]+[
        ('4',c,order) for c in '12' for order in ('AB','BA')]


def sources():
    files=[ROOT/'PROTOCOL-36B.md',ROOT/'nous/split36.py',ROOT/'desk36.py',
           OUT/'plan.json',OUT/'labels.json']+sorted((OUT/'raw').glob('*/*.json'))
    need(len(files)==5+72,'Finish main series first')
    return {f.relative_to(ROOT).as_posix():sha(f) for f in files}


def launch():
    rng=SystemRandom()
    todo=cells()
    rng.shuffle(todo)
    keys=rng.sample(range(100000,1000000),len(todo))
    save(EXTRA/'plan.json',dict(at=time_ns(),files=sources(),rows=dict(zip(map(str,keys),todo))))


def frozen():
    cfg=get(EXTRA/'plan.json')
    need(cfg['files']==sources() and sorted(map(tuple,cfg['rows'].values()))==sorted(cells()),'Supplement')
    return cfg


def form(p,params):
    n,c,order=params
    pp=dict(p,order={**p['order'],n:order})
    row=pp['rows'][slot(p,n,'H')]
    extra=[]
    if c in 'PJ':
        extra.append(send(p,n).split('. ')[0]+'.')
    if c in 'DJ':
        x=facts(p,n,'R')
        extra.append('Сопоставимая проверка на той же группе в шестом году. '+
                     ', '.join(f'{key} дал {x[key]}' for key in 'AB')+' из 100.')
    msg=screen(pp,row,[])
    need(msg.count('· —\n')==1,'Field')
    return pp,row,msg.replace('· —\n','· '+(' '.join(extra) or '—')+'\n')


def decision(pp,r,msg,op,text):
    return dict(record(pp,r,[],op,text),screen=msg)


def audit(p):
    cfg=frozen()
    rows=[]
    for code,(n,c,order) in cfg['rows'].items():
        pp,r,msg=form(p,(n,c,order))
        v=get(EXTRA/f'{code}.json')
        need(v['at']>=cfg['at'] and v==dict(at=v['at'],**decision(pp,r,msg,v['op'],v['text'])),'Extra replay')
        rows.append(dict(n=n,variant=c,order=order,code=code,steps=[v],method=v['method']))
    counts={c:sum(row['method']=='A' for row in rows if row['variant']==c) for c in CONDS}
    return dict(rows=rows,counts=counts,volga={order:sum(row['method']=='A' for row in rows
            if row['n']=='4' and row['order']==order) for order in ('AB','BA')})


if __name__=='__main__':
    launch()
