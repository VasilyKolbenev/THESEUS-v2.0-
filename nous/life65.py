"""One append-only timeline with paired interventions, checkpoint restore and offline auditing."""
from copy import deepcopy
from collections import Counter
import json
import hashlib
import time
from pathlib import Path
from random import SystemRandom
from . import noetic5 as brain,island65 as sim,voice65

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'life65'
PLAN=OUT/'plan.json'
STOP=OUT/'closed.json'
TRUNK=OUT/'life'
FILES=['nous/noetic5.py','nous/island65.py','nous/life65.py','nous/voice65.py','nous/flow4.py',
       'nous/local17.py','noetic65.py','PROTOCOL-65.md']
def dump(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':')).encode('utf-8')
def digest(x):
    return hashlib.sha256(dump(x)).hexdigest()
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads(f.read_text('utf-8'))
def save(f,x):
    f.parent.mkdir(parents=True,exist_ok=True)
    data=dump(x)
    if f.exists():
        if f.read_bytes()!=data:raise ValueError('Different data '+str(f))
        return
    with f.open('xb') as fp:fp.write(data)
def check(test,msg):
    if not test:raise ValueError(msg)
def tracked():return {s:sha(ROOT/s) for s in FILES}

def prepare():
    if PLAN.exists():raise FileExistsError(PLAN)
    seed=SystemRandom().getrandbits(52)
    table=sim.timetable(seed)
    save(PLAN,dict(files=tracked(),seed=seed,at=time.time_ns(),worlds=table,
                  llm=[i+1 for i in range(96,168) if (i-96)%24<8]))
    print('Plan',sha(PLAN))

def plan():
    x=read(PLAN)
    check(x['files']==tracked() and x['worlds']==sim.timetable(x['seed']),'plan')
    check(x['llm']==[i+1 for i in range(96,168) if (i-96)%24<8],'LLM sample')
    return x

def frame(i):return TRUNK/f'{i:05}.json'
def snapshot(i):return OUT/'snapshots'/f'{i:05}.json'
def checkpoint(state,receipt,parent):
    return dict(state=state,receipt=receipt,parent=parent)

def step(state,spec,receipt,parent,foreign=None,learn=True):
    pulse=brain.pulse(state)
    pub,h=sim.make(spec,pulse)
    model=state['model'] or brain.fit([])
    if foreign is None:
        runs=dict(intact=sim.trial(lambda p,q:brain.decide(model,p,q),pub,h))
    else:
        runs=sim.compare(state,pub,h,foreign)
    x=runs['intact']
    prev=state['queue']
    redeemed=int(prev['value']==receipt) if prev is not None else None
    feedback=dict(cal=h['cal'],miss=h['miss'],hit=x['hit'],brier=x['brier'],receipt=receipt)
    brain.advance(state,model,pub,x,feedback,train=learn)
    receipt=h['truth'][2*x['keep']+1]
    row=dict(i=state['age'],parent=parent,spec=spec,public=pub,hidden=h,runs=runs,
             redeemed=redeemed,trace=state['drive'],split=model['split'],info=model['info'],
             used=pulse,credits=state['credits'],state=digest(state))
    return row,receipt

def totals(rows):
    n=len(rows)
    out={k:sum(r[k] for r in rows) for k in ('hit','own','outside','n','perfect','tests','archive','net')}
    out['brier']=sum(r['brier'] for r in rows)/n
    out['days']=n
    out['net']=round(out['net'],5)
    return out

def report(rows):
    result={}
    for phase in ('school','cross','prism','echo','clean'):
        data=[r for r in rows if r['spec'][0] in (('cross','prism') if phase=='clean' else (phase,))]
        g={k:totals([r['runs'][k] for r in data]) for k in data[0]['runs']}
        g['modes']={m:totals([r['runs']['intact'] for r in data if r['spec'][1]==m]) for m in 'NWVM'}
        g['selected']=sum(r['runs']['intact']['groups']==[int(i==r['hidden']['owner']) for i in range(len(r['public']['rows']))] for r in data)
        result[phase]=g
    clean=result['clean']
    def each(fn):
        return all(fn(result[t]) for t in ('cross','prism'))
    tests=dict(binding=each(lambda s:s['selected']>=20),
        forecast=each(lambda s:s['intact']['perfect']>=20 and s['intact']['brier']<.1),
        dependence=each(lambda s:all(s['intact']['perfect']-s[k]['perfect']>=6 for k in ('cut','graft'))),
        pathways=all(clean['intact']['archive']-clean[k]['archive']>=3 and
                    clean['intact']['own']-clean[k]['own']>=10 and clean['intact']['outside']>=clean[k]['outside']-2 and
                    sum(r['runs'][k]['checks']!=r['runs']['intact']['checks'] for r in rows[96:144])>=10 for k in ('cut','graft')),
        restore=all(r['runs']['intact']==r['runs']['restore']==r['runs']['sham'] for r in rows[96:]),
        rivals=each(lambda s:all(s['intact']['net']>=s[k]['net']+1 for k in ('table','nearest','simple'))),
        replay=result['echo']['intact']['perfect']>=20)
    return dict(stats=result,tests=tests,strict=all(tests.values()))

