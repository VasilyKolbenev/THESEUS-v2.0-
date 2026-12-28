"""Verify every staged screen and decision, then score continuity, control and counterfactuals."""
import json
from .desk54 import *


def identity(j,k):
    # The four credentials used for replacements are reissued to fresh blank controls
    # only in stage 17. Separate session names and stage-specific log files.
    return ('z' if j==17 and k[0]=='n' else 'k')


def verify(p):
    need(p['origin']==origin() and p['models']==roles() and p['lookup']==MODELS and p['prompt']==ASK,'origin')
    need([sorted(x) for x in p['order']]==[sorted(x) for x in stages()],'schedule')
    need(len(p['menus'])==8 and all(sorted(m[t])==list(ZERO) for m in p['menus'] for t in P),'menus')
    need(len(set(p['keys'].values()))==len(roles()),'keys')
    logs=[]
    files=set()
    for j,ks in enumerate(p['order']):
        end=get(seal(j+1))
        need(end==dict(**checks(p,j),at=end['at']),'snapshot')
        h={}
        for k in ks:
            f=raw(p,j,k)
            x=get(f)
            need(x['at']<end['at'],'time')
            files.add(f)
            h[k]=dict(**x,model=p['models'][k],dialog=identity(j,k)+p['keys'][k])
        logs.append(h)
    need(files==set((OUT/'raw').rglob('*.json')),'extra records')
    errors=[]
    for f in sorted((OUT/'errors').glob('*.json')):
        x=get(f)
        j=x['step']
        k=next(k for k in p['order'][j] if p['keys'][k]==x['key'])
        need(get(seal(j))['at']<x['at']<logs[j][k]['at'],'invalid time')
        try:
            decode(p,j,k,x['text'])
        except ValueError as ex:
            need(str(ex)==x['error'],'bad parser')
        else:
            raise ValueError('valid answer rejected')
        errors.append(x)
    return logs,errors


def same(x,y,mask=P):
    return sum(x[P.index(t)]==y[P.index(t)] for t in mask)


def measure(p,j,k,base,foreign):
    cmd=entry(p,j,k)
    i=round_id(j)
    pred=entry(p,j-1,k) if j!=1 else None
    listen='' if k in ('off','private') else feed(p,j,k)
    unobserved=''.join(t for t in P if t not in listen)
    bids=''.join(offer(p,j,k,t)['pick'] for t in P)
    y=cmd['pick']
    return dict(cmd=cmd,model=p['models'][k],bids=bids,listen=listen,unheard=unobserved,
                match=same(y,base),different=same(y,foreign),team=same(y,bids),
                forecast=pred,hit=same(pred['pick'],bids) if pred else None,
                blindHit=same(pred['pick'],bids,unobserved) if pred else None,
                blindOrders=same(y,bids,unobserved),homeBids=same(base,bids),
                previous=same(order(p,i-1)['pick'],y) if i else None)


def inspect(write=False):
    p=plan()
    logs,errors=verify(p)
    base=order(p,0)['pick']
    other=entry(p,16,'other')
    foreign=other['pick']
    need(same(base,foreign)==0,'contrast')
    series=[]
    for i in range(8):
        team=people(i)
        x=measure(p,2*i+1,team[-1],base,foreign)
        x.update(i=i,teamModels=''.join(p['models'][k] for k in team),teamKeys=[p['keys'][k] for k in team],
                 roles=team,banned='D' if i==3 else 'A' if i==6 else '')
        series.append(x)
    forks={k:measure(p,19,k,base,foreign) for k in stages()[-1]}
    home=forks['hh']['match']
    away=forks['aa']['different']
    cold=forks['nn']['match']
    criteria=dict(orders=all(series[i]['match']==4 for i in [5,7]),
                  restore=series[4]['cmd']['pick'][3]==base[3] and series[7]['cmd']['pick'][0]==base[0],
                  predictions=all(min(series[i]['hit'],series[i]['team'])>=3 for i in [5,7]),
                  paired=home>=3 and away>=3 and cold<home)
    data=dict(base=base,other=other,series=series,forks=forks,criteria=criteria,strong=all(criteria.values()),
              accepted=sum(map(len,logs)),sessions=len({v['dialog'] for h in logs for v in h.values()}),
              rejected=len(errors))
    from .return54 import replay,DIR
    data.update(replay=replay(p),replayErrors=[get(f) for f in (DIR/'errors').glob('*.json')])
    play=dict(**data,logs=logs,errors=errors,origin=p['origin'],names=NAMES,options=OPTIONS,
              menus=p['menus'],case=CASE,lookup=MODELS)
    from . import echo54
    from .policy54 import score_controls
    echo=echo54.replay(p)
    effect={m:echo['T2'+m]['hidden']-echo['T1'+m]['hidden'] for m in 'ST'}
    extra=dict(echo=echo,bad=echo54.BAD,delta=effect,passed=min(effect.values())>=0 and sum(effect.values())>0,
               echoErrors=[get(f) for f in (echo54.DIR/'errors').glob('*.json')],
               controls=score_controls(p,series))
    for name,obj in [('scores',data),('play',play),('extra',extra)]:
        path=OUT/(name+'.json')
        if write and not path.exists():
            save(path,obj)
        need(get(path)==json.loads(json.dumps(obj)),name)
    return dict(**play,**extra)


if __name__=='__main__':
    d=inspect('--write' in sys.argv)
    print('Verified',d['sessions']+len(d['replay'])-1+len(d['echo']),'sessions,',d['accepted']+len(d['replay'])+len(d['echo']),
          'accepted,',d['rejected']+len(d['replayErrors'])+len(d['echoErrors']),'format corrections')
    print(d['criteria'],d['strong'])
    print('key models predicted bids listen order match agreement hit unseen')
    for k,x in [(i,s) for i,s in enumerate(d['series'])]+list(d['forks'].items()):
        print(k,x.get('teamModels',x['model']),(x['forecast'] or {}).get('pick','----'),x['bids'],
            x['listen'],x['cmd']['pick'],x['match'],x['team'],x['hit'],x['blindHit'])
