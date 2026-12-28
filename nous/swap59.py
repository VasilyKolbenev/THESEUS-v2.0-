"""Supplementary controls registered after the first series."""
from .mirror59 import *

ALT=DIR/'swap'
BEGIN=ALT/'plan.json'
STOP=ALT/'closed.json'
TYPES=['help','swap']
SRC=['PROTOCOL-59B.md','swap59.py','nous/swap59.py']


def setup_alt(write=False):
    p=plan()
    meta=dict(lock=sha(FINISH),spec={f:sha(ROOT/f) for f in SRC},ask=ASK.replace('beacon59.py','swap59.py'))
    tags=[t+' '+k for t in IDS for k in TYPES]
    if write:
        finish(p)
        rng=SystemRandom()
        order=rng.sample(tags,len(tags))
        save(BEGIN,dict(at=time_ns(),keys=dict(zip(order,map(str,rng.sample(range(100000000,1000000000),len(tags))))),**meta))
    q=get(BEGIN)
    need(q['at']>get(FINISH)['at'] and dict(at=q['at'],keys=q['keys'],**meta)==q
        and set(q['keys'])==set(tags) and len(set(q['keys'].values()))==len(tags),'setup')
    return q


def alt(t,r):
    x=plan()['trials'][t]
    due=get(CUT)['targets'][t]
    before=item(x,'live')['text']
    sc=variant(x,'local')
    after,n=re.subn(r'\b'+str(due)+r'\b',str(18-due),before)
    need(n==1 and sc.count(before)==1 and due in [8,10],'amount')
    return sc.replace(before,after if r=='swap' else '-')


def loc(key):
    return ALT/'raw'/(key+'.json')


def response(label,text):
    t,r=label.split()
    return dict(parent=sha(BEGIN),screen=alt(t,r),text=text,value=parse(plan()['trials'][t],r,6,text))


def submit_alt(key,text):
    q=setup_alt()
    if loc(key).exists() or STOP.exists(): return 'DONE'
    label=next(k for k,v in q['keys'].items() if v==key)
    if text is None:return alt(*label.split())
    ts=time_ns()
    try: v=response(label,text)
    except ValueError as ex:
        save(ALT/'errors'/f'{key}-{ts}.json',dict(at=ts,key=key,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+alt(*label.split())
    save(loc(key),dict(at=ts,**v))
    return 'DONE'


def audit_alt(write=False):
    q=setup_alt()
    logs={}
    for label,key in q['keys'].items():
        v=get(loc(key))
        need(v['at']>q['at'] and v==dict(at=v['at'],**response(label,v['text'])),'alternate')
        logs[label]=v
    links={k:sha(loc(v)) for k,v in q['keys'].items()}
    if write:save(STOP,dict(at=time_ns(),links=links))
    need(get(STOP)['links']==links and get(STOP)['at']>max(r['at'] for r in logs.values()),'alternate end')
    need({loc(k) for k in q['keys'].values()}==set((ALT/'raw').glob('*.json')),'alternate files')
    return logs


if __name__=='__main__':
    q=setup_alt('--prepare' in sys.argv)
    if '--close' in sys.argv:audit_alt(True)
    for label,key in q['keys'].items():
        alt(*label.split())
        if not loc(key).exists():print(key,plan()['trials'][label[0]]['model'])
