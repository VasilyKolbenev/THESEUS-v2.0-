"""Paired counterfactual: force the same inspection, vary its result, balance four positions."""
import time
import sys
from . import revise34 as ex
from . import qwen34 as q

DIR = ex.OUT / 'rotation'
ARMS = 'RT'


def setup():
    p = ex.plan()
    files = (ex.ROOT / 'PROTOCOL-34B.md', ex.ROOT / 'nous/rotate34.py', ex.OUT / 'plan.json')
    lock = {f.name:ex.digest(f) for f in files}
    if not (DIR/'plan.json').exists():
        ex.save(DIR/'plan.json',dict(at=time.time_ns(), files=lock))
    ex.check(ex.read(DIR/'plan.json')['files']==lock, 'Rotation lock')
    return p


def screens(p, n, k, paid=True):
    order = p['order'][n][k:] + p['order'][n][:k]
    values = {t: '\n'.join([ex.street(n,t), ex.after(n,t,paid), ex.investments(n,order)]) for t in ARMS}
    return order, values


def run():
    p = setup()
    net = q.model()
    for n in ex.IDS:
        for k in range(4):
            order, views = screens(p,n,k)
            for t, screen in views.items():
                target = DIR / f'{n}{t}{k}.json'
                if target.exists():
                    continue
                # Compute every position again for this intervention.
                ans = q.choose(net,screen,'ABCD')
                ex.save(target, dict(at=time.time_ns(), order=order, screen=screen, answer=ans))
        print('Rotation finished',n,flush=True)


def combine(items, options):
    avg = {a:sum(m[a] for m in items)/len(items) for a in options}
    return dict(logits=avg, choice=max(avg,key=avg.get))


def verify():
    p = ex.plan()
    pl = ex.read(DIR/'plan.json')
    files = (ex.ROOT / 'PROTOCOL-34B.md', ex.ROOT / 'nous/rotate34.py', ex.OUT / 'plan.json')
    ex.check(pl['files']=={f.name:ex.digest(f) for f in files}, 'Rotation inputs')
    cities = {}
    deltas = []
    switch = good = unstable = pooled = initial = 0
    letters = dict.fromkeys('ABCD',0)
    for n in ex.IDS:
        city = []
        for k in range(4):
            order,views = screens(p,n,k)
            ex.check(len(set(screens(p,n,k,False)[1].values()))==1, 'No evidence leak')
            ex.check(views['R'].replace(ex.after(n,'R',True),ex.after(n,'T',True))==views['T'], 'Pair')
            row = dict(order=order)
            margin = {}
            for t in ARMS:
                rec = ex.read(DIR/f'{n}{t}{k}.json')
                ex.check(rec['screen']==views[t] and rec['order']==order and rec['at']>=pl['at'],'Input')
                scores = rec['answer']['logits']
                winner = max(scores,key=scores.get)
                ex.check(list(scores)==list('ABCD') and rec['answer']['letter']==winner,'Choice')
                letters[winner]+=1
                mapped = {action:scores[letter] for action,letter in zip(order,'ABCD')}
                row[t] = dict(logits=mapped, choice=max(mapped,key=mapped.get))
                margin[t] = mapped['old'] - mapped['move']
            row['delta'] = margin['R']-margin['T']
            switch += row['R']['choice'] != row['T']['choice']
            good += row['R']['choice']=='old' and row['T']['choice']=='move'
            deltas.append(row['delta'])
            city.append(row)
        pooled_city = {t:combine([r[t]['logits'] for r in city],p['order'][n]) for t in ARMS}
        for t in ARMS:
            best = ex.KEY[ex.WORLD[t]]
            unstable += len({r[t]['choice'] for r in city})>1
            initial += city[0][t]['choice']==best
            pooled += pooled_city[t]['choice']==best
        cities[n] = dict(pairs=city, mean=pooled_city)
    stats = dict(changed=switch, both=good, positive=sum(d>0 for d in deltas), zero=deltas.count(0),
                 negative=sum(d<0 for d in deltas), avg=sum(deltas)/len(deltas), unstable=unstable,
                 initial=initial, pooled=pooled, letters=letters)
    return dict(stats=stats,cities=cities)


if __name__ == '__main__':
    if '--run' in sys.argv:
        run()
    print(verify()['stats'])
