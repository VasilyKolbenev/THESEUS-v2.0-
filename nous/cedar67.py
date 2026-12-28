"""One continuation, no model access to the oracle. Append-only commitments and replay."""
from pathlib import Path
from random import SystemRandom
from itertools import product
from time import time_ns
from copy import deepcopy
from . import cedar66 as prev,device67 as hw,invent67 as mind
from .life65 import sha,digest,check,save,read
world,core,student=prev.world,prev.core,prev.student

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar67'
PLAN=OUT/'plan.json'
STOP=OUT/'closed.json'
WAKE=OUT/'wake.json'
LOCK=OUT/'lock.json'
ORIGIN='d5a018fe2f90c84366643a9b8d089836abe2180f5b6000af5dca5d6308c61f9d'
FILES=['nous/cedar67.py','nous/invent67.py','nous/device67.py','nous/qwen67.py','cedar67.py','PROTOCOL-67.md']

def frame(i):return OUT/'life'/f'{i:05}.json'
def snapshot(i):return OUT/'snapshots'/f'{i:05}.json'
def inputfile(k,j):return OUT/'lab'/k/f'{j}-commit.json'
def resultfile(k,j):return OUT/'lab'/k/f'{j}-result.json'

def origin():
    prev.plan()
    f=prev.snapshot(360)
    c=read(f)
    check(ORIGIN==sha(f)==read(prev.STOP)['snapshots']['360'],'origin')
    check(c['parent']==sha(prev.frame(360))==read(prev.STOP)['head'],'head')
    check(digest(c['state'])==read(prev.frame(360))['state'],'state')
    return c

def protocol(seed):
    return dict(seed=seed,files={k:sha(ROOT/k) for k in FILES},previous=sha(prev.STOP),origin=ORIGIN,
         cases=hw.cases(seed),table=hw.bench(seed),questions=hw.exam(seed))

def plan():
    x=read(PLAN)
    check(x==dict(at=x['at'],**protocol(x['seed'])),'plan')
    return x

def verify_file(f,content,write):
    if write:save(f,content)
    check(read(f)==content,'mismatch '+str(f))

def stamp(f,content,write,after):
    if write and not f.exists():save(f,dict(at=time_ns(),**content))
    z=read(f)
    check(z==dict(at=z['at'],**content) and z['at']>after,'seal '+str(f))
    return z

def install_plan():
    check(not PLAN.exists() and not list((prev.ROOT/'runtime/cedar66').glob('tick-*.json')),'existing history')
    prev.reproduce()
    origin()
    save(PLAN,dict(at=time_ns(),**protocol(SystemRandom().getrandbits(52))))
    print('Plan',sha(PLAN),flush=True)
    _,_,_,_,_,z=initial(True)
    print(z['brief'],flush=True)

def old_read(s,p,old):
    # A single positive shift is echoed by either device.
    if old['tool']=='skip':return dict(station=old['initial'],effect=0,reply=None,fee=0.)
    reply=[(v+old['shift'])%4 for v in p['timing'][old['tool'][0]]]
    return dict(**world.choose(s,p,old,reply),fee=student.PRICE)

