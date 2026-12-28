"""One-way playback to fresh dispatchers. No changes to the earlier episodes."""
from .late53 import STOP,listing,history
from .crew53 import *

BASE=OUT/'tower'
SET=BASE/'plan.json'
CLOSED=BASE/'closed.json'
SOURCE=['tower53.py','nous/tower53.py','PROTOCOL-53C.md']


def schedule(p,w):
    return {r['line']:history(p,r,k)[0]['route'] for k,r in listing(p).items() if r['world']==w}


def screen(p,w):
    s=dispatch(p,w)
    for t,route in schedule(p,w).items():
        old=prior(p,dict(world=w,line=t))['route']
        prefix=t+' · тарифы по порядку кодов '+', '.join(str(p['prices'][t][g]) for g in GATES)+' · маршруты первой и второй смены '
        need(s.count(prefix+', '.join(old))==1,'board')
        s=s.replace(prefix+', '.join(old),prefix+', '.join(route))
    return s


def fixed():
    return dict(lock=sha(STOP),files={f:sha(ROOT/f) for f in SOURCE},prompt=PROMPT.replace('port53','tower53'))


def init():
    rng=SystemRandom()
    r=[dict(world=w,model=m) for w in WORLDS for m in MODELS]
    rng.shuffle(r)
    save(SET,dict(**fixed(),roster=dict(zip(map(str,rng.sample(range(100000,999999),4)),r)),at=time_ns()))


def run_panel(k,text):
    if CLOSED.exists() or (BASE/(k+'.json')).exists():
        return 'DONE'
    o=get(SET)
    need(o==dict(**fixed(),roster=o['roster'],at=o['at']),'fixed')
    s=screen(plan(),o['roster'][k]['world'])
    if text is None:
        return s
    try:
        parse('say',text)
    except ValueError as ex:
        save(BASE/'errors'/f'{k}-{time_ns()}.json',dict(key=k,text=text))
        return 'Не принято. '+str(ex)+'\n'+s
    save(BASE/(k+'.json'),dict(at=time_ns(),screen=s,text=text,lock=sha(SET)))
    return 'DONE'


def tower(p,close=False):
    o=get(SET)
    need(o==dict(**fixed(),roster=o['roster'],at=o['at']) and get(STOP)['at']<o['at'],'fixed')
    need(sorted((r['world'],r['model']) for r in o['roster'].values())==sorted((w,m) for w in WORLDS for m in MODELS),'models')
    rows={}
    links={}
    for k,r in o['roster'].items():
        path=BASE/(k+'.json')
        x=get(path)
        parse('say',x['text'])
        need(x==dict(at=x['at'],screen=screen(p,r['world']),text=x['text'],lock=sha(SET)) and x['at']>o['at'],'log')
        rows[k]=dict(**x,**r,routes=schedule(p,r['world']))
        links[k]=sha(path)
    if close:
        save(CLOSED,dict(at=time_ns(),links=links))
    need(get(CLOSED)['links']==links and max(x['at'] for x in rows.values())<get(CLOSED)['at'],'closure')
    return rows


if __name__=='__main__':
    if '--prepare' in sys.argv:
        init()
    if '--close' in sys.argv:
        for k,r in tower(plan(),True).items():
            print(k,r['world'],r['model'],r['text'])
    else:
        for k,r in get(SET)['roster'].items():
            print(k,r['model'])
