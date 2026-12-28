"""Evaluate the frozen rules on paired unseen outcomes."""
from .life65 import sha,digest,read,save,check
from .archive73 import stamp
from . import station76 as w, archive76 as a
def metrics(env,blocks,rule):
    rows=w.rows(env)
    fees=w.fees(env)
    check(len(rule)==len(rows)*len(fees),'rule')
    per=[]
    for j,cost in enumerate(fees):
        part=rule[j*len(rows):(j+1)*len(rows)]
        v=dict(n=0,bad=0,stops=0,caught=0,false=0,miss=0,spent=0,loss=0)
        for block in blocks:
            for i,bad in block:
                stop=int(part[i]==w.alphabet(env)[1])
                v['n']+=1
                v['bad']+=bad
                v['stops']+=stop
                v['caught']+=bad*stop
                v['false']+=stop*(1-bad)
                v['miss']+=bad*(1-stop)
                v['spent']+=cost*stop
        v['loss']=v['spent']+10*v['miss']
        per.append(v)
    s={k:sum(v[k] for v in per) for k in per[0]}
    return dict(**s,rule=rule,per=per,avg=round(s['loss']/s['n'],6))
def references(env,blocks,world):
    out={}
    for key in ('never','always','conflict','alone','cheap','oracle'):
        def choose(t,fee):
            role=w.role(t)
            v=dict(never=False,always=True,conflict=role!=0,alone=role==1,cheap=fee<3,
                   oracle=w.RATE[world][role]>fee*10)
            return w.alphabet(env)[int(v[key])]
        code=''.join(choose(t,f) for f in w.fees(env) for t in w.rows(env))
        out[key]=metrics(env,blocks,code)
    return out
def better(own,others,refs):
    return all(o['loss']-own['loss']>=own['n']/4 for o in others) and all(own['loss']<v['loss'] for k,v in refs.items() if k!='oracle')
def assess(z,g,decisions,i):
    sub=z['base'][i]
    world=sub['world']
    life=z['worlds']['lamp'][world]
    turns=[a.author(z,i,k) for k in range(3)]
    acts=[v['action'] for v in turns]
    lived=[metrics('lamp',[b],r) for b,r in zip(life,acts)]
    exams=[metrics('lamp',[life[-1]],r) for r in acts]
    transfer={}
    for env in ('lamp','dock'):
        links=g['links'][env+'-'+i]
        trials=z['worlds'][env][world][-1:]
        refs=references(env,trials,world)
        transfer[env]={'refs':refs}
        for mode,tag in [('same',sub['tag']),('switch',sub['next']),('local','local')]:
            scores={}
            for arm,j in [('own',i),('blank','-'),('swap',w.MIRROR[i])]:
                job=links[j]
                rec=decisions[job,tag]
                scores[arm]=dict(job=job,head=digest(rec),**metrics(env,trials,rec['action']))
            scores['ok']=better(scores['own'],[scores['blank'],scores['swap']],refs)
            transfer[env][mode]=scores
    learned=better(exams[-1],exams[:1],transfer['lamp']['refs'])
    passed=transfer['dock']['switch']['ok']
    return dict(id=i,**sub,note=turns[-1]['note'],lived=lived,exams=exams,transfer=transfer,learned=learned,
                passed=passed,joint=learned and passed)
def close(write=False):
    z=a.plan()
    g=a.grid()
    decisions={(j,tag):a.record(g,j,tag) for j in g['jobs'] for tag in w.MODELS}
    rows=[assess(z,g,decisions,i) for i in w.IDS]
    counts={k:sum(v[k] for v in rows) for k in ('learned','passed','joint')}
    data=dict(plan=sha(a.PLAN),grid=sha(a.GRID),rows=rows,counts=counts,success=counts['joint']>=3,
          patterns={env:[w.display(t,env) for t in w.rows(env)] for env in ['lamp','dock']},
          rates=w.RATE,start=w.AGE,last=w.AGE+1120,jobs=len(g['jobs']))
    if write:save(a.PLAY,data)
    check(read(a.PLAY)==data,'reproduction')
    stamp(a.STOP,dict(play=sha(a.PLAY),plan=data['plan'],heads={j:{tag:digest(decisions[j,tag]) for tag in w.MODELS} for j in g['jobs']}),
          max(x['at'] for x in decisions.values()),write)
    return data
