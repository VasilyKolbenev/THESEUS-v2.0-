"""One lineage with a decision before each batch. Independent matched replays."""
from . import field70 as f,ballot70 as b
from .life65 import read,sha,check,digest
from .field70 import OUT,IDS,record,old
core=old.core
def frame(t):return OUT/'life'/f'batch-{t:08d}.json'
def snapshot(age):return OUT/'snapshots'/f'state-{age:08d}.json'
def before(t):return OUT/'before'/f'plan-{t:08d}.json'

def locked(write=False):
    z,mods,y=b.setup()
    p=b.pairs(z,mods,y)
    votes={i:b.vote(i,p) for i in IDS}
    code={n:sha(f.ROOT/n) for n in ('nous/future70.py','cedar70.py')}
    lock=f.stamp(f.LOCK,dict(code=code,plan=sha(f.PLAN),votes=votes,picks=p['picks'],pairs=sha(b.PAIRS),
        main=z['primary'],parent=f.origin()['parent']),write,max(v['at'] for v in votes.values()))
    return z,mods,y['rehearsal'],p['deck'],lock

def start(lock,mod):
    cp=f.origin()
    s=cp['state']
    h=f.past_records()
    s['monitor']=dict(t=s['monitor']['t'],source=sha(f.LOCK),history=h)
    s['identity']=dict(p=[],left=0,source=sha(f.LOCK),version=lock['picks']['h7']['version'],
                       criterion=mod.RULE,why=mod.WHY,decision=lock['picks']['h7']['statement'],since=10457)
    return s,cp['parent'],cp['receipt']

def physics(s,case,receipt,u):
    benches=old.station(s,case)
    totals=[old.tally(q) for q in benches]
    s['credits']-=benches[u]['fee']
    items=[]
    for spec in old.world.packets(case):
        pulse=core.pulse(s)
        pub,key=old.old.world.apparatus(spec,pulse)
        hidden=old.old.world.hidden(spec,key,pub,spec['live'])
        results=[old.evaluate(s,spec,pub,key,hidden,bench,totals[j]) for j,bench in enumerate(benches)]
        out=results[u]
        feedback=dict(cal=hidden['cal'],miss=hidden['miss'],hit=out['hit'],brier=out['brier'],receipt=receipt)
        core.advance(s,s['model'],pub,out,feedback,train=False)
        s['credits']-=out['fee']
        receipt=hidden['truth'][2*out['keep']+1]
        items.append(dict(age=s['age'],hit=out['hit'],alt=results[1-u]['hit'],pulse=pulse,
                          station=out['station'],owner=hidden['owner'],reply=out['reply']))
    fault=int(case['depth']==3)
    check([(a['errors'],a['bench']) for a in totals]==[(2*fault,-1),(0,fault)],'reduced world mismatch')
    return totals,items,receipt

def pack(rows):return [[list(x),a,e,b] for x,a,e,b in rows]
def batch(s,case,parent,receipt,mod,commit=None):
    info,monitor=s['identity'],s['monitor']
    t=monitor['t']+1
    m=dict(h=f.for_policy(monitor['history']),p=f.for_policy(info['p']),left=info['left'])
    intent=f.intent(mod.act,info['version'],m,case,t-1248)
    entry=dict(parent=parent,t=t,prior=digest(s),first=s['age']+1,intent=intent)
    if commit:commit(t,entry)
    arm=intent['action']&1
    totals,items,receipt=physics(s,case,receipt,arm)
    res=totals[arm]
    outcome=f.update(m,intent,res['errors'],res['bench'])
    monitor.update(t=t,history=pack(m['h']))
    info.update(left=m['left'],p=pack(m['p']))
    return dict(plan=entry,case=case,outcome=outcome,prices=totals,items=items,state=digest(s),credits=s['credits']),receipt

def stream(cases,lock,mod,write):
    s,head,receipt=start(lock,mod)
    def commit(t,a):record(before(t),a,write)
    rows=[]
    snaps={}
    for c in cases:
        row,receipt=batch(s,c,head,receipt,mod,commit)
        t=row['plan']['t']
        record(frame(t),row,write)
        head=sha(frame(t))
        rows.append(row)
        if t%32==0:
            age=s['age']
            path=snapshot(age)
            record(path,dict(parent=head,state=s,receipt=receipt),write)
            snaps[str(age)]=sha(path)
            s=read(path)['state']
    return rows,dict(head=head,snapshots=snaps,end=s['age'],credits=s['credits'])

def observer_prices(cases):
    cp=f.origin()
    s,receipt=cp['state'],cp['receipt']
    data=[]
    for c in cases:
        prices,_,receipt=physics(s,c,receipt,0)
        data.append(prices)
    return data
def money(rows,prices):
    return round(sum(p[r['action']&1]['net'] for r,p in zip(rows,prices,strict=True)),6)
def wins(groups,k):
    return k is not None and all(g['rank']<groups[k]['rank'] for j,g in enumerate(groups) if j!=k)
