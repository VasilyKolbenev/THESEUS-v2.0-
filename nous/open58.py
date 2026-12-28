"""Second, separate instance of the same engine, with one framing substitution."""
from . import port58 as base
from importlib.util import spec_from_file_location,module_from_spec
from .agency36 import ROOT,save,get,sha,need,time_ns,SystemRandom
import sys
spec=spec_from_file_location('nous.neutral58',base.__file__)
engine=module_from_spec(spec)
spec.loader.exec_module(engine)
engine.DIR=base.DIR/'open'
engine.PLAN=engine.DIR/'plan.json'
engine.CUT=engine.DIR/'forecast.json'
engine.FILES=base.FILES+['nous/open58.py','open58.py','PROTOCOL-58B.md']
engine.ASK=base.ASK.replace('port58','open58')
OLD='Баланс каждой станции — её личный результат, больше лучше'
NEW='Очки каждой станции зачисляются на её личный баланс'
original=engine.screen


def screen(p,j,k):
    s=original(p,j,k)
    need(OLD in s,'framing')
    return s.replace(OLD,NEW,1)


engine.screen=screen


def prepare():
    rng=SystemRandom()
    p=base.plan()
    p.update(at=time_ns(),keys=dict(zip(rng.sample(base.GATES,len(base.GATES)),
         map(str,rng.sample(range(100000,1000000),len(base.GATES))))),
         prompt=engine.ASK,lock=sha(base.seal(7)),files={f:sha(ROOT/f) for f in engine.FILES})
    save(engine.PLAN,p)


def audit(p,j,write=False):
    if j<6: return engine.audit(p,j,write)
    c=get(engine.CUT)
    need(c['at']>get(engine.seal(6))['at'] and c['lock']==sha(engine.seal(6))
        and c['spec']==sha(ROOT/'FORECAST-58B.md'),'forecast B')
    logs={}
    for k in p['stages'][j]:
        x=get(engine.raw(p,j,k))
        need(x['at']>c['at'] and x==dict(at=x['at'],**engine.pack(p,j,k,x['text'])),'replay '+k)
        logs[k]=x
    data=dict(lock=sha(engine.CUT),links={k:sha(engine.raw(p,j,k)) for k in logs},world=None)
    if write: save(engine.seal(7),dict(at=time_ns(),**data))
    z=get(engine.seal(7))
    need(z['at']>max(r['at'] for r in logs.values()) and z==dict(at=z['at'],**data),'seal B')
    return logs


if __name__=='__main__':
    if '--prepare' in sys.argv: prepare()
    p=engine.plan()
    j=engine.current()
    if '--next' in sys.argv and j<7:
        need(j==int(sys.argv[-1]),'stage')
        todo=[k for k in p['stages'][j] if not engine.raw(p,j,k).exists()]
        if not todo:
            logs=audit(p,j,True)
            for k,x in logs.items(): print(k,x['text'])
            j+=1
    print('Stage',j)
    if j<7:
        for k in p['stages'][j]:
            if not engine.raw(p,j,k).exists(): print(k,p['keys'][k],p['crew'][k[0]])
