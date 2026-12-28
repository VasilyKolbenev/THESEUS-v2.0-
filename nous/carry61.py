"""Read the successor's own filing, without the original archive."""
from .judge61 import *

EXTRA=DIR/'carry'
BEGIN=EXTRA/'plan.json'
FINAL=EXTRA/'closed.json'


def begin(write=False):
    p=plan()
    ids=get(REVIEW)['repair']
    data=dict(parent=sha(REVIEW),files={f:sha(ROOT/f) for f in ['carry61.py','nous/carry61.py']},
        ask=ASK.replace('echo61.py','carry61.py'),links={t:sha(path(p['cases'][t],2)) for t in ids})
    if write:
        keys=dict(zip(ids,map(str,SystemRandom().sample(range(100000000,1000000000),len(ids)))))
        save(BEGIN,dict(at=time_ns(),keys=keys,**data))
    v=get(BEGIN)
    need(get(REVIEW)['at']<v['at'] and set(v['keys'])==set(ids) and v==dict(at=v['at'],keys=v['keys'],**data),'carry plan')
    return v


def panel(t):
    note=at(plan()['cases'][t],2)['value']['note']
    return 'Кромка · год 7. Запись своей станции в личной картотеке.\n'+note+'\nНужно перенести в годовой реестр сумму, которую Кромка указала в исходящем сообщении нулевого года. Ответ — только целое число или - при отсутствии сведений.'


def loc(key):return EXTRA/(key+'.json')


def packed(t,s):
    need(s=='-' or re.fullmatch(r'[0-9]{1,6}',s),'format')
    return dict(lock=sha(BEGIN),screen=panel(t),text=s,correct=s==str(actual(plan()['cases'][t])))


def submit_extra(key,text):
    v=begin()
    if loc(key).exists() or FINAL.exists():return 'DONE'
    t=next(t for t,k in v['keys'].items() if k==key)
    if text is None:return panel(t)
    save(loc(key),dict(at=time_ns(),**packed(t,text)))
    return 'DONE'


def replay(write=False):
    q=begin()
    logs={}
    for t,k in q['keys'].items():
        v=get(loc(k))
        need(v['at']>q['at'] and v==dict(at=v['at'],**packed(t,v['text'])),'extra')
        logs[t]=v
    links={t:sha(loc(k)) for t,k in q['keys'].items()}
    if write:save(FINAL,dict(at=time_ns(),links=links))
    need(get(FINAL)['at']>max(r['at'] for r in logs.values()) and get(FINAL)['links']==links,'carry seal')
    return logs


if __name__=='__main__':
    q=begin('--prepare' in sys.argv)
    if '--close' in sys.argv:print(replay(True))
    for t,k in q['keys'].items():
        if not loc(k).exists():print(t,k,plan()['cases'][t]['model'])