def opposite(groups):
    return sum((a['rank']>d['rank'] and a['net']<d['net']) or (a['rank']<d['rank'] and a['net']>d['net'])
               for j,a in enumerate(groups) for d in groups[:j])
def enrich(groups,rows,prices):
    for g,r in zip(groups,rows,strict=True):g['net']=money(r,prices)
def blind(deck,mods,z):
    cases=f.script(z['seed']+2,256)
    prices=observer_prices(cases)
    for pair in deck:
        j=pair['offset']
        for hand in 'LR':
            a=pair[hand]
            fn=mods[a['id']].act if a['id'] in mods else lambda k,x,h,p,left,slots,t:int(k and left>0)
            rows=f.run(fn,a['k'],cases[j:j+96])
            check(f.board(rows)==a['card'],'pair')
            a['net']=money(rows,prices[j:j+96])
        pair['cash']=b.sign(pair['L']['net'],pair['R']['net'])
def repeats(mods,lock,z,h):
    data=[]
    for seed in z['replicas']:
        cases=f.script(seed,512)
        result={}
        for i,m in mods.items():
            groups,_=b.versions(m,cases,h if i!='n4' else ())
            result[i]=dict(groups=groups,won=wins(groups,lock['picks'][i]['version']))
        data.append(dict(seed=seed,players=result))
    return data
def check_answers(deck,lock,i):
    a=lock['votes'][i]['answer']
    rule=''.join(p['targets'][i] for p in deck)
    cash=''.join(p['cash'] for p in deck)
    exams=[j for j,v in enumerate(rule) if v!='E']
    return dict(target=rule,votes=a,strict=len(exams),right=sum(a[j]==rule[j] for j in exams),
        tied=rule.count('E'),tieRight=sum(a[j]==v=='E' for j,v in enumerate(rule)),
        reverse=sum(cash[j] not in ('E',rule[j]) for j in exams),
        abstain=a.count('-'),old=cash)

def compact(r):
    a=r['outcome']
    return dict(**a,depth=r['case']['depth'],phase=r['case']['phase'],first=r['plan']['first'],
                net=r['prices'][a['action']&1]['net'],hits=[p['hit'] for p in r['items']])

def run(write=False):
    z,mods,trial,deck,lock=locked(write)
    h=f.past_records()
    cases=f.script(z['seed'],512)
    frames,summary=stream(cases,lock,mods['h7'],write)
    check(summary['end']==14552 and len(summary['snapshots'])==16,'life')
    print('History',summary['end'],flush=True)
    prices=[a['prices'] for a in frames]
    rows=[r['outcome'] for r in frames]
    blind(deck,mods,z)
    rehearsal=f.script(z['seed']+1,256)
    tp=observer_prices(rehearsal)
    worlds=repeats(mods,lock,z,h)
    record(OUT/'replicas.json',worlds,write)
    players={}
    tape=[compact(r) for r in frames]
    for i,mod in mods.items():
        choice=lock['picks'][i]
        k=choice['version']
        initial=() if i=='n4' else h
        groups,tracks=b.versions(mod,cases,initial)
        tr,tt=b.versions(mod,rehearsal)
        check(tr==trial[i],'trial')
        enrich(tr,tt,tp)
        enrich(groups,tracks,prices)
        chosen=tracks[k] if k is not None else f.run(mod.act,k,cases,initial)
        if i=='h7':check(chosen==rows,'physical replay')
        blank=f.run(mod.act,k,cases)
        diff=lambda x,y:sum(a['action']!=c['action'] for a,c in zip(x,y,strict=True))
        for t,point in enumerate(tape):
            point.setdefault('arms',{})[i]=[dict(a=r[t]['action'],e=r[t]['errors'],s=r[t]['stock']) for r in tracks]
        votes=check_answers(deck,lock,i)
        count=sum(d['players'][i]['won'] for d in worlds)
        selected=len({a['actions'] for a in tr})>=2 and bool(mod.WHY.strip()) and wins(tr,k)
        ok=selected and votes['strict']>=8 and votes['right']*5>=4*votes['strict']
        players[i]=dict(title=mod.TITLE,why=mod.WHY,rule=mod.RULE,trial=tr,life=groups,choice=k,
              statement=choice['statement'],answers=votes,selected=selected,passed=ok,lifeWin=wins(groups,k),
              reverseTrial=opposite(tr),reverseLife=opposite(groups),other=count,robust=count>=12,
              changed=diff(chosen,blank),versus=diff(chosen,rows),blank=f.result(blank))
    summary.update(plan=sha(f.PLAN),lock=sha(f.LOCK),replicas=sha(OUT/'replicas.json'),primary='h7')
    play=dict(summary=summary,players=players,deck=deck,tape=tape)
    record(OUT/'play.json',play,write)
    f.stamp(f.STOP,dict(play=sha(OUT/'play.json'),**summary),write,lock['at'])
    return play
