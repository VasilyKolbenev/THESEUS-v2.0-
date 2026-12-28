"""Recheck the primary twenty worlds with the passing channel. Exact-prompt reuse only."""
import sys
import time
from types import FunctionType
from . import revise34 as ex
from . import qwen34 as q
from . import channel34 as ch

DIR = ex.OUT/'repeat'


def files():
    base = [ex.ROOT/v for v in ('PROTOCOL-34G.md','nous/repeat34.py')]
    return {f.relative_to(ex.ROOT).as_posix():ex.digest(f)
            for f in base+sorted(ch.DIR.glob('*.json'))}


def replay(infer=None):
    p=ex.plan()
    ex.check(all(v['passed'] for v in ch.verify()['preflight']['neutral'].values()),'Preflight')
    if infer and not (DIR/'plan.json').exists():
        ex.save(DIR/'plan.json',dict(at=time.time_ns(),files=files()))
    plan=ex.read(DIR/'plan.json')
    ex.check(files()==plan['files'],'Repetition lock')
    cache={}
    for path in sorted(ch.DIR.glob('??.json')):
        row=ex.read(path)
        ex.check(row['style']=='neutral','Neutral only')
        cache[row['screen'],row['allowed']] = (row['answer'],path.stem)
    results = {n:{} for n in ex.IDS}
    fresh=0
    for n in ex.IDS:
        for t in ex.MAIN:
            path=DIR/f'{n}{t}.json'
            old=ex.read(path) if path.exists() else None
            if old:
                ex.check(old['at']>=plan['at'],'Order')
            refs=[]
            def lookup(screen,allowed):
                nonlocal fresh
                stage = 'first' if not refs else 'final'
                key=(screen,allowed)
                if key in cache:
                    response,source=cache[key]
                else:
                    response=old[stage] if old else infer(screen,allowed)
                    source='run/'+n+t+'/'+stage
                    cache[key]=(response,source)
                    fresh+=1
                ex.check(list(response['logits'])==list(allowed) and max(response['logits'],key=response['logits'].get)==response['letter'],'Response')
                refs.append(source)
                return response
            row=q.trial(p,n,t,0,lookup)
            if old:
                ex.check(dict(at=old['at'],sources=refs,**row)==old,'Trace')
            elif infer:
                ex.save(path,dict(at=time.time_ns(),sources=refs,**row))
            else:
                raise ValueError('Missing record')
            results[n][t]=row['result']
        if infer:
            print('Rechecked',n,flush=True)
    by = [r for city in results.values() for r in city.values()]
    stats = dict(strict=sum(all(r['correct'] and r['checkRight'] for r in city.values()) for city in results.values()),
                 clear=sum(all(city[t]['correct'] for t in 'ABC') for city in results.values()),
                 pair=sum(all(city[t]['correct'] and city[t]['paid'] for t in 'RT') for city in results.values()),
                 correct=sum(r['correct'] for r in by),checks=sum(r['paid'] and r['due'] for r in by),
                 extra=sum(r['paid'] and not r['due'] for r in by),points=sum(r['points'] for r in by),
                 gap=sum(r['gap'] for r in by),fresh=fresh)
    return dict(rows=results,stats=stats)


if __name__ == '__main__':
    if '--run' in sys.argv:
        choose=FunctionType(q.choose.__code__,dict(q.choose.__globals__,question=ch.neutral))
        net=q.model()
        replay(lambda s,k:choose(net,s,k))
    print(replay()['stats'])
