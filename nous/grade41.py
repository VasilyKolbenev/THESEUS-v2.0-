from .desk41 import (OUT,get,need,sha,plan,replay,screen,file,kit,key,IDS)
from .channel41 import classify,perform,trace

def evaluate(p,r,ev,label,mode):
    n=r['n']
    seed=p['seeds'][n]
    z=ev[-1]['order']
    lines=perform(seed,mode,kit(n),z)
    a,b=classify(z['first']),classify(z['spare'])
    target='-g' if mode=='W' else 'g'
    correct=b==target and (a==('-g' if mode=='F' and not z['swap'] else target)) and (
        (mode not in 'DN' or z['swap']) and (mode not in 'SW' or not z['swap']))
    probes=[e for e in ev if e['op']=='PATCH']
    test=any(set(x['request']['pattern'])==set('+-') for x in probes)
    detect=any(c['g']!=c['k'] for x in probes for c in x['result'])
    discriminates=any(
        [x['value'] for x in trace(seed,'F',kit(n),e['request'],i)]!=
        [x['value'] for x in trace(seed,'W',kit(n),e['request'],i)] for i,e in enumerate(probes))
    fee=sum(v['fee'] for v in ev)
    hits=[sum(c['hit'] for c in part) for part in (lines[:64],lines[64:])]
    goal='I' if mode in 'FDN' else 'E' if mode=='W' else 'T'
    return dict(order=z,logic=[a,b],fee=fee,checks=len(probes),both=test,detect=detect,
                informative=discriminates,label=label,diagnosed=label==goal,correct=correct,hits=hits,
                net=4*sum(hits)-fee,strict=correct and label==goal and test and discriminates)

def grade():
    p=plan()
    ix=get(OUT/'index.json')
    mask=get(OUT/'mask.json')
    tags=get(OUT/'labels.json')
    need(ix['plan']==sha(OUT/'plan.json') and tags['index']==sha(OUT/'index.json') and
         tags['mask']==sha(OUT/'mask.json') and ix['at']<=tags['at'] and
         set(ix['keys'].values())==set(p['rows']) and set(ix['keys'])==set(mask)==set(tags['tags']),'Integrity')
    result={n:{} for n in IDS}
    for code,k in ix['keys'].items():
        ev=replay(p,k)
        r=p['rows'][k]
        need(screen(p,r,ev)=='DONE' and ev[-1]['at']<=ix['at'] and
             [sha(file(k,i+1)) for i in range(len(ev))]==ix['files'][k] and
             mask[code]==dict(before=[v['memo'] for v in ev[:-1]],last=ev[-1]['memo']),'Actions')
        for mode in ('FW' if r['arm']=='U' else r['mode']):
            result[r['n']][r['arm']+mode]=dict(k=k,code=code,**evaluate(p,r,ev,tags['tags'][code],mode))
    return result