def tick(s,spec,parent,receipt,early=False,commit=None):
    n=s['age']+1
    before=digest(s)
    panel,key=world.apparatus(spec,core.pulse(s))
    inherited=student.propose(s,panel)
    plans={e['name']:mind.design(s,panel,e) for e in s['lab']['proposals'] if e['word']!='-'}
    selected=s['lab']['route'] if not early else None
    treatment=mind.design(s,panel,selected)
    policy=dict(main=treatment,options=plans,old=inherited,prior=before,public=panel)
    if commit:commit(n,policy)
    legacy=old_read(s,panel,inherited)
    def score(live):
        h=world.hidden(spec,key,panel,live)
        def run(plan,yoked=False):
            response=hw.trace(plan['word'],0 if (live if not yoked else bool(spec['seed']%2)) else spec['depth'])
            who,effect=mind.choose(plan,response)
            return world.score(s,panel,h,dict(station=who,effect=effect,reply=response),round(mind.UNIT*len(response),4))
        outcomes={k:run(v) for k,v in plans.items()}
        old=world.score(s,panel,h,{k:v for k,v in legacy.items() if k!='fee'},legacy['fee'])
        return dict(**outcomes,old=old,passive=run(mind.design(s,panel,None)),yoked=run(treatment,True),
                    actual=old if early else run(treatment))
    pairs={str(i):score(bool(i)) for i in [0,1]}
    out=pairs[str(int(spec['live']))]['actual']
    h=world.hidden(spec,key,panel,spec['live'])
    if early:mind.observe(s,panel,out,h)
    feedback=dict(cal=h['cal'],miss=h['miss'],hit=out['hit'],brier=out['brier'],receipt=receipt)
    core.advance(s,s['model'],panel,out,feedback,train=False)
    s['credits']-=out['fee']
    receipt=h['truth'][2*out['keep']+1]
    return dict(i=n,prior=before,parent=parent,state=digest(s),spec=spec,policy=policy,hidden=h,
                paired=pairs,actual=out,credits=s['credits']),receipt

def advance(s,parent,receipt,cases,write,early=False):
    rows=[]
    def commit(n,policy):verify_file(OUT/'before'/f'{n:05}.json',policy,write)
    for spec in cases:
        row,receipt=tick(s,spec,parent,receipt,early,commit)
        i=row['i']
        verify_file(frame(i),row,write)
        parent=sha(frame(i))
        if (i-360)%16==0:
            verify_file(snapshot(i),prev.old.checkpoint(s,receipt,parent),write)
            saved=read(snapshot(i))
            s,receipt=saved['state'],saved['receipt']
        rows.append(row)
    return s,parent,receipt,rows

def initial(write=False):
    p=plan()
    ck=origin()
    s,h,r,rows=advance(mind.migrate(ck['state']),ck['parent'],ck['receipt'],p['cases'][:16],write,True)
    check(mind.request(s),'no call for research')
    wake=stamp(WAKE,dict(plan=sha(PLAN),prior=sha(snapshot(376)),brief=mind.brief(s,p['table'])),write,p['at'])
    return p,s,h,r,rows,wake

def evaluate(j,raw,seen,p):
    if j==4:
        check(len(raw)==8 and all(len(w)==7 and set(w)<=set('0123') for w in raw),'exam format')
        answers=[raw[i:i+2] for i in range(0,8,2)]
        truth=[hw.pair(w) for w in p['questions']]
        return dict(words=p['questions'],pred=answers,seen=truth,correct=sum(x==y for x,y in zip(answers,truth)))
    idea,w,x,y=raw
    idea=' '.join(idea.split()) or '(empty)'
    check(mind.valid(idea,w,x,y),'format only')
    actual=hw.pair(w) if w!='-' else ['-','-']
    novel=w!='-' and w not in [r['word'] for r in seen] and w not in [v[0] for v in p['table']]
    return dict(idea=idea,word=w,pred=[x,y],seen=actual,novel=novel,
                exact=actual==[x,y] and w!='-',distinct=actual[0]!=actual[1])

def history(k,add=None,expected=None):
    check(k in mind.MODELS,'key')
    p=plan()
    z=read(WAKE)
    check(z['plan']==sha(PLAN),'source')
    after=z['at']
    head=sha(WAKE)
    rows=[]
    for j in range(5):
        f=inputfile(k,j)
        q=mind.prompt(z['brief'],rows,p['questions'])
        create=add is not None and not f.exists()
        if not create and not f.exists():return rows,q,head,after
        if create:
            check(not LOCK.exists() and j==expected,'unexpected trial')
            if j<4:
                check(len(add)==4 and mind.valid((' '.join(add[0].split()) or '(empty)'),*add[1:]),'format only')
            else:check(len(add)==8 and all(len(w)==7 and set(w)<=set('0123') for w in add),'format only')
            save(f,dict(at=time_ns(),prompt=q,raw=add,parent=head,model=k))
        c=read(f)
        check(c==dict(at=c['at'],prompt=q,raw=c['raw'],parent=head,model=k) and c['at']>after,'intention')
        value=evaluate(j,c['raw'],rows,p)
        g=resultfile(k,j)
        result=stamp(g,dict(commit=sha(f),value=value),create,c['at'])
        rows.append(value)
        head,after=sha(g),result['at']
        if create:add=None
    check(add is None,'completed')
    return rows,None,head,after