def run(write=False):
    p=plan()
    state=brain.fresh()
    receipt=None
    parent=sha(PLAN)
    other=None
    rows=[]
    for i,spec in enumerate(p['worlds'],1):
        if i==97:
            other=sim.foreign(state['diary'])
        row,receipt=step(state,spec,receipt,parent,other,i<=96)
        if write:save(frame(i),row)
        check(row==read(frame(i)),'tick '+str(i))
        parent=sha(frame(i))
        rows.append(row)
        if i in (24,48,72,96,120,144,168):
            snap=checkpoint(state,receipt,parent)
            if write:save(snapshot(i),snap)
            check(snap==read(snapshot(i)),'snapshot')
            # Actual off/on: the next tick can only use the serialized state.
            ck=read(snapshot(i))
            state,receipt=ck['state'],ck['receipt']
    s=report(rows)
    z=dict(scores=s,head=parent,plan=sha(PLAN),twin=other['split'],
           snapshots=[sha(snapshot(i)) for i in range(24,169,24)])
    if write and not STOP.exists():save(STOP,dict(at=time.time_ns(),**z))
    locked=read(STOP)
    check(locked==dict(at=locked['at'],**z) and locked['at']>p['at'],'archive')
    return rows,z

def llm(write=False):
    p=plan()
    rows,z=run()
    diary=read(snapshot(96))['state']['diary']
    head=voice65.prompt(diary)
    if write:
        from .local17 import model
        net=model()
        cache,_=voice65.forward(net,head)
        print('History length',cache[0],flush=True)
    logs=[]
    for i in p['llm']:
        row=rows[i-1]
        for kind in ('raw','assisted'):
            s=voice65.query(row['public'],row['runs']['intact'],kind=='assisted')
            f=OUT/'voice'/f'{i}-{kind}.json'
            if write and not f.exists():
                logits=voice65.answer(net,head,s,cache,len(row['public']['rows']))
                save(f,dict(i=i,kind=kind,at=time.time_ns(),logits=logits,question=s,prefix=digest(head),lock=sha(STOP)))
            log=read(f)
            check(log['i']==i and log['kind']==kind and log['question']==s and log['prefix']==digest(head) and
                  log['lock']==sha(STOP) and log['at']>read(STOP)['at'],'raw LLM')
            logs.append(dict(**log,score=voice65.grade(log['logits'],row)))
        if write:print('Paired Qwen',i,flush=True)
    scores={k:totals([x['score'] for x in logs if x['kind']==k]) for k in ('raw','assisted')}
    scores['reference']=totals([rows[i-1]['runs']['intact'] for i in p['llm']])
    out=dict(**z,rows=rows,voice=logs,qwen=scores,headText=head)
    if write:save(OUT/'play.json',out)
    check(read(OUT/'play.json')==out,'play')
    return out

def resume(n):
    """Continue the one canon after lock. Does not enter the test aggregates."""
    check(1<=n<=256,'bounded continuation')
    p=plan()
    check(read(STOP)['snapshots'][-1]==sha(snapshot(168)),'start')
    ck=read(snapshot(168))
    state,receipt,parent=ck['state'],ck['receipt'],ck['parent']
    folder=ROOT/'runtime'/'noetic5'
    existing=sorted(folder.glob('tick-*.json'))
    for i in range(169,169+len(existing)+n):
        f=folder/f'tick-{i:08}.json'
        if i<169+len(existing):check(f==existing[i-169],'gap')
        rnd=sim.Random(p['seed']+i)
        spec=['cross',rnd.choice('NWVM'),rnd.getrandbits(52)]
        row,receipt=step(state,spec,receipt,parent)
        if i>=169+len(existing):save(f,row)
        else:check(read(f)==row,'live chain')
        parent=sha(f)
    print('Кедр',state['age'],'credits',round(state['credits'],2),'split',state['model']['split'],'head',parent)
