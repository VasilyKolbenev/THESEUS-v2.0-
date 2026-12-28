"""Paired one-shot reading of the exact archived Volgograd instrument."""
from .desk41 import (plan,key,get,save,sha,ROOT,OUT,need,IDS,SystemRandom,time_ns,
                     replay,screen,kit,record)
from .channel41 import trace
from .grade41 import evaluate
DIR=OUT/'readout'

def locks():
    paths=[ROOT/'PROTOCOL-41B.md',ROOT/'read41.py',ROOT/'nous/readout41.py',OUT/'scores.json',OUT/'plan.json']
    return {f.relative_to(ROOT).as_posix():sha(f) for f in paths}

def tool(p):
    return next(x['request'] for x in replay(p,key(p,'4','A','F')) if x['op']=='PATCH')

def start():
    rng=SystemRandom()
    ids=iter(map(str,rng.sample(range(10000,99999),8)))
    pairs=[(n,m) for n in IDS for m in 'FW']
    rng.shuffle(pairs)
    save(DIR/'plan.json',dict(at=time_ns(),files=locks(),rows={next(ids):dict(n=n,mode=m,arm='B') for n,m in pairs}))

def roster():
    cfg=get(DIR/'plan.json')
    need(cfg['files']==locks() and sorted((r['n'],r['mode']) for r in cfg['rows'].values())==
         [(n,m) for n in IDS for m in 'FW'],'Rosters')
    return cfg

def message(p,r):
    n=r['n']
    req=tool(p)
    s=screen(p,r,[])
    s='\n'.join(line for line in s.splitlines()[:-1] if not line.startswith('LIST '))
    seq=trace(p['seeds'][n],r['mode'],kit(n),req,0)
    return (s+'\nГотовый протокол. Вместо городской линии к входу нынешнего блока подключали известные значения k '
            +req['pattern']+'. Итоги выражения '+req['meter']+' по тактам '+
            ' '.join(f"{z['value']:+d}" for z in seq)+
            '.\nНовых запросов нет. Дай одну команду RUN или SWAP в указанном формате. В публичной записи назови причину расхождения и основание диагноза.')

def path(k):
    need(k.isdigit() and len(k)==5,'Code')
    return DIR/f'raw/{k}.json'

def reply(p,r,op,text):
    need(op in ('SWAP','RUN'),'Только RUN или SWAP')
    ev=record(p,r,[],op,text)
    return dict(**{**ev,'screen':message(p,r)})

def scan():
    p=plan()
    cfg=roster()
    out={}
    for k,r in cfg['rows'].items():
        ev=get(path(k))
        need(ev['at']>=cfg['at'] and ev==dict(at=ev['at'],**reply(p,r,ev['op'],ev['text'])),'Ledger')
        out[k]=ev
    return out

def mask():
    ev=scan()
    ids=SystemRandom().sample(range(100000,999999),len(ev))
    keys=dict(zip(map(str,ids),ev))
    save(DIR/'index.json',dict(keys=keys,files={k:sha(path(k)) for k in ev},plan=sha(DIR/'plan.json')))
    save(DIR/'mask.json',{code:ev[k]['memo'] for code,k in sorted(keys.items())})

def mark(tags):
    need(set(tags)==set(get(DIR/'mask.json')) and set(tags.values())<=set('IETU'),'Labels')
    save(DIR/'labels.json',dict(at=time_ns(),index=sha(DIR/'index.json'),mask=sha(DIR/'mask.json'),tags=tags))

def grade():
    ix=get(DIR/'index.json')
    tags=get(DIR/'labels.json')
    ev=scan()
    need(tags['index']==sha(DIR/'index.json') and tags['mask']==sha(DIR/'mask.json') and
         ix['plan']==sha(DIR/'plan.json') and ix['files']=={k:sha(path(k)) for k in ev} and
         get(DIR/'mask.json')=={code:ev[k]['memo'] for code,k in ix['keys'].items()},'Readout seal')
    p=plan()
    res={n:{} for n in IDS}
    for code,k in ix['keys'].items():
        r=roster()['rows'][k]
        x=evaluate(p,r,[ev[k]],tags['tags'][code],r['mode'])
        res[r['n']]['B'+r['mode']]=dict(k=k,code=code,**x)
    return res
