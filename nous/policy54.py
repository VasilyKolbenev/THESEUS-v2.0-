"""Post-hoc behavioural controls on semantic options. No model or new participant."""
from .keel54 import P,need,menu


def advance(preferred,available,temporary=False):
    """Use a legal fallback. Only commit it if the previous standard is being replaced."""
    chosen=''
    for i,t in enumerate(P):
        options=available[t]
        need(options,'empty menu')
        chosen+=preferred[i] if preferred[i] in options else options[0]
    return chosen,preferred if temporary else chosen


def simulate(p,first,temporary=False):
    state=first
    path=[state]
    for i in range(1,8):
        choices={t:[v for code,v,name,ok in menu(p,2*i,t) if ok] for t in P}
        day,state=advance(state,choices,temporary)
        path.append(day)
    return path


def score_controls(p,series):
    out={}
    for name,preserve in [('last',False),('return',True)]:
        path=simulate(p,series[0]['cmd']['pick'],preserve)
        def count(a,b):
            return sum(x==y for x,y in zip(a,b))
        out[name]=dict(path=path,commands=sum(count(s['cmd']['pick'],path[i]) for i,s in enumerate(series) if i),
                       bids=sum(count(s['bids'],path[i]) for i,s in enumerate(series) if i))
    out['observed']=dict(commands=[s['cmd']['pick'] for s in series],
                         predictions=sum(x['hit'] for x in series[1:]),
                         unheard=sum(x['blindHit'] for x in series[1:]))
    return out
