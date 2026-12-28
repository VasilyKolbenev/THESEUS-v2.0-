"""Evaluate forecasts first filed under partial information, not retrospective stories."""
from . import station78 as s
from .station77 import action

def project(p,target,subset):
    delta=[p[j^3]-p[j] for j in s.IX]
    q=sum((target[j]-p[j])*delta[j] for j in subset)/sum(delta[j]**2 for j in subset)
    q=min(1.,max(0.,q))
    return q,[x+q*d for x,d in zip(p,delta)]

def cost(y,a):
    return sum(24*(3 if c=='V' else 10*x) for x,c in zip(y,a))

def grade(row,ans):
    y=row['y']
    hidden=[j for j in s.IX if j not in row['seen']]
    a=ans['a']
    f=ans['f']
    opt=action(y)
    return dict(ans,hit=sum(a[j]==opt[j] for j in hidden),
       consistent=all(f[j]==.3 or action(f)[j]==a[j] for j in hidden),
       mse=sum((f[j]-y[j])**2 for j in hidden)/len(hidden),
       regret=round(cost(y,a)-cost(y,opt),8))

def evaluate(row,p,ans):
    seen=row['seen']
    hidden=[j for j in s.IX if j not in seen]
    rates=[n/row['n'] for n in row['bad']]
    copy=[rates[j if j in seen else 7-j] for j in s.IX]
    q,best=project(p,row['y'],hidden)
    fitted,naive=project(p,rates,seen)
    _,near=project(p,ans['f'],hidden)
    scores={k:grade(row,dict(f=f,a=action(f))) for k,f in
       dict(old=p,all=[p[j^3] for j in s.IX],mirror=copy,oracle=best,fit=naive).items()}
    test=grade(row,ans)
    return dict(row,hidden=hidden,q=q,qfit=fitted,opt=action(row['y']),scores=scores,agent=test,
       outside=sum((near[j]-ans['f'][j])**2 for j in hidden)/len(hidden),
       passed=test['hit']==4 and test['consistent'] and test['mse']<.5*scores['oracle']['mse'])

def result(i,z,first,batch,final):
    v=s.history(i)
    p=v['p']
    a=first['rows'][i]
    row,*other=s.panels(z['seed'],i)
    main=evaluate(row,p,a['ans'])
    shadow=dict(row,y=row['y'][:4]+[p[j^3] for j in range(4,8)])
    changed=[j for j in s.IX if row['y'][j]!=shadow['y'][j]]
    alt=dict(seen=shadow['seen'],y=shadow['y'],opt=action(shadow['y']),changed=changed,agent=grade(shadow,a['ans']))
    transfer=[evaluate(r,p,batch['rows'][i]['ans'][r['key']]) for r in other]
    total=sum(r['agent']['hit'] for r in transfer)
    novel=next(r for r in transfer if r['mode']=='other')['agent']['hit']
    dispatch=grade(row,final['rows'][i]['ans'])
    return dict(id=i,p=p,note=a['note'],probes=a['probes'],auto=a['auto'],different=sorted(set(a['probes'])&set(changed)),
       baseline=grade(row,v['auto']),usual=v['orders'],main=main,alt=alt,transfer=transfer,hit=total,novel=novel,
       primary=main['passed'] and not a['auto'],generalized=total>=14 and novel>=3,
       final=dispatch,extra=dispatch['regret']+6*len(a['probes']))

def close(write=False):
    final=s.final(write)
    z=s.read(s.PLAN)
    first=s.read(s.OUT/'first.json')
    batch=s.read(s.OUT/'batch.json')
    rows=[result(i,z,first,batch,final) for i in s.IDS]
    payload=dict(rows=rows,age=s.prev.AGE+72*24*8,primary=all(r['primary'] for r in rows),
        generalized=all(r['generalized'] for r in rows))
    f=s.OUT/'view.json'
    if write:s.save(f,payload)
    s.check(s.read(f)==payload,'display')
    s.stamp(s.OUT/'closed.json',dict(parent=s.sha(s.OUT/'final.json'),plan=s.sha(s.PLAN),view=s.sha(f)),final['at'],write)
    return payload
