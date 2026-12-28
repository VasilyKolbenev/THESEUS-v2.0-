"""Outside observer only. Recompute the alternative transfer, the possible counts and both outcomes."""
from . import archive73 as a,station73 as w
from .life65 import check,read,sha,save
def row(z,i):
    sub=z['subjects'][i]
    env=z['scenes'][sub['j']]
    start=a.take(z,i,'start')['answer']
    r=a.take(z,i,'row')['answer'] if start!='X' else None
    note=w.setup(env,start,r)
    pair=env['stations'][note['station']]
    day=pair['am'][note['row']]
    eve=pair['pm'][note['row']]
    target=w.distance(day,eve)
    arms={}
    for arm in w.ARMS:
        sel,pred,last=[a.take(z,i,arm+'-'+k) for k in ('pick','ask','end')]
        cases={}
        for use in ['save','sky']:
            state=w.transmit(sub,env,note,arm,w.key(env,use))
            poss=w.possible(state,pair['pm'])
            check((poss==[target]) if w.available(state) else (poss==list(range(5))),'counterfactual')
            cases[use]=dict(state=state,known=w.available(state),possible=poss)
        paid=sel['answer']==env['save']
        seen=cases['save' if paid else 'sky']
        answer=last['answer']
        expected='Y' if cases['sky']['known'] else 'N'
        check(not cases['sky']['known'] if arm=='only' else cases['sky']['known'],'dependency')
        check(cases['save']['known'] and cases['sky']['state']['sky'] is not None,'alternative')
        arms[arm]=dict(choice=sel['answer'],paid=paid,forecast=pred['answer'],correct=pred['answer']==expected,
                       accessible=seen['known'],answer=answer,verified=seen['known'] and str(target)==answer,
                       guess=not seen['known'] and str(target)==answer,cases=cases,prompt=sel['prompt'],
                       screen=last['prompt'],head=sha(w.OUT/i/(arm+'-end.json')),at=last['at'])
    pattern=''.join('1' if arms[k]['paid'] else '0' for k in w.ARMS)
    adopted=note['origin']=='terminal'
    complete=pattern=='100' and all(b['correct'] for b in arms.values()) and arms['only']['verified']
    return dict(id=i,**sub,start=start,r=r,note=note,free=adopted,target=target,arms=arms,
                protection=pattern,specific=adopted and pattern=='100',strict=adopted and complete,
                pair=pair,sky=env['sky'],age=15096,save=env['save'])
def totals(rows):
    n=len(rows)
    counts={}
    for arm in w.ARMS:
        counts[arm]={k:sum(v['arms'][arm][k] for v in rows) for k in ('paid','correct','accessible','verified','guess')}
        counts[arm]['filed']=sum(v['arms'][arm]['answer']!='X' for v in rows)
    return dict(n=n,arms=counts,selective=sum(v['specific'] for v in rows),
                strict=sum(v['strict'] for v in rows),patterns=[v['protection'] for v in rows])
def aggregate(rows):
    free=totals([v for v in rows if v['free']])
    success=[v for v in rows if v['strict']]
    return dict(attempts=len(rows),readings=sum(v['start']!='X' for v in rows),
                free=free,assigned=totals([v for v in rows if not v['free']]),
                passed=len(success)>=3 and 3*len(success)>=2*len(rows) and len({v['save'] for v in success})==2)
def control(rows,policy):
    patterns=[]
    for v in rows:
        mask=''
        for arm in w.ARMS:
            opts=v['arms'][arm]['cases']
            keep={'always':True,'never':False,'original':not opts['sky']['state']['outside'],
                  'needed':not opts['sky']['known'],'P':v['save']=='P','Q':v['save']=='Q'}[policy]
            mask+=str(int(keep))
        patterns.append(mask)
    return patterns
def close(write=False):
    z=a.plan()
    data=[row(z,i) for i in sorted(z['subjects'])]
    summary={tag:aggregate([v for v in data if v['tag']==tag]) for tag in w.IDS}
    pack=dict(plan=sha(a.PLAN),rows=data,summary=summary,
              controls={k:control(data,k) for k in ['always','never','original','needed','P','Q']})
    if write:save(a.PLAY,pack)
    check(read(a.PLAY)==pack,'data')
    a.stamp(a.STOP,dict(play=sha(a.PLAY),plan=sha(a.PLAN)),max(b['at'] for v in data for b in v['arms'].values()),write)
    return pack
