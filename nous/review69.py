"""Lock all plan inputs before generating any program or opening the future."""
from random import SystemRandom
from time import time_ns
from .life65 import sha,save,read,check,digest
from . import vault69 as v,season69 as env,reflect69 as change,sol68

def inputs(seed):
    files=['PROTOCOL-69.md','PROTOCOL-69-REVIEW.md','nous/season69.py','nous/vault69.py',
           'nous/reflect69.py','nous/future69.py','nous/review69.py','cedar69.py']
    return dict(seed=seed,files={k:sha(v.ROOT/k) for k in files},previous=sha(v.prev.STOP),origin=v.ORIGIN,
         cases=digest(env.schedule(seed)),replicas=[(seed+j*2654435761)%(2**52) for j in range(1,17)])
def prepare():
    check(not v.PLAN.exists() and not list((v.prev.ROOT/'runtime/cedar68').glob('batch-*.json')),'existing history')
    v.origin()
    v.history()
    save(v.PLAN,dict(at=time_ns(),**inputs(SystemRandom().getrandbits(52))))
    print('Plan',sha(v.PLAN),flush=True)
def plan():
    x=read(v.PLAN)
    check(x==dict(at=x['at'],**inputs(x['seed'])),'protocol changed')
    return x
def test(fn,baseline):
    trials=v.trial(fn)
    before=v.shadow(sol68.choose,v.history(),False)
    after=v.shadow(fn,v.history(),False)
    return dict(result=trials,changes=sum(a['buy']!=b['buy'] for a,b in zip(before,after,strict=True)),
                delta={k:round(trials[k]['net']-baseline[k]['net'],5) for k in ['earlier','recent','total']})
def symbolic(write=False):
    p=plan()
    h=v.origin()['state']['monitor']['history']
    proposal=change.propose(h)
    card=v.OUT/'hypothesis.json'
    choice=v.stamp(card,dict(plan=sha(v.PLAN),observations=digest(h),proposal=proposal),write,p['at'])
    rule=change.compile_rule(proposal['edit'])
    original=v.trial(sol68.choose)
    probe=test(rule,original) if proposal['edit'] else None
    outcome=v.OUT/'rehearsal.json'
    rehearsal=v.stamp(outcome,dict(proposal=sha(card),baseline=original,probe=probe),write,choice['at'])
    adopt=bool(probe and change.accept(probe['result'],original))
    return dict(adopted=adopt,proposal=proposal,probe=probe,prior=original,
        record=sha(outcome)),rule,rehearsal['at']
def decide(write=False):
    selection,rule,last=symbolic(write)
    adopted=selection['adopted']
    lock=v.stamp(v.LOCK,dict(parent=v.origin()['parent'],plan=sha(v.PLAN),selection=selection,
                main='edit' if adopted else 'prior'),write,last)
    return lock,dict(main=rule if adopted else sol68.choose,edit=rule)
