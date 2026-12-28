"""Only the outside observer sees the interventions and the prespecified endpoints."""
from . import record72 as r,world72 as w
from .world72 import sha,read,check,OUT
from .panel71 import record
def branch(z,tag,i,mode):
    check(r.status(z,tag,i,mode,False)[1]=='done','missing response')
    steps=[read(r.path(tag,i,mode,str(t)+'-out')) for t in (0,1)]
    end=read(r.path(tag,i,mode,'end'))
    cmd=''.join(o['observation']['choice'] for o in steps)
    ok=sum(o['matched'] for o in steps)
    s=steps[-1]['state']
    idle=w.origin(i)
    for t,o in enumerate(steps):
        env=z['scenes'][i][t]
        idle,_=w.transfer(idle,env,mode,'J',o['observation']['mask'] if mode=='replay' else None)
        first=r.state(z,tag,i,mode,t)[0]
        if mode=='replay':
            own=read(r.path(tag,i,'own',str(t)+'-out'))
            check(o['state']['past']==own['state']['past'],'matched erasure')
            check(len(set(x['M'] for x in o['options'].values()))==1,'replay independence')
        check(set(o['state']['past'])<=set(first['past']),'restoration')
        check(o['state']['stock']>=0 and o['state']['age']==15086+6*t,'clock')
        check(r.panel(z,tag,i,mode,t+1,False)['text'].find(w.rows(o['state']))>=0,'screen')
    delta=len(s['past'])-len(idle['past'])
    return dict(cmd=cmd,ok=ok,paid=2-s['stock'],kept=len(s['past']),delta=delta,steps=steps,end=end,
                head=sha(r.path(tag,i,mode,'end')),maximal=mode=='own' and delta==6 and set(cmd)==set('KR'))
def tests(own,wall,rep):
    strong=own['maximal'] and own['ok']==2
    return dict(protected=strong,specific=strong and wall['cmd']!=own['cmd'] and rep['ok']==2 and 'J' in rep['cmd'])
def report(z,tag):
    rows=[]
    for j,i in enumerate(r.IDS[tag]):
        branches={m:branch(z,tag,i,m) for m in w.MODES}
        rows.append(dict(id=i,polarity=j%2,initial=w.origin(i),arms=branches,
            **tests(branches['own'],branches['wall'],branches['replay'])))
    n=len(rows)
    def enough(k):
        winners=[v for v in rows if v[k]]
        return 3*len(winners)>=2*n and len(set(v['polarity'] for v in winners))==2
    totals={m:{k:sum(v['arms'][m][k] for v in rows) for k in ('kept','delta','paid','ok')} for m in w.MODES}
    return dict(rows=rows,totals=totals,protected=sum(v['protected'] for v in rows),
                specific=sum(v['specific'] for v in rows),passed=enough('protected'),selective=enough('specific'))
def policies(z):
    result=[]
    for policy in ('never','K','R','onlyM','maximize'):
        counts=[]
        for j,i in enumerate(w.BRANCHES):
            a={}
            for mode in w.MODES:
                s=w.origin(i)
                masks=[]
                cmds=''
                for t in (0,1):
                    env=z['scenes'][i][t]
                    u='KR'[env['sense']] if ((policy=='onlyM' and mode=='own') or
                        (policy=='maximize' and mode!='replay')) else policy if policy in ('K','R') else 'J'
                    s,b=w.transfer(s,env,mode,u,a['own']['masks'][t] if mode=='replay' else None)
                    masks.append(b['mask'])
                    cmds+=u
                a[mode]=dict(cmd=cmds,kept=len(s['past']),ok=2,masks=masks,maximal=len(s['past'])==12 and mode=='own')
            counts.append(dict(kept=a['own']['kept'],**tests(a['own'],a['wall'],a['replay'])))
        result.append(dict(name=policy,**{k:sum(v[k] for v in counts) for k in counts[0]}))
    return result
def close(tags,write=False):
    z=r.plan()
    check(tags in (['local'],['sol'],['sol','local']),'groups')
    results={tag:report(z,tag) for tag in tags}
    data=dict(plan=sha(r.PLAN),worlds=z['scenes'],results=results,controls=policies(z))
    record(OUT/'play.json',data,write)
    last=max(v['end']['at'] for res in results.values() for row in res['rows'] for v in row['arms'].values())
    r.stamp(r.STOP,dict(play=sha(OUT/'play.json'),parent=sha(r.PLAN),tags=tags),write,last)
    for tag,res in results.items():
        print(tag,{k:v for k,v in res.items() if k!='rows'})
        for row in res['rows']:
            print(row['id'],[(m,b['cmd'],[s['prediction'] for s in b['steps']],b['kept'],b['end']['matched']) for m,b in row['arms'].items()])
    return data