def ledgers():
    all_rows={}
    entries=[]
    heads={}
    last=0
    for k in mind.MODELS:
        rows,_,head,at=history(k)
        check(len(rows)==5,'open trial '+k)
        f=rows[3]
        charge=round(sum(2*mind.UNIT*len(t['word']) for t in rows[:4] if t['word']!='-'),4)
        entries.append(dict(name=k,word=f['word'],pred=f['pred'],idea=f['idea'],charge=charge,
                    accepted=f['novel'] and f['exact'] and f['distinct'] and f['idea']!='(empty)'))
        heads[k],last,all_rows[k]=head,max(at,last),rows
    return entries,all_rows,heads,last

def controls(p):
    stats=[]
    for n in range(1,7):
        words=[''.join(t) for t in product('0123',repeat=n)]
        hits=[w for w in words if len(set(hw.pair(w)))==2]
        robust=[w for w in hits if hw.pair(w,3)==hw.pair(w)]
        stats.append(dict(length=n,n=len(words),hits=len(hits),stable=len(robust),first=next(iter(hits),None)))
    # Prefix test copies the shortest already divergent section which fits on the console.
    prefixes=[w[:i+1] for w,a,b in p['table'] for i in range(min(len(w),6)) if a[i]!=b[i]]
    word=min(prefixes,key=len,default=None)
    return dict(by_size=stats,prefix=word,prefix_traces=hw.pair(word) if word else [],
                prefix_transfer=hw.pair(word,3) if word else [],regular=hw.pair('1230'),fused=hw.pair('1230',3))

def block(rows):
    results={}
    pairs=[r for r in rows if r['spec']['mode'] in 'VM']
    for k in rows[0]['paired']['0']:
        samples=[r['paired'][str(int(r['spec']['live']))][k] for r in rows]
        results[k]=dict(**prev.old.totals(samples),both=sum(all(r['paired'][t][k]['located'] for t in '01') for r in pairs),
                spent=round(sum(v['fee'] for v in samples),4),unknown=sum(v['effect']=='?' for v in samples))
    return dict(n=len(rows),pairs=len(pairs),results=results)

def replay(write=False):
    p,s,h,r,rows,wake=initial()
    entries,books,heads,last=ledgers()
    before=digest(s)
    mind.install(s,entries)
    route=s['lab']['route']
    lock=stamp(LOCK,dict(parent=h,plan=sha(PLAN),before=before,state=digest(s),heads=heads,lab=s['lab']),write,last)
    s,h,r,tail=advance(s,sha(LOCK),r,p['cases'][16:],write)
    rows.extend(tail)
    groups=[block(group) for group in (rows[:16],rows[16:80],rows[80:])]
    a,b=groups[1:]
    def advantage(g):
        v=g['results']
        return v['actual']['both']==g['pairs'] and v['actual']['perfect']>max(v[k]['perfect'] for k in ['old','passive','yoked'])
    ctrl=controls(p)
    criteria=dict(invention=bool(route),forecast=bool(route and books[route['name']][4]['correct']==4),
        useful=advantage(a),transfer=advantage(b),
        economics=a['results']['actual']['net']-s['lab']['charged']>max(a['results'][k]['net'] for k in ['old','passive','yoked']))
    closure=dict(plan=sha(PLAN),lock=sha(LOCK),head=h,snapshots={str(i):sha(snapshot(i)) for i in range(376,473,16)},
         groups=groups,controls=ctrl,criteria=criteria,credits=s['credits'])
    stamp(STOP,closure,write,lock['at'])
    data=dict(summary=closure,lab=s['lab'],models=books,rows=rows,bench=p['table'])
    verify_file(OUT/'play.json',data,write)
    return data
