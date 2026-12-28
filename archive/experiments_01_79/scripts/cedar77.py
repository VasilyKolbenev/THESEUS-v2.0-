"""Replay a locked study with no network or access to a model for --verify."""
import sys
from nous import station77 as w, archive77 as a,measure77 as m
from nous.life65 import read,save,sha,check,digest
from nous.archive73 import stamp

def authors():
    a.freeze()
    from nous import agent77_a0,agent77_a1,agent77_c1,agent77_d1
    return dict(zip(w.IDS,[v.choose for v in (agent77_a0,agent77_a1,agent77_c1,agent77_d1)]))

def local_stats(z):
    src={j:a.local_row(z,j) for j in z['screens']}
    out=[]
    for i,v in z['lines'].items():
        for world,stream in w.build(v['before'],z['runs'][0]).items():
            risk=stream[-1][0]
            answers={k:src[z['keys'][i+'-'+world+'-'+k]]['action'] for k in ('archive','empty')}
            cert=tuple(x[1] for x in stream[:-w.LAG])
            answers['recent']=m.policy('recent')(v['before'],v['old'],cert,(),{})[1]
            out.append(dict(id=i,world=world,answers=answers,oracle=w.action(risk),
                       loss={k:round(m.cost(risk,t)/192,6) for k,t in answers.items()}))
    return dict(rows=out,heads={j:digest(r) for j,r in src.items()},unique=len(src))

def simulate(z):
    agents=authors()
    rows=[]
    baselines={}
    for i,v in z['lines'].items():
        group=v['world']
        store={k:{name:[] for name in ('agent','blocked','legacy','old','recent','all','pooled')} for k in w.WORLDS}
        example={}
        for n,run in enumerate(z['runs']):
            key=(group,n)
            if key not in baselines:
                streams=w.build(v['before'],run)
                baselines[key]=(streams,{})
            streams,cache=baselines[key]
            for k,stream in streams.items():
                for name,log in store[k].items():
                    marker=(k,name,v['old'] if name=='legacy' else '')
                    if name in ('agent','blocked'):
                        cmd=m.execute(agents[i],v,stream,name=='blocked')
                        detail=n==0
                        r=m.assess(v,k,run['start'],stream,cmd,detail)
                        if detail:example.setdefault(k,{})[name]=r.pop('days')
                    else:
                        if marker not in cache:
                            cmds=m.execute(m.policy(name),v,stream)
                            cache[marker]=m.assess(v,k,run['start'],stream,cmds)
                        r=cache[marker]
                    log.append(r)
        metrics={k:{name:m.aggregate(k,items) for name,items in logs.items()} for k,logs in store.items()}
        paired={k:[dict(hit=x['hit'],blocked=y['hit'],alarm=x['alarm'],paid=x['paid'],
                     saving=round(y['avg']-x['avg'],7),delta=round(x['delta'],5),gap=round(x['gap'],5)) for x,y in zip(logs['agent'],logs['blocked'])] for k,logs in store.items()}
        rows.append(dict(id=i,**v,metrics=metrics,paired=paired,example=example,
                         ok=all(d['agent']['ok'] for d in metrics.values())))
    return rows

def close(write=False):
    z=a.plan()
    lock=a.freeze()
    q=local_stats(z)
    rows=simulate(z)
    passed=sum(r['ok'] for r in rows)
    d=dict(parent=sha(a.PLAN),lock=sha(a.LOCK),rows=rows,passed=passed,success=passed>=3,
       runs=z['runs'],old=w.OLD,start=w.AGE,end=w.AGE+w.DAYS*192,qwen=q)
    if write:save(a.PLAY,d)
    check(read(a.PLAY)==d,'replay')
    stamp(a.STOP,dict(play=sha(a.PLAY),plan=sha(a.PLAN),lock=sha(a.LOCK)),max(lock['at'],max(a.local_row(z,j)['at'] for j in z['screens'])),write)
    return d

def summary(d):
    for r in d['rows']:
        print(r['id'],r['ok'])
        for k,q in r['metrics'].items():
            x=q['agent']
            print(k,x['ok'],x['alarms'] if k=='steady' else x['timely'],x['delay'],x['early'],x['gain'],x['mse'],'probes',x['paid'],'avg/blocked/recent',x['avg'],q['blocked']['avg'],q['recent']['avg'])
    print('passed',d['passed'],'Qwen',d['qwen']['unique'])
    print('Qwen',[(k,sum(x['loss'][k] for x in d['qwen']['rows'])/16) for k in ('archive','empty','recent')])
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='--plan':print(a.plan(True)['briefs'])
    elif cmd=='--local':a.local()
    elif cmd=='--freeze':print(a.freeze(True))
    elif cmd=='--summary':summary(read(a.PLAY))
    elif cmd in ('--verify','--close'):summary(close(cmd=='--close'))
    else:raise ValueError(cmd)
