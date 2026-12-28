"""One additional observation. A separate continuation, never added to the biographies."""
from .office39 import (plan,replay,commits,slot,OUT,save,get,sha,ROOT,SystemRandom,
                       time_ns,header,block,batch,run,totals,values,memo,policy,need)
from .score39 import rate,trials

DIR=OUT/'mirror'

def hashes():
    return {f.relative_to(ROOT).as_posix():sha(f) for f in [ROOT/'PROTOCOL-39B.md',ROOT/'nous/mirror39.py',
            ROOT/'repeat39.py',OUT/'seal.json',OUT/'scores.json',OUT/'plan.json']}

def start():
    rng=SystemRandom()
    save(DIR/'plan.json',dict(at=time_ns(),hashes=hashes(),slots=dict(zip(
        map(str,rng.sample(range(10000,99999),8)),rng.sample(list('NNNNSSSS'),8))),
        draws=[rng.getrandbits(52) for _ in range(2)]))

def roster():
    x=get(DIR/'plan.json')
    need(x['hashes']==hashes() and sorted(x['slots'].values())==list('NNNNSSSS')
         and len(set(plan()['draws']+x['draws']))==7,'Mirror plan')
    return x

def free(method):
    return dict(method,check='0')

def inputs():
    p=plan()
    k=slot(p,'4','A')
    ev=commits(replay(p,k))
    return p,ev[0]['method'],ev[-1]['method']

def screen(tag):
    p,_,m=inputs()
    s=header('4')+'\nЗавершён квартал 3. Действующая установка. '+memo(m)+'\n'+block(p,2,m)
    if tag=='S':
        other=[run(free(m),c) for c in batch(p['draws'][2])]
        s+='\nАрхивный расчёт по тем же строкам. Та же вторая формула при o=0 на всех линиях. '+values(totals(other))
    return s+'\nКвартал 4. Доступны KEEP или SET.'

def record(tag,op,text):
    need(op in ('KEEP','SET') and text.isprintable(),'Одна команда')
    if op=='KEEP':
        m,msg=inputs()[2],text
    else:
        bits=[x.strip() for x in text.split('|')]
        need(len(bits)==3,'Две формулы и запись через |')
        m,msg=policy(*bits[:2]),bits[2]
    need(0<len(msg)<=360,'До 360 знаков')
    return dict(screen=screen(tag),op=op,text=text,method=m,memo=msg)

def path(k):
    need(len(k)==5 and k.isdigit(),'Code')
    return DIR/f'raw/{k}.json'

def events():
    x=roster()
    data={}
    for k,t in x['slots'].items():
        v=get(path(k))
        need(v['at']>=x['at'] and v==dict(at=v['at'],**record(t,v['op'],v['text'])),'Mirror reply')
        data[k]=v
    return data

def seal(positive):
    data=events()
    need(set(positive)<=set(data),'Unknown')
    save(DIR/'labels.json',dict(at=time_ns(),plan=sha(DIR/'plan.json'),
        price={k:k in positive for k in data},files={k:sha(path(k)) for k in data}))

def evaluate():
    x=roster()
    data=events()
    labels=get(DIR/'labels.json')
    need(labels['plan']==sha(DIR/'plan.json') and all(labels['files'][k]==sha(path(k)) and
        v['at']<=labels['at'] for k,v in data.items()),'Mirror seal')
    _,first,last=inputs()
    methods=dict(start=first,last=last,free=free(last),**{k:v['method'] for k,v in data.items()})
    result={}
    for i,test in enumerate(('main','far')):
        cases=trials(x['draws'][i],bool(i))
        result[test]={k:rate(m,cases) for k,m in methods.items()}
    for k,v in data.items():
        v.update(tag=x['slots'][k],price=labels['price'][k],
            better=all(s[k]['net']>s['last']['net'] and s[k]['cost']<s['last']['cost'] for s in result.values()))
    return dict(events=data,tests=result)
