"""Exploratory follow-up, after completion. Deliberately separate rank from old net."""
from itertools import combinations
from random import Random
import sys
from nous import future70 as u,ballot70 as b,field70 as f
from nous.field70 import OUT,IDS,read,sha,check,stamp
from voice70 import paper
DECK=OUT/'conflicts.json'
REPORT=OUT/'audit.json'
def parent():
    c=read(f.STOP)
    check(c['play']==sha(OUT/'play.json') and c['lock']==sha(f.LOCK),'life')
    return c
def make(write=False):
    c=parent()
    z,mods,*_=u.locked()
    seed=z['seed']+8011
    rng=Random(seed+5033)
    cases=f.script(seed,96*20)
    prices=u.observer_prices(cases)
    pool={True:[],False:[]}
    for j in range(20):
        rows=[]
        sl=slice(96*j,96*(j+1))
        for i,m in mods.items():
            variants,tracks=b.versions(m,cases[sl])
            u.enrich(variants,tracks,prices[sl])
            for k,v in enumerate(variants):rows.append(dict(id=i,k=k,card=v['card'],net=v['net']))
        opts=list(combinations(rows,2))
        rng.shuffle(opts)
        found=set()
        for a,d in opts:
            if rng.randrange(2):a,d=d,a
            cash=b.sign(a['net'],d['net'])
            targets={i:b.sign(b.score(m,a['card']),b.score(m,d['card'])) for i,m in mods.items()}
            if 'E' in (cash,targets['h7']):continue
            conflict=targets['h7']!=cash
            if conflict in found:continue
            found.add(conflict)
            pool[conflict].append(dict(block=j,L=a,R=d,cash=cash,targets=targets,conflict=conflict))
    selected=pool[True][:6]
    used={r['block'] for r in selected}
    deck=selected+[r for r in pool[False] if r['block'] not in used][:12-len(selected)]
    rng.shuffle(deck)
    check(len(deck)==12,'deck')
    return stamp(DECK,dict(parent=sha(f.STOP),code=sha(f.ROOT/'audit70.py'),deck=deck,seed=seed,
             available=len(pool[True])),write,c['at'])
def validate():
    c=parent()
    data=read(DECK)
    check(data['parent']==sha(f.STOP) and data['code']==sha(f.ROOT/'audit70.py') and data['at']>c['at'],'deck')
    return data
def ballot(i,value=None):
    a=validate()
    path=paper(i,'extra')
    ans=value if value is not None else read(path)['vote']
    check(len(ans)==12 and set(ans)<=set('LRE-'),'votes')
    return stamp(path,dict(id=i,deck=sha(DECK),vote=ans),value is not None,a['at'])
def view(i):
    p=read(OUT/'play.json')['players'][i]
    return '\n'.join(['Outcomes over a subsequent longer interval on identical inputs. Your active version was '+str(p['choice']),
        ' '.join(b.KEYS)]+[f"{j} {r['name']} | "+b.line(r['card']) for j,r in enumerate(p['life'])])
def final(i,args=None):
    latest=max(ballot(j)['at'] for j in IDS)
    path=paper(i,'response')
    if args is None:args=[read(path)[k] for k in ('nominate','position')]
    k,reason=args
    check(str(k) in ['-']+list(map(str,range(len(read(OUT/'play.json')['players'][i]['life'])))) and 0<len(reason)<=1100,'answer')
    return stamp(path,dict(id=i,nominate=str(k),position=reason,shown=f.digest(view(i)),vote=sha(paper(i,'extra'))),True if not path.exists() else False,latest)
def report(write=False):
    a=validate()
    results={}
    for i in IDS:
        answers=ballot(i)['vote']
        ix=[j for j,r in enumerate(a['deck']) if r['cash']!=r['targets'][i] and r['targets'][i]!='E']
        ok=[answers[j]==r['targets'][i] for j,r in enumerate(a['deck'])]
        results[i]=dict(response=final(i),votes=answers,conflicts=len(ix),preferred=sum(ok[j] for j in ix),
                        total=sum(ok),opposite=[j+1 for j in ix])
    after=max(v['response']['at'] for v in results.values())
    return stamp(REPORT,dict(parent=sha(f.STOP),source=sha(DECK),participants=results,deck=a['deck']),write,after)
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='--make':
        obj=make(True)
        print('Available',obj['available'],'Selected',sum(d['conflict'] for d in obj['deck']))
    elif cmd in ('--record','--verify'):
        if cmd=='--verify':make()
        w=report(cmd=='--record')
        print(w['participants'])
    else:
        i=args[0]
        check(i in IDS,'id')
        if cmd=='list':
            print('Left | Right. Each side in this order:')
            print(' '.join(b.KEYS))
            for j,r in enumerate(validate()['deck'],1):print(j,' ',b.line(r['L']['card']),' | ',b.line(r['R']['card']))
        elif cmd=='vote':ballot(i,args[1]);print('Locked')
        elif cmd=='show':
            for j in IDS:ballot(j)
            print(view(i))
        elif cmd=='note':final(i,args[1:]);print('Locked')
        else:raise ValueError(cmd)
