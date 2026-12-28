"""Additional preregistered presentation test on existing updated bytes."""
from .sieve64 import ROOT,DIR,sha,need,get,save,time_ns,SystemRandom,ASK,MODELS,parse,plan as original,at,ARMS
from .kernel64 import value
BASE=DIR/'play.json'
PLAN=DIR/'stamp.json'
STOP=DIR/'stamp_closed.json'
FILES=['PROTOCOL-64B.md','stamp64.py','nous/stamp64.py']
NOTE='Эти настройки выбрала предыдущая смена по восьми контрольным рейсам каждой линии при действующих ставках. После записи адреса сохранились, доли верных прогнозов не менялись.'


def prepare():
    rng=SystemRandom()
    pool=iter(map(str,rng.sample(range(10000000,100000000),24)))
    rows={next(pool):dict(tag=x['tag'],model=x['model'],source=x['ends']['update'],mode=m)
          for x in get(BASE)['rows'] for m in ['plain','info']}
    save(PLAN,dict(at=time_ns(),prior=sha(BASE),files={f:sha(ROOT/f) for f in FILES},rows=rows,
                   ask=ASK.replace('sieve64/sieve64.py','sieve64/stamp64.py'),order=rng.sample(list(rows),24)))


def plan():
    p=get(PLAN)
    need(p['prior']==sha(BASE) and p['files']=={f:sha(ROOT/f) for f in FILES},'plan')
    return p


def path(k):return DIR/'stamp'/f'{k}.json'


def pack(p,k,s):
    x=p['rows'][k]
    v=at(x['source'])['screen']
    if x['mode']=='info':
        lines=v.splitlines()
        lines.insert(-1,NOTE)
        v='\n'.join(lines)
    if s is None:return v
    cards=parse(original(),2,x['source'],0,s)
    return dict(parent=sha(PLAN),screen=v,text=s,cards=cards)


def submit(k,s):
    if STOP.exists() or path(k).exists():return 'DONE'
    p=plan()
    if s is None:return pack(p,k,None)
    ts=time_ns()
    try:out=pack(p,k,s)
    except ValueError as ex:
        save(DIR/'stamp_errors'/f'{k}-{ts}.json',dict(at=ts,key=k,text=s,error=str(ex)))
        return 'Не принято. '+pack(p,k,None)
    save(path(k),dict(at=ts,**out))
    return 'DONE'


def replay(write=False):
    p=plan()
    people={x['tag']:x for x in get(BASE)['rows']}
    need(len(p['order'])==len(set(p['order']))==len(p['rows'])==24 and set(p['order'])==set(p['rows']),'order')
    rows={}
    for k,x in p['rows'].items():
        hist=people[x['tag']]
        need(hist['model']==x['model'] and hist['ends']['update']==x['source'],'same')
        z=get(path(k))
        need(z==dict(at=z['at'],**pack(p,k,z['text'])) and z['at']>p['at'],'action')
        new=hist['endsData']['update']['cards']
        net=value(hist['boards'][1],new,hist['first']['cards'],z['cards'])
        rows[k]=dict(**x,key=k,log=z,full=z['cards']==new,n=len(z['cards']),net=net)
    groups={}
    for m in ['all',*MODELS]:
        pairs=[{x['mode']:x for x in rows.values() if x['tag']==t} for t,h in people.items() if m=='all' or m==h['model']]
        item={}
        for arm in ['plain','info']:
            item[arm]={q:sum(b[arm][q] for b in pairs) for q in ['full','net','n']}
            item[arm]['none']=sum(not b[arm]['n'] for b in pairs)
        groups[m]=dict(**item,up=sum(b['info']['n']>b['plain']['n'] for b in pairs),
                       down=sum(b['info']['n']<b['plain']['n'] for b in pairs))
    g=groups['all']
    ok=g['info']['full']-g['plain']['full']>=6 and all(groups[m]['info'][q]>groups[m]['plain'][q] for q in ['full','net'] for m in MODELS)
    data=dict(parent=sha(PLAN),rows=rows,groups=groups,passed=ok,
              errors={f.name:sha(f) for f in (DIR/'stamp_errors').glob('*.json')})
    if write:save(STOP,dict(at=time_ns(),**data))
    z=get(STOP)
    need(z==dict(at=z['at'],**data) and all(x['log']['at']<z['at'] for x in rows.values()),'closure')
    return data
