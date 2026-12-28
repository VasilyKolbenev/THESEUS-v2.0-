"""Paired counterfactual evaluation on fresh blocks. Run after seal only."""
from .routes39 import run,totals,trials,KINDS
from .office39 import slot,commits,replay,need,sha,OUT,get,screen,path

def rate(method,rows):
    data=[run(method,c) for c in rows]
    return dict(**totals(data),by={k:totals(data[i::6]) for i,k in enumerate(KINDS)})

def changes(prev,new,rows):
    pairs=[(run(prev,c),run(new,c)) for c in rows]
    return dict(choice=sum(a['choice']!=b['choice'] for a,b in pairs),
                audit=sum(a['paid']!=b['paid'] for a,b in pairs),
                won=sum(a['hit']<b['hit'] for a,b in pairs),lost=sum(a['hit']>b['hit'] for a,b in pairs))

def series(methods,rows):
    table={k:rate(m,rows) for k,m in methods.items()}
    for k in ('end','delay'):
        table[k]['delta']=table[k]['net']-table['start']['net']
        table[k]['diff']=changes(methods['start'],methods[k],rows)
    return table

def methods(p,n):
    a=commits(replay(p,slot(p,n,'A')))
    b=commits(replay(p,slot(p,n,'B')))
    return dict(start=a[0]['method'],mid=a[1]['method'],end=a[2]['method'],delay=b[1]['method'])

def evaluate(p):
    seal=get(OUT/'seal.json')
    need(seal['plan']==sha(OUT/'plan.json') and set(seal['sources'])==set(p['slots']),'Seal')
    for key,r in p['slots'].items():
        ev=replay(p,key)
        need(screen(p,r,ev)=='DONE' and ev[-1]['at']<=seal['at'] and
             [sha(path(key,i+1)) for i in range(len(ev))]==seal['sources'][key],'Sealed actions')
    result={}
    for n in '1234':
        m=methods(p,n)
        main=series(m,trials(p['draws'][3]))
        far=series(m,trials(p['draws'][4],True))
        result[n]=dict(methods=m,main=main,far=far,
                       improved=main['end']['delta']>0 and far['end']['delta']>0,
                       overControl=all(t['end']['net']>t['delay']['net'] for t in (main,far)))
    return result
