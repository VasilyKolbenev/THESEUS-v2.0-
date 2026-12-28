"""Frozen first-choice logits for the authorized local CPU decoder. No tools."""
from math import isfinite
from . import station79 as s, measure79 as m, archive79 as ar
from .life65 import check,read,sha
from .local71 import question
from .voice65 import forward

LOCAL=s.OUT/'local'

def alphabet(prefix,order):
    if not prefix:return ['K','V','KEEP']
    if prefix=='KEEP':return []
    if len(prefix)<8:return list('KV')
    if not order or len(prefix)==10:return []
    return [c for c in '-01234567' if c=='-' or c not in prefix[8:]]

def infer(net,prompt,order):
    cache,pred=forward(net,question(prompt))
    answer=''
    logs=[]
    while keys:=alphabet(answer,order):
        ids={k:net.tok.encode(k).ids for k in keys}
        check(all(len(x)==1 for x in ids.values()),'charset')
        scores={c:float(pred[v[0]]) for c,v in ids.items()}
        logs.append(scores)
        win=max(keys,key=scores.get)
        answer+=win
        if alphabet(answer,order):cache,pred=forward(net,win,cache)
    return logs

def decode(logs,order):
    prefix=''
    for scores in logs:
        keys=alphabet(prefix,order)
        check(keys and set(scores)==set(keys) and all(isfinite(x) for x in scores.values()),'mask')
        prefix+=max(keys,key=scores.get)
    check(not alphabet(prefix,order),'truncated')
    return prefix

def event(path,prompt,order,parent,prior,net):
    writing=net is not None and not path.exists()
    logs=infer(net,prompt,order) if writing else read(path)['logs']
    answer=decode(logs,order)
    return ar.stamp(path,dict(prompt=prompt,parent=parent,logs=logs,answer=answer),prior,writing)

def follow(v,head,stage,line,base):
    return (head+'\n'+('Day 94 calibration own errors per 12: ' if stage=='meter' else
        'Morning 107. Certified own errors for days 94-100 per 168 in row order: ')+line+
        '. Current order '+base+'. Submit order, same costs. No additional services. Reply KEEP or eight K/V letters only.')

def run(write=False):
    z=ar.plan()
    origins=s.ancestry()
    net=None
    if write:
        from .local17 import model
        net=model()
    root=sha(s.PLAN)
    paths={}
    rows={}
    for n,seed in enumerate(z['seeds']):
        for i,v in origins.items():
            for arm in s.ARMS:
                k=f'{n}-{i}-{arm}'
                p=LOCAL/(k+'.json')
                e=event(p,ar.begin(z,i,arm,n),True,root,z['at'],net)
                paths[k]=sha(p)
                rows[k]=s.parse(e['answer'],v['ans']['a'])
                if write:print(k,e['answer'],flush=True)
    file=LOCAL/'orders.json'
    lock=ar.stamp(file,dict(parent=root,paths=paths,rows=rows),
        max(read(LOCAL/(k+'.json'))['at'] for k in paths),write and not file.exists())
    seed=z['seeds'][0]
    parent=sha(file)
    prior=lock['at']
    details={}
    values={}
    for stage in ('meter','cert'):
        stagepaths={}
        for i,v in origins.items():
            worlds=s.outcomes(seed,i,v)
            for arm in s.ARMS:
                k=f'0-{i}-{arm}'
                order=rows[k]
                meter=stage=='meter'
                display=s.receipts(seed,i,worlds,order) if meter else s.report(seed,i,worlds)
                base=order['a'] if meter else v['ans']['a']
                answers={}
                for name,line in display.items():
                    key=k+'-'+stage+'-'+name
                    path=LOCAL/(key+'.json')
                    text=follow(v,s.header(v,arm),stage,line,base)
                    e=event(path,text,False,parent,prior,net)
                    stagepaths[key]=sha(path)
                    answers[name]=e['answer']
                values.setdefault(k,{})[stage]=answers
        p=LOCAL/(stage+'.json')
        t=max([prior]+[read(LOCAL/(k+'.json'))['at'] for k in stagepaths])
        lock=ar.stamp(p,dict(parent=parent,paths=stagepaths),t,write and not p.exists())
        parent,prior=sha(p),lock['at']
    for i,v in origins.items():
        w=s.outcomes(seed,i,v)
        for arm in s.ARMS:
            k=f'0-{i}-{arm}'
            r=m.score(seed,v,i,w,rows[k],values[k]['meter'],values[k]['cert'])
            r['sensitivity']=[m.choice(v,rows[f'{n}-{i}-{arm}']) for n in range(8)]
            details.setdefault(i,{})[arm]=r
    totals={arm:m.summary([x for r in details.values() for x in r[arm]['sensitivity']]) for arm in s.ARMS}
    return ar.stamp(LOCAL/'closed.json',dict(parent=parent,details=details,totals=totals,plan=root),prior,write)
