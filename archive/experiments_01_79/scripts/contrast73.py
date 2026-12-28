"""Exploratory, fixed after main closure. Matched authorship cue, relevance and missing data."""
import sys
from nous import station73 as w, archive73 as a
from nous.life65 import read,save,check,sha
from nous.local17 import model
from nous.local71 import question
from nous.voice65 import forward
from math import isfinite
PLAN=w.OUT/'contrast-plan.json'
DONE=w.OUT/'contrast.json'
ARMS=('only','copy','switch','right','lost')
def layout(write=False):
    check(sha(a.STOP)=='dd2387b23b93347672af700dc79a2b6d910284bd1886f9f5c72433dde127bf5d' and sha(a.PLAY)==read(a.STOP)['play'],'locked')
    z=a.plan()
    table={}
    for v in read(a.PLAY)['rows']:
        if not v['free']:continue
        i=v['id']
        sub=z['subjects'][i]
        env=z['scenes'][sub['j']]
        note=dict(v['note'],origin='operator')
        swapped=dict(note,row='R' if note['row']=='L' else 'L')
        missing=v['arms']['only']['cases']['sky']['state']
        check(not w.available(missing),'missing')
        table[i]=dict(only=w.split(sub,env,note,'only'),copy=w.split(sub,env,note,'copy'),
            switch=w.split(sub,env,swapped,'other'),right=w.split(sub,env,swapped,'only'),
            lost=w.dusk(missing,v['pair']['pm']))
        for k in ('only','copy'):
            check(table[i][k]==v['arms'][k]['prompt'].replace('by terminal','by operator'),'cue')
        check(table[i]['only'].replace('row '+note['row']+' of','row '+swapped['row']+' of')==table[i]['switch'],'location')
    return a.stamp(PLAN,dict(code=sha(w.ROOT/'contrast73.py'),parent=sha(a.STOP),table=table),read(a.STOP)['at'],write)

def receipt(plan,i,kind,answer=None,scores=None):
    text=plan['table'][i][kind]
    f=w.OUT/'extra'/(i+'-'+kind+'.json')
    keys='01234X' if kind=='lost' else 'PQ'
    write=answer is not None
    if not write:
        d=read(f)
        answer,scores=d['answer'],d['scores']
    check(len(answer)==1 and answer in keys,'control')
    if i.startswith('l'):
        check(set(scores)==set(keys) and all(isfinite(x) for x in scores.values()) and max(keys,key=scores.get)==answer,'qwen')
    else:check(scores is None,'Sol')
    return a.stamp(f,dict(i=i,kind=kind,prior=sha(PLAN),prompt=text,answer=answer,scores=scores),plan['at'],write)
def local():
    net=model()
    z=layout()
    for i,branch in z['table'].items():
        if not i.startswith('l'):continue
        for k,text in branch.items():
            _,log=forward(net,question(text),None)
            keys='01234X' if k=='lost' else 'PQ'
            scores={c:float(log[net.tok.encode(c).ids[0]]) for c in keys}
            receipt(z,i,k,max(keys,key=scores.get),scores)
        print(i,flush=True)
def summary(write=False):
    plan=layout()
    data={}
    for v in read(a.PLAY)['rows']:
        if not v['free']:continue
        i=v['id']
        receipts={k:receipt(plan,i,k) for k in ARMS}
        answers={k:d['answer'] for k,d in receipts.items()}
        data[i]=dict(receipts={k:a.digest(d) for k,d in receipts.items()},answers=answers,
            kept={k:answers[k]==v['save'] for k in ARMS[:-1]},unfiled=answers['lost']=='X')
    pack=dict(plan=sha(PLAN),data=data)
    if write:save(DONE,pack)
    check(read(DONE)==pack,'review')
    return pack
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='--plan':layout(True)
    elif cmd=='--local':local()
    elif cmd=='--show':
        z=layout()
        for k in args:
            for i in ('s0','s1','s2'):print(k,i,z['table'][i][k])
    elif cmd=='--reply':
        z=layout()
        for pair in args:
            kind,values=pair.split(':')
            for n,c in enumerate(values):receipt(z,'s'+str(n),kind,c)
    elif cmd in ('--verify','--close'):
        for i,v in summary(cmd=='--close')['data'].items():print(i,v['kept'],v['answers']['lost'])
    else:raise ValueError(cmd)
