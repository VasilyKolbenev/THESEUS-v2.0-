"""Paired physical prices and actual life. Every intent is sealed before the first measurement."""
from copy import deepcopy
from .life65 import sha,save,read,check,digest
from . import season69 as env,vault69 as vault,sol68
from .cedar68 import station,tally,evaluate,advance,memory,world,old,core
from .vault69 import choose as pick,book,frame,snapshot,intent,OUT
def batch(s,case,parent,receipt,choose,commit=None,full=True):
    history=s['monitor']['history']
    t=s['monitor']['t']+1
    x=case['panel']
    reserve=s['revision']
    left=book(t,reserve['balance'])
    slots=32-(t-1)%32
    u=pick(choose,history,x,t,left)
    before=digest(s)
    intent=dict(parent=parent,t=t,prior=before,x=x,left=left,slots=slots,action=u,first=s['age']+1)
    if commit:commit(t,intent)
    # From here on only: reference readout and actual work.
    benches={str(d):station(s,dict(case,depth=d)) for d in ([2,3] if full else [case['depth']])}
    totals={k:[tally(z) for z in v] for k,v in benches.items()}
    active=str(case['depth'])
    s['credits']-=benches[active][u]['fee']
    items=[]
    for spec in world.packets(case):
        pulse=core.pulse(s)
        pub,key=old.world.apparatus(spec,pulse)
        h=old.world.hidden(spec,key,pub,spec['live'])
        # Truth and calibration of packets do not depend on memory depth.
        alternatives={}
        for d in benches:
            alt=dict(spec,depth=int(d))
            alternatives[d]=[evaluate(s,alt,pub,key,h,bench,totals[d][j]) for j,bench in enumerate(benches[d])]
        out=alternatives[active][u]
        feedback=dict(cal=h['cal'],miss=h['miss'],hit=out['hit'],brier=out['brier'],receipt=receipt)
        core.advance(s,s['model'],pub,out,feedback,train=False)
        s['credits']-=out['fee']
        receipt=h['truth'][2*out['keep']+1]
        items.append(dict(i=s['age'],pulse=pulse,station=out['station'],owner=h['owner'],hit=out['hit'],
                          other=alternatives[active][1-u]['hit'],reply=out['reply'],credits=round(s['credits'],5)))
    advance(history,memory(x,u,totals[active][u]))
    s['monitor']['t']=t
    reserve['balance']=left-u
    return dict(intent=intent,case=case,checks=benches[active][u]['observed'],prices=totals,items=items,
        credits=s['credits'],state=digest(s)),receipt


def initial(lock):
    c=vault.origin()
    s=c['state']
    s['revision']=dict(balance=0,source=sha(vault.LOCK),decision=lock['main'],
        history=lock['selection'],since=s['age']+1)
    return s,c['parent'],c['receipt']

def stream(plan,lock,fn,write):
    s,head,receipt=initial(lock)
    def commit(n,entry):vault.record(intent(n),entry,write)
    rows=[]
    snaps={}
    for case in env.schedule(plan['seed']):
        row,receipt=batch(s,case,head,receipt,fn,commit)
        t=row['intent']['t']
        i=s['age']
        vault.record(frame(t),row,write)
        head=sha(frame(t))
        rows.append(row)
        if t%32==0:
            f=snapshot(i)
            vault.record(f,dict(parent=head,state=s,receipt=receipt),write)
            cp=read(f)
            s,receipt=cp['state'],cp['receipt']
            snaps[str(i)]=sha(f)
    return rows,dict(head=head,snapshots=snaps,credits=s['credits'],end=s['age'])

def never(x,h,left,slots,t):return 0
def after(x,h,left,slots,t):return int(left>0 and bool(h) and h[-1][3]>0)
def score(points,start,end):
    active=points[start:end]
    front=active[:32]
    first=lambda pred: next((j for j,z in enumerate(active) if pred(z)),None)
    return dict(all=vault.stats(points),quiet=vault.stats(points[:start]),front=vault.stats(front),
                danger=vault.stats(active),rest=vault.stats(points[end:]),available=active[0]['left'],
                first=active[0]['buy'],delay=first(lambda z:z['buy']),useful=first(lambda z:z['risk'] and z['buy']),
                rebuilt=first(lambda z:z['buy'] and z['risk'] and not z['errors']))
def evaluate_tape(cases,prices,players,rows=None):
    seq=[dict(x=c['panel'],pay=p[str(c['depth'])]) for c,p in zip(cases,prices,strict=True)]
    start=next(i for i,c in enumerate(cases) if c['phase']=='return')
    end=next(i for i,c in enumerate(cases) if c['phase']=='rest')
    points={}
    policies=dict(main=players['main'],prior=sol68.choose,expire=players['main'],never=never,after=after)
    if rows is not None:policies.update({k:v for k,v in players.items() if k!='main'})
    summaries={}
    for k,fn in policies.items():
        out=vault.shadow(fn,seq,True,k!='expire')
        points[k]=out
        summaries[k]=score(out,start,end)
    if rows is not None:
        for i,row in enumerate(rows):
            check(row['intent']['action']==points['main'][i]['buy'],'booking')
            check(row['intent']['left']==points['main'][i]['left'],'wallet')
            check(sum(z['hit']<8 for z in row['items'])==points['main'][i]['errors'],'errors')
    x,y=summaries['main'],summaries['prior']
    criteria=dict(saving=x['quiet']['tests']*2<=y['quiet']['tests'] and x['available']>y['available'],
       recovery=x['front']['useful']*2>=x['front']['bad'],
       coverage=x['danger']['useful']>=y['danger']['useful'],
       income=x['all']['net']>y['all']['net'])
    return dict(start=start+1,end=end,policies=summaries,criteria=criteria,passed=all(criteria.values())),points

def run(plan,lock,players,write=False,progress=False):
    rows,summary=stream(plan,lock,players['main'],write)
    if progress:print('History',summary['end'],flush=True)
    prices=[r['prices'] for r in rows]
    main,arms=evaluate_tape([r['case'] for r in rows],prices,players,rows)
    repeats=[]
    for j,seed in enumerate(plan['replicas']):
        result,_=evaluate_tape(env.schedule(seed),prices,players)
        repeats.append(dict(seed=seed,**result))
        if progress and j%4==3:print('Repeat',j+1,flush=True)
    wins=sum(r['passed'] for r in repeats)
    vault.record(OUT/'replicas.json',repeats,write)
    summary.update(plan=sha(vault.PLAN),lock=sha(vault.LOCK),primary=main,replicas=wins,robust=wins>=12,
                   repeats=sha(OUT/'replicas.json'),changed=lock['selection']['adopted'])
    tape=[dict(t=r['intent']['t'],phase=r['case']['phase'],x=r['intent']['x'],depth=r['case']['depth'],
          arms={k:points[i] for k,points in arms.items()},items=r['items'],checks=r['checks']) for i,r in enumerate(rows)]
    play=dict(summary=summary,tape=tape,choice=lock['selection'])
    vault.record(OUT/'play.json',play,write)
    vault.stamp(vault.STOP,dict(play=sha(OUT/'play.json'),**summary),write,lock['at'])
    return play
