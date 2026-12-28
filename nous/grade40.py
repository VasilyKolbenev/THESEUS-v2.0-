"""Paired holdout and disconnection test on the last tool, without new model calls."""
from .port40 import plan,key,get,sha,OUT,need,gifts,replay,screen,file,posts,base,IDS
from .bench40 import sample,rate,reference,apply

def metrics(tool,lines,off,old,fixed):
    t=rate(tool,lines)
    unplugged=rate(tool,off)
    prior=rate(old,lines)
    change=sum(apply(tool,c)['choice']!=apply(tool,d)['choice'] for c,d in zip(lines,off))
    advance=t['net']-fixed-prior['net']
    return dict(**t,unplugged=unplugged,prior=prior,change=change,advance=advance,
          success=t['hits']>t['n']/2 and advance>0 and t['hits']>unplugged['hits'] and change>0)

def grade():
    p=plan()
    hand=get(OUT/'handoff.json')
    lock=get(OUT/'seal.json')
    need(lock['hand']==sha(OUT/'handoff.json') and hand['cities']==gifts(p) and
         hand['plan']==sha(OUT/'plan.json') and set(lock['files'])==set(p['rows']),'Seal')
    result={}
    for n in IDS:
        lay=p['layouts'][n]
        tests={name:(sample(p['seeds'][idx],lay,far),sample(p['seeds'][idx],lay,far,True))
               for name,idx,far in [('main',4,False),('far',5,True)]}
        ref=reference(lay)
        result[n]=dict(reference={name:metrics(ref,x,y,base(n),4) for name,(x,y) in tests.items()},
                      arms={},origin=hand['cities'][n]['origin'])
        for arm in 'ABCDE':
            k=key(p,n,arm)
            ev=replay(p,k)
            need(screen(p,p['rows'][k],ev)=='DONE' and ev[-1]['at']<=lock['at'] and
                 lock['files'][k]==[sha(file(k,i+1)) for i in range(len(ev))],'Actions')
            tool=posts(ev)[-1]['tool']
            fixed=sum(-v['net'] if v['op']=='SCAN' else v.get('fixed',0) for v in ev)
            numbers={name:metrics(tool,x,y,base(n),fixed) for name,(x,y) in tests.items()}
            useful=bool(tool['pins']) and all(s['success'] for s in numbers.values())
            ops=[v['op'] for v in ev]
            result[n]['arms'][arm]=dict(k=k,tool=tool,net=sum(v['net'] for v in ev),
                ops=ops,fixed=fixed,limit=k in lock['limits'],early=k in lock['early'],
                paid='SCAN' in ops,built='FIT' in ops,shared=ops[-1]=='COPY' and bool(tool['pins']),
                useful=useful,strict=arm=='A' and k in lock['early'] and 'SCAN' in ops and
                      'FIT' in ops and useful,**numbers)
    return result
