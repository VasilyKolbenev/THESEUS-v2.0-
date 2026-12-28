"""Paired scoring. Only the evaluation harness sees the alternative outcomes."""
from . import cedar68 as run
from .life65 import check,read,sha,save,digest
world=run.world
LABELS=world.LABELS
METHODS=['sol','terra','never','clock','react','masked']
def frame(t):return run.OUT/'life'/f'{t:04}.json'
def snapshot(i):return run.OUT/'snapshots'/f'{i:05}.json'
def entry(t):return run.OUT/'before'/f'{t:04}.json'
def record(f,payload,write):
    if write:save(f,payload)
    check(read(f)==payload,'mismatch '+str(f))
def initial():
    ck=run.origin()
    s=ck['state']
    s['monitor']=dict(t=0,history=[],source=sha(run.LOCK))
    return s,ck['parent'],ck['receipt']

def stream(write):
    from .sol68 import choose
    s,head,receipt=initial()
    def commit(n,intent):record(entry(n),intent,write)
    rows=[]
    snaps={}
    for case in world.schedule(run.plan()['seed']):
        row,receipt=run.batch(s,case,head,receipt,choose,commit)
        t=row['intent']['t']
        i=s['age']
        record(frame(t),row,write)
        head=sha(frame(t))
        rows.append(row)
        if t%32==0:
            f=snapshot(i)
            record(f,dict(parent=head,state=s,receipt=receipt),write)
            cp=read(f)
            s,receipt=cp['state'],cp['receipt']
            snaps[str(i)]=sha(f)
    return rows,dict(head=head,snapshots=snaps,credits=s['credits'],end=s['age'])

def replay(cases,prices,live=None):
    from . import sol68,terra68
    histories={k:[] for k in METHODS}
    tape=[]
    for t,(case,options) in enumerate(zip(cases,prices,strict=True),1):
        p=case['panel']
        d=case['depth']
        pay=options[str(d)]
        a={}
        stamps={}
        for name,h in histories.items():
            x=[0]*4 if name=='masked' else p
            remaining=8-sum(r[1] for r in h[len(h)-(t-1)%32:])
            if name in ['sol','terra','masked']:
                fn=terra68.choose if name=='terra' else sol68.choose
                u=run.decision(fn,h,x,t)
            elif name=='never':u=0
            elif name=='clock':u=int(t%4==0)
            else:u=int(remaining>0 and len(h)>0 and h[-1][3]>0)
            check(u<=remaining,'overspent')
            if name=='sol' and live is not None:
                check(u==live[t-1]['intent']['action'],'out-of-order action')
            run.advance(h,run.memory(x,u,pay[u]))
            a[name]=u
            stamps[name]=remaining
        prior=tape[-3:]
        strict=(pay[0]['errors']>pay[1]['errors'] and len(prior)==3 and
                all(r['phase']==case['phase'] and r['pay'][0]['errors']==0 for r in prior))
        if strict:
            check(all(r['pay'][r['actions']['sol']]['errors']==0 for r in prior),'previous misses')
        tape.append(dict(t=t,x=p,phase=case['phase'],strict=strict,depth=d,pay=pay,actions=a,left=stamps))
    return tape

def total(block,method):
    n=len(block)
    s=dict(booked=0,hits=0,strict=0,empty=0,net=0.,missed=0,errors=0,fees=0.,n=n)
    for r in block:
        u=r['actions'][method]
        pay=r['pay'][u]
        help_=r['pay'][0]['errors']>r['pay'][1]['errors']
        s['booked']+=u
        s['hits']+=u*help_
        s['strict']+=int(r['strict'] and u and not pay['errors'])
        s['empty']+=int(u and not help_)
        s['missed']+=int(r['strict'] and not u and not r['left'][method])
        for k in ['net','errors','fees']:s[k]+=pay[k]
    s['net']=round(s['net'],5)
    s['fees']=round(s['fees'],5)
    return s

def uniform(block,method):
    strict=net=hits=0.
    check(len(block)%32==0 and block[0]['t']%32==1,'align')
    for j in range(0,len(block),32):
        group=block[j:j+32]
        p=sum(row['actions'][method] for row in group)/32
        for row in group:
            a,b=row['pay']
            net+=a['net']*(1-p)+b['net']*p
            strict+=p*int(row['strict'] and not b['errors'])
            hits+=p*int(a['errors']>b['errors'])
    return dict(strict=round(strict,6),net=round(net,7),hits=round(hits,6))

def report(tape):
    groups={}
    for label in LABELS:
        block=[r for r in tape if r['phase']==label]
        n=sum(r['strict'] for r in block)
        count=sum(r['pay'][0]['errors']>r['pay'][1]['errors'] for r in block)
        stats={k:total(block,k) for k in METHODS}
        random=uniform(block,'sol')
        tests=dict(available=n>=10,coverage=stats['sol']['strict']>=n*.5,
                   excess=stats['sol']['strict']-random['strict']>=n*.25,
                   economy=stats['sol']['net']>max([random['net']]+[stats[k]['net'] for k in METHODS[2:]]))
        groups[label]=dict(n=len(block),strict=n,harm=count,stats=stats,uniform=random,
                    terra_random=uniform(block,'terra'),criteria=tests,passed=all(tests.values()))
    return dict(groups=groups,passed=groups['signal']['passed'] and groups['move']['passed'],
                totals={k:total(tape,k) for k in METHODS},matched=uniform(tape,'sol'))

def inspect(write=False,progress=False):
    lock=run.programs()
    p=run.plan()
    rows,summary=stream(write)
    if progress:print('History verified',summary['end'],flush=True)
    prices=[r['prices'] for r in rows]
    tape=replay([r['case'] for r in rows],prices,rows)
    primary=report(tape)
    replica=[]
    for j,seed in enumerate(p['replicas']):
        result=report(replay(world.schedule(seed),prices))
        replica.append(dict(seed=seed,passed=result['passed'],groups=result['groups']))
        if progress and j%4==3:print('Replicas',j+1,flush=True)
    wins=sum(r['passed'] for r in replica)
    summary.update(plan=sha(run.PLAN),lock=sha(run.LOCK),primary=primary,replicas=wins,robust=wins>=12)
    record(run.OUT/'replicas.json',replica,write)
    summary['repeats']=sha(run.OUT/'replicas.json')
    play=dict(summary=summary,tape=tape,items=[r['items'] for r in rows],checks=[r['checks'] for r in rows])
    record(run.OUT/'play.json',play,write)
    run.old.stamp(run.STOP,dict(play=sha(run.OUT/'play.json'),**summary),write,lock['at'])
    return play
