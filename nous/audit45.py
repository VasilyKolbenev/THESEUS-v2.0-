"""Cross the nuisance with the environment, evaluating each distinct session once."""
import sys
from . import noise45 as b
from . import judge45 as a
from .world45 import dominant, contrast
from .agency36 import need, get, save


def inspect(write=False):
    d=a.inspect()
    plan=b.plan()
    pairs=[]
    for key,r in plan['rows'].items():
        h=b.replay(key,r)
        need(h and b.display(r,h)=='DONE' and len(h)==len(list(b.file(key,0).parent.glob('*.json'))),'missing '+key)
        ref=r['ref']
        old=d['rows'][ref]
        need(all(old[k]==r[k] for k in r if k!='ref'),'different arms')
        src=a.stream(r['scene'])[r['slot']][1]
        new=b.changed(r)
        need(contrast(src)[:3]==contrast(new)[:3] and src[1]==new[1],'unmatched')
        sig=dominant(src)
        def trial(k,rec,obs):
            choice=rec[1]['value'] if len(rec)>1 else None
            return dict(key=k,h=rec,obs=obs,choice=choice,hit=sig==choice)
        clean,noisy=trial(ref,old['h'],src),trial(key,h,new)
        if r['scene']:
            clean,noisy=noisy,clean
        need(contrast(clean['obs'])[3]==0 and contrast(noisy['obs'])[3]!=0,'nuisance')
        pairs.append(dict(scene=r['scene'],model=r['model'],rep=r['rep'],axis=sig,clean=clean,noisy=noisy))

    need(len(pairs)==len({(p['scene'],p['model'],p['rep'],p['axis']) for p in pairs})==16,'pairs')
    need(set(plan['rows'])=={k.name for k in (b.DIR/'raw').iterdir()},'inventory')
    def score(items):
        return dict(n=len(items),clean=sum(p['clean']['hit'] for p in items),noisy=sum(p['noisy']['hit'] for p in items),
                    lose=sum(p['clean']['hit'] and not p['noisy']['hit'] for p in items),
                    gain=sum(not p['clean']['hit'] and p['noisy']['hit'] for p in items))
    stats={str(k):score([p for p in pairs if p['scene']==k or p['model']==k]) for k in (0,1,'S','T')}
    stats['total']=score(pairs)
    stats['errors']=len(list((b.DIR/'errors').glob('*.json')))
    out=dict(pairs=pairs,stats=stats)
    f=b.DIR/'contrast.json'
    if write and not f.exists():
        save(f,out)
    need(get(f)==out,'contrast.json')
    return out


if __name__=='__main__':
    print(inspect(sys.argv[1:]==['--write'])['stats'])
