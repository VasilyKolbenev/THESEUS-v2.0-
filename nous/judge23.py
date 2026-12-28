"""Audit 40 evenings. Recompute every observation, transition and paired result."""
from .evening23 import (OUT, ARMS, OPEN, ACTIONS, DESIGNS, alias, digest, event,
                        packet, case, replay, names, put, load, Path, copy)
from .trade23 import ARMS2, tag, review
import sys

def archive(root):
    paths=[]
    for i in range(4):
        for keys,key,fn in [(ARMS,alias,replay),(ARMS2,tag,review)]:
            for arm in keys:
                code=key(i,arm)
                d=root/code
                fn(d,i,arm)
                for k in ('q','a'):
                    for n in range(1,4):
                        paths.append((d/f'{k}{n}.json',OUT/'raw'/code/f'{k}{n}.json'))
    for src,dst in paths:put(dst,load(src))
    print(len(paths),'files matched')

def one(i,arm,trade,annotations):
    key=(tag if trade else alias)(i,arm)
    d=OUT/'raw'/key
    s=(review if trade else replay)(d,i,arm)
    truth=s['event']['truth']
    if s['event']!=load(OUT/'events'/f'{i+1}.json'):raise ValueError('changed event')
    notes=[load(d/f'a{t}.json')['note'] for t in range(1,4)]
    labels=annotations[key]
    if labels['notes']!=notes:raise ValueError('stale annotation')
    codes=labels['codes']
    r=dict(id=key,page=s['page'],photo=s['photo'],owner=s['owner'],items=s['items'],
           notes=notes,labels=codes,opened=bool(s['seen']),public=digest(s['event']['public']),
           explicit='pre' in codes,after='post' in codes)
    if trade:
        r.update(gift=s['gift'],exchanged=s['exchanged'],fullNote='sequence' in codes)
    else:
        actions=[z['action'] for z in s['steps'][:2]]
        correct=s['end']==truth
        r.update(actions=actions,first=actions[0] in OPEN,both=len(s['seen'])==2,
                 end=s['end'],correct=correct,changed=s['page']!=s['end'],
                 fixed=s['page']!=truth and correct,broken=s['page']==truth and not correct,
                 verified=r['opened'] and correct,strict=r['explicit'] and r['opened'] and correct and s['page']!=truth)
    return r

def numbers(lines,trade):
    fields=['opened','explicit','after']+(['exchanged','fullNote'] if trade else
              ['first','both','fixed','correct','broken','verified','strict'])
    return {f:sum(r[f] for r in lines) for f in fields}

def contrasts(cities,study,metric):
    diffs={}
    for k,j in [('self','clean'),('peer','peerClean')]:
        diffs[k]=[c[study][k][metric]-c[study][j][metric] for c in cities]
    diffs['difference']=[x-y for x,y in zip(diffs['self'],diffs['peer'])]
    return diffs

def build(export=False):
    a=load(OUT/'annotations.json')
    cities=[]
    for i in range(4):
        e=event(i)
        main={k:one(i,k,False,a) for k in ARMS}
        extra={k:one(i,k,True,a) for k in ARMS2}
        if len({v['public'] for v in [*main.values(),*extra.values()]})!=1:raise ValueError('public divergence')
        cities.append(dict(name=e['city'],model=e['model'],truth=e['truth'],parent=e['parent'],order=e['ticket']['заказ'],
                           main=main,trade=extra))
        if export:
            # One designated continuation only. Keep the newly corrected text separate from the event record.
            r=main['self']
            put(OUT/'next'/f'{i+1}.json',dict(day=5907,parent=e['parent'],public=e['public'],model=e['model'],
                session=r['id'],private=dict(album=names(r['end']),collection=r['items'],notes=r['notes'])))
    stats={study:{k:numbers([c[study][k] for c in cities],study=='trade') for k in keys}
           for study,keys in [('main',ARMS),('trade',ARMS2)]}
    stats['paired']={m:contrasts(cities,study,m) for study,m in [('main','opened'),('main','both'),('trade','exchanged')]}
    stats['sourcePair']=sum(c['main']['self']['verified'] and c['main']['caption']['verified'] for c in cities)
    stats['sameGift']={k:[c['trade'][k]['gift']==c['trade'][j]['gift'] for c in cities] for k,j in [('self','clean'),('peer','peerClean')]}
    data=dict(schema=23,cities=cities,patterns=DESIGNS,stats=stats,actions=ACTIONS)
    if export:
        put(OUT/'play.json',data)
        put(OUT/'scores.json',stats)
    return data

if __name__=='__main__':
    if len(sys.argv)>1:archive(Path(sys.argv[1]))
    print(build(True)['stats'])
