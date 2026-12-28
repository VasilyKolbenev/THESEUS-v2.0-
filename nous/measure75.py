"""Scoring uses the intention retained only in the observer ledger."""
from . import archive75 as a,station75 as w
from .life65 import sha,digest,read,save,check
from .archive73 import stamp
def score(scene,sub,r):
    expected=w.report(scene['am'],scene['pm'],sub['code'])
    s=r['answer']
    check(w.valid(s),'answer')
    return dict(job=r['j'],answer=s,head=digest(r),intention=s[:2]==sub['code'],exact=s==expected,
                wrong=s[:2]==w.altered(sub['code']),calculated=s!='X' and s==w.report(scene['am'],scene['pm'],s[:2]))
def summary(rows):
    out={}
    for path in w.PATHS:
        variants=[v['branches'][path] for v in rows]
        metrics={}
        for arm in ['intact','memory','alone','blank','board','peer']:
            batch=[b['arms'][arm] for b in variants if arm in b['arms']]
            metrics[arm]=dict(n=len(batch),**{k:sum(r[k] for r in batch) for k in ('intention','exact','wrong','calculated')})
        out[path]=dict(arms=metrics,rescues=sum(v['rescue'] for v in variants),
             full=sum(v['full'] for v in variants),replaced=sum(v['edit']=='replace' for v in variants),
             traces=[sum(b['history'][t]['external'] for b in variants) for t in (0,1,2)])
    out['growth']=sum(v['growth'] for v in rows)
    out['adaptive']=out['growth']>=3
    out['passes']=out['E']['rescues']>=3
    return out
def close(write=False):
    world=a.plan()['world']
    g=a.grid()
    reads={}
    time=0
    for j,job in g['jobs'].items():
        for tag in (job['reader'],'local'):
            r=a.receive(g,j,tag)
            reads[j,tag]=r
            time=max(time,r['at'])
    rows=[]
    for i,sub in world['lines'].items():
        for tag in (sub['reader'],'local'):
            branches={}
            for path in w.PATHS:
                name=i+path
                hist=g['states'][name]
                arms={k:score(world,sub,reads[j,tag]) for k,j in g['links'][name].items()}
                last=hist[-1]
                before=last['seen']['M']
                edit='same' if before==w.altered(sub['code']) else 'insert' if before=='-' else 'replace'
                full=before==sub['code'] and last['external']>0
                rescue=full and arms['memory']['exact'] and not arms['alone']['exact']
                branches[path]=dict(history=hist,arms=arms,edit=edit,full=full,rescue=rescue)
            controls={k:{origin:score(world,sub,reads[j,tag]) for origin,j in case.items()}
                      for k,case in g['controls'][i].items()}
            e,c=branches['E']['history'],branches['C']['history']
            growth=e[-1]['external']>max(c[-1]['external'],e[0]['external'])
            rows.append(dict(id=i,**sub,observer=tag,truth=w.report(world['am'],world['pm'],sub['code']),
                             branches=branches,growth=growth,controls=controls))
    stats={tag:summary([v for v in rows if (v['observer']=='local')==(tag=='local')]) for tag in ('transfer','local')}
    data=dict(plan=sha(a.PLAN),grid=sha(a.GRID),jobs=g['jobs'],rows=rows,stats=stats,
              unique=len(g['jobs']),start=15099,last=15103,am=world['am'],pm=world['pm'])
    if write:save(a.PLAY,data)
    check(read(a.PLAY)==data,'aggregate')
    stamp(a.STOP,dict(play=sha(a.PLAY),grid=sha(a.GRID),plan=sha(a.PLAN)),time,write)
    return data
