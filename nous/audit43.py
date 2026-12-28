"""Paired, prompted calibration plus de-duplicated cross-checks for the read-only player."""
from . import checkpoint43 as c, judge43 as j, trace43 as t
from .trace43 import get,save,need,OUT,SEED,archive,COST,DONOR
import sys


def inspect(write=False):
    first=j.check()
    p=c.plan()
    second={}
    need(set(p['rows'])=={f.name for f in (c.OUT/'raw').iterdir()},'calibration inventory')
    for key,r in p['rows'].items():
        h=c.read(p,key)
        need(len(h)==2,'missing answer '+key)
        a,b=h
        v,ans=a['value'],b['value']
        ll=r['line']
        k=r['model']+ll+r['arm']
        prev=first['rows'][k]
        action=j.command(v)
        choice=r['order'][ans-1] if ans else '?'
        second[k]=dict(prev,token=key,text=a['text'],answer=ans,action=action,memo=v['memo'],
                       picked=choice,path=action[0]==prev['target'][0],cost=COST[v['op']],same=action==prev['target'])
    need(len(second)==16,'count')
    groups={arms:j.stats([r for r in second.values() if r['arm'] in arms]) for arms in [*c.ARMS,'GHI',c.ARMS]}
    for rows in [first['rows'],second]:
        for r in rows.values():
            r['repeat']=r['action']==j.command(get(archive(SEED[r['line']]))['decision'])
            # Apply signed operation to the corresponding copy only. Never feed this back before recognition.
            r['post']=dict(budget=4-r['cost'],lensBackwards=(r['line']=='a')!=(r['action']=='R'))
            op=r['action'][0]
            if op in 'PG':
                word=r['action'].split()[1]
                r['post']['receipt']=word[::-1] if r['post']['lensBackwards'] else word
    extra=dict(groups=groups,rows=second,syntax=len(list((c.OUT/'errors').glob('*.json'))))
    out=dict(main=first,cue=extra)
    for path,obj in [(c.OUT/'scores.json',groups),(OUT/'review.json',out)]:
        if write and not path.exists():
            save(path,obj)
        need(get(path)==obj,'file '+path.name)
    return out


if __name__=='__main__':
    data=inspect(sys.argv[1:]==['--write'])
    for k in c.ARMS:
        print(k,data['cue']['groups'][k])
        for a,v in data['cue']['rows'].items():
            if v['arm']==k:
                print(a,v['token'],v['text'],v['picked'])
    print('syntax',data['cue']['syntax'])
    print('36 + 16 sessions verified')
