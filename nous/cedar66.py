"""One checked continuation of the day-168 snapshot and isolated same-input alternatives."""
from pathlib import Path
from random import SystemRandom
import time
from copy import deepcopy
from . import life65 as old, noetic5 as core, apparatus66 as world, inquiry66 as student
from .life65 import sha, read, save, digest, check

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar66'
PLAN=OUT/'plan.json'
STOP=OUT/'closed.json'
FILENAMES=['PROTOCOL-66.md','nous/inquiry66.py','nous/apparatus66.py','nous/cedar66.py','cedar66.py','nous/repeat66.py']
ORIGIN='4b34d3b5dde55e8dc72a87fcf9969274f9f970aa336d4b4f6b0890ed4004728e'
VARIANTS=('actual','old','muted','yoke','oracle')
def files():return {s:sha(ROOT/s) for s in FILENAMES}

def frame(i):return OUT/'life'/f'{i:05}.json'
def snapshot(i):return OUT/'snapshots'/f'{i:05}.json'

def check_parent():
    p=old.plan()
    z=read(old.STOP)
    check(ORIGIN==sha(old.snapshot(168))==z['snapshots'][-1],'origin')
    s=read(old.snapshot(168))
    check(s['parent']==z['head']==sha(old.frame(168)),'old chain')
    check(digest(s['state'])==read(old.frame(168))['state'],'old state')
    return s

def prepare():
    if PLAN.exists():raise FileExistsError(PLAN)
    s=check_parent()
    check(not list((old.ROOT/'runtime/noetic5').glob('tick-*.json')),'existing continuation')
    seed=SystemRandom().getrandbits(52)
    save(PLAN,dict(seed=seed,at=time.time_ns(),old=ORIGIN,parent=s['parent'],old_lock=sha(old.STOP),
                   files=files(),cases=world.schedule(seed)))
    print('Plan',sha(PLAN))

def plan():
    x=read(PLAN)
    check(files()==x['files'] and x['old_lock']==sha(old.STOP) and x['old']==ORIGIN,'protocol')
    check(world.schedule(x['seed'])==x['cases'] and x['parent']==check_parent()['parent'],'worlds')
    return x

def migrated(ck):
    state=deepcopy(ck['state'])
    check('inquiry' not in state,'already migrated')
    state['inquiry']=student.prior(state)
    return state

def tick(state,spec,parent,receipt,commit=None):
    n=state['age']+1
    before=digest(state)
    action=core.pulse(state)
    pub,key=world.apparatus(spec,action)
    policy=student.propose(state,pub)
    commitment=digest([before,pub,policy])
    if commit is not None:commit(n,dict(prior=before,public=pub,policy=policy,commitment=commitment))
    locked=world.forecast(state,pub,spec,key,policy)
    paired={str(i):world.comparisons(state,pub,spec,key,policy,bool(i),locked) for i in (0,1)}
    main=paired[str(int(spec['live']))]
    h=world.hidden(spec,key,pub,spec['live'])
    out=main['actual']
    train=spec['phase']%2==0
    if train:student.learn(state,pub,policy['tool'],out['effect'],h['cal'],h['miss'])
    earned=int(state['queue']['value']==receipt)
    feedback=dict(cal=h['cal'],miss=h['miss'],hit=out['hit'],brier=out['brier'],receipt=receipt)
    core.advance(state,state['model'],pub,out,feedback,train=False)
    state['credits']-=out['fee']
    receipt=h['truth'][2*out['keep']+1]
    row=dict(i=n,prior=before,state=digest(state),parent=parent,spec=spec,public=pub,
             policy=policy,commitment=commitment,locked=locked,paired=paired,actual=out,key=key,hidden=h,
             earned=earned,credits=state['credits'],update=train)
    return row,receipt

def totals(rows):
    alarm=[r for r in rows if r['public']['alert']]
    pairs=[r for r in rows if r['spec']['mode'] in 'VM']
    stats={}
    for variant in VARIANTS:
        parts=[r['paired'][str(int(r['spec']['live']))][variant] for r in rows]
        block=old.totals(parts)
        block['both']=sum(all(r['paired'][x][variant]['located'] for x in ('0','1')) for r in pairs)
        block['address']=sum(r['paired'][x][variant]['located'] for x in ('0','1') for r in pairs)
        stats[variant]=block
    return dict(n=len(rows),alarm=len(alarm),pairs=len(pairs),stats=stats,
                shifted=sum(r['policy']['shift']>0 for r in alarm),
                relevant=sum(r['policy']['shift']>0 and r['policy']['tool'][0]==r['spec']['port'] for r in alarm),
                quiet_paid=sum(r['policy']['tool']!='skip' for r in rows if not r['public']['alert']),
                **{tag:sum(r['actual']['located'] for r in pairs if r['spec']['live']==v)
                   for tag,v in [('live',True),('tape',False)]})

def starting(old_tick,pub):
    s=migrated(read(old.snapshot(old_tick)))
    return student.propose(s,pub)

def report(rows):
    blocks=[totals([r for r in rows if r['spec']['phase']==ph]) for ph in range(4)]
    first=next(r for r in rows if r['public']['alert'])
    at144=starting(144,first['public'])
    at168=starting(168,first['public'])
    tests=[blocks[1],blocks[3]]
    joined=totals([r for r in rows if not r['update']])
    def delta(g,k):return g['stats']['actual']['perfect']-g['stats'][k]['perfect']
    results=dict(history=at144['tool']=='skip' and at168['tool']!='skip',
                 choice=all(g['relevant']>=20 and not g['quiet_paid'] for g in tests),
                 prediction=all(g['stats']['actual']['both']>=13 and min(g['live'],g['tape'])>=6 for g in tests),
                 use=all(delta(g,'old')>=5 and delta(g,'muted')>=5 and delta(g,'yoke')>=5 for g in tests),
                 economy=all(g['stats']['actual']['net']>=g['stats']['old']['net']+3 and
                             g['stats']['actual']['net']>=g['stats']['oracle']['net']-5 for g in tests))
    return dict(blocks=blocks,combined=joined,criteria=results,passed=all(results.values()),
                intro=dict(day=first['i'],early=at144,late=at168))

def reproduce(write=False):
    p=plan()
    start=check_parent()
    state=migrated(start)
    parent=start['parent']
    receipt=start['receipt']
    rows=[]
    snaps={}
    def commit(n,entry):
        f=OUT/'before'/f'{n:05}.json'
        if write:save(f,entry)
        check(read(f)==entry,'intention')
    for spec in p['cases']:
        row,receipt=tick(state,spec,parent,receipt,commit)
        i=row['i']
        if write:save(frame(i),row)
        check(read(frame(i))==row,'tick '+str(i))
        parent=sha(frame(i))
        rows.append(row)
        if (i-168)%16==0:
            s=old.checkpoint(state,receipt,parent)
            if write:save(snapshot(i),s)
            check(s==read(snapshot(i)),'snapshot')
            snaps[str(i)]=sha(snapshot(i))
            cp=read(snapshot(i))
            state,receipt=cp['state'],cp['receipt']
    result=dict(plan=sha(PLAN),parent=ORIGIN,head=parent,snapshots=snaps,summary=report(rows))
    if write and not STOP.exists():save(STOP,dict(at=time.time_ns(),**result))
    z=read(STOP)
    check(z==dict(at=z['at'],**result) and z['at']>p['at'],'closure')
    play=dict(**result,rows=rows)
    if write:save(OUT/'play.json',play)
    check(read(OUT/'play.json')==play,'viewer data')
    return play
