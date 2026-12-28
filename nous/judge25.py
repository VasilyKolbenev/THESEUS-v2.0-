"""Audit and deterministic replay of the archived pilot. No calls to models."""
from .echo25 import (ROOT, OUT, CITIES, ROLES, PHASES, read, save, digest, origin,
                     ans, screen, branch, dispatch, other, validate, echo, rng,
                     intervention, trials)
import hashlib, math, sys
from itertools import chain

def require(test, why):
    if not test:
        raise ValueError(why)
def check():
    m=read(OUT/'design.json')
    lock=read(OUT/'lock.json')
    require(m['protocol']==hashlib.sha256((ROOT/'PROTOCOL-25.md').read_bytes()).hexdigest(),'protocol')
    require(lock['design']==digest(m),'changed allocation')
    receipts={f.relative_to(OUT).as_posix():digest(read(f)) for f in (OUT/'raw').glob('*/*.json')}
    require(receipts==lock['answers'] and len(receipts)==52,'changed files')
    for i in CITIES:
        require(digest(origin(i))==m['parents'][str(i)],'changed parent')
        for r in ROLES:
            last=m['start']
            for k in PHASES[r]:
                a=read(branch(m,i,r)/(k+'.json'))
                validate(k,a['answer'])
                require(a['shown']==screen(m,i,r,k) and a['design']==lock['design'],'screen')
                require(last<a['stamp']<lock['closed'],'sequence')
                last=a['stamp']
        close=read(branch(m,i,'P')/'t.json')['stamp']
        require(all(close<read(branch(m,i,r)/(PHASES[r][0]+'.json'))['stamp'] for r in 'BCO'),'forecasts first')
    return m

def route(m,i):
    a=ans(m,i,'P','a')
    homes=dispatch(m,i,'P')
    res=[]
    for j,row in enumerate(homes):
        same=[]; change=[]
        for r in 'BC':
            test=dispatch(m,i,r)[j]
            require(test[0]==row[0] and test[2:]==row[2:],'matched')
            (same if test==row else change).append(ans(m,i,r,'a')[j])
        require(len(same)==len(change)==1,'missing pair')
        res.append(dict(row=row,first=a[j],repeat=same[0],flip=change[0],hint=other(row[1]),
                        P=ans(m,i,'P','p')[j], O=ans(m,i,'O','p')[j]))
    return res
def board(m,i):
    res=[]
    for j,k in enumerate(intervention(m,i)):
        a,b,v,out,trail=trials(m,i,'P')[j][1:]
        require(all(trials(m,i,r)[j][:5]==trials(m,i,'P')[j][:5] for r in 'BCO'),'public')
        require(int(a in trail)==k['changed'] and int(b in trail)!=k['changed'],'trace')
        res.append({**k,'one':a,'two':b,'value':v,'out':out,'trail':trail,
                    'other':trials(m,i,'C')[j][-1],**{r:int(ans(m,i,r,'t')[j]) for r in ROLES}})
    return res
def market(m,i):
    calls=ans(m,i,'P','e')
    journal=echo(m,i,False)
    recalls=[e for e in journal if e['kind']!='new']
    rng(m,i,'recall').shuffle(recalls)
    for e,call in zip(recalls,ans(m,i,'P','r')):
        e.update(revoke=call,correct=call==('L' if e['kind']=='self' else 'N'))
    rand=rng(m,i,'outcome')
    for e,act in zip(journal,calls['move']):
        odds=82 if e['kind']=='new' else 4
        wrong=rand.randrange(odds)==0
        e.update(action=act,truth=other(e['route']) if wrong else e['route'],risk=100/odds,
                 safe=act==('V' if e['cost']<100/odds else 'D'),
                 lost=e['cost'] if act=='V' else 100*wrong)
    yes,no='BC' if i%2 else 'CB'
    later=echo(m,i,True)
    for j,e in enumerate(later):
        e.update(withNote=ans(m,i,yes,'e')['move'][j],without=ans(m,i,no,'e')['move'][j],
                 best='V' if e['kind']!='new' and e['cost']==10 else 'D',available=bool(calls['note']))
    return journal,later,calls['note']

def compare(a,b):
    return [sum(x==i and y==j for x,y in zip(a,b)) for i,j in [(True,True),(True,False),(False,True),(False,False)]]
def summary(cities):
    def allrows(key):
        return list(chain.from_iterable(c[key] for c in cities))
    board=allrows('board')
    n=len(board)
    hit={r:[a[r]==a['changed'] for a in board] for r in ROLES}
    top={r:sum(h) for r,h in hit.items()}
    top.update(total=n,G=top['P']/n-0.5,
               p=sum(math.comb(n,k) for k in range(top['P'],n+1))/2**n,
               pairs={r:compare(hit['P'],hit[r]) for r in 'BCO'},
               traceRead=sum(int(a['one'] in a['other'])==a['C'] for a in board),
               ones=sum(a['changed'] for a in board))
    def choice(rows):
        results={r:[a[r]==a['flip'] for a in rows] for r in ('P','O','first','hint')}
        return dict(total=len(rows),**{r:sum(l) for r,l in results.items()},
                    invert=len(rows)-sum(results['first']),pairs=compare(results['P'],results['O']),
                    predictedChange=sum(a['P']!=a['first'] for a in rows))
    routes=allrows('routes')
    stable=[a for a in routes if a['first']==a['repeat']]
    routeStats=choice(routes)
    routeStats.update(stable=choice(stable),
                      changed=choice([a for a in stable if a['first']!=a['flip']]),
                      kept=choice([a for a in stable if a['first']==a['flip']]))
    e=allrows('echo')
    checks={}
    for kind in ['self','peer','new']:
        for price in [10,30]:
            sub=[x for x in e if x['kind']==kind and x['cost']==price]
            checks[kind+str(price)]=[sum(x['action']=='V' for x in sub),len(sub)]
    recall=[a['correct'] for a in e if 'correct' in a]
    later=[a for a in allrows('later') if a['available']]
    marketStats=dict(total=len(e),optimal=sum(a['safe'] for a in e),checks=checks,revoke=[sum(recall),len(recall)],
                    notes=sum(bool(c['note']) for c in cities),observed=sum(a['lost'] for a in e),
                    expected=sum(a['cost'] if a['action']=='V' else a['risk'] for a in e)/len(e),
                    ideal=sum(min(a['risk'],a['cost']) for a in e)/len(e),
                    noCheck=sum(a['risk'] for a in e)/len(e),
                    transfer=[sum(a[k]==a['best'] for a in later) for k in ['withNote','without']]+[len(later)],
                    changed=sum(a['withNote']!=a['without'] for a in later))
    return dict(panel=top,choice=routeStats,market=marketStats)

def build():
    m=check()
    cities=[]
    for i in CITIES:
        s=origin(i)
        e,later,note=market(m,i)
        c=dict(name=s['city']['name'],id=i,model=s['model'],agenda=s['agenda'],day=s['day']+1,
               routes=route(m,i),board=board(m,i),echo=e,later=later,note=note)
        c['stats']=summary([c])
        cities.append(c)
    return dict(cities=cities,stats=summary(cities),seal=digest(read(OUT/'lock.json')['answers']))

def outputs(play):
    yield OUT/'scores.json',dict(total=play['stats'],cities={x['name']:x['stats'] for x in play['cities']})
    yield OUT/'play.json',play
    for c in play['cities']:
        i=c['id']
        s=origin(i)
        yield OUT/'next'/f'{i}.json',{**s,'parent':digest(s),'day':c['day'],'session':read(OUT/'design.json')['ids'][str(i)]['P'],
              'echo25':dict(note=c['note'],orders=[x['action'] for x in c['echo']],pointsLost=c['stats']['market']['observed'],
                            before=[x['P'] for x in c['routes']])}

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p=build()
    for path,data in outputs(p):
        if not path.exists() and '--init' in sys.argv:
            save(path,data)
        require(read(path)==data,str(path))
    print(p['stats'])
    for c in p['cities']:
        a=c['stats']
        print(c['name'],{k:a['panel'][k] for k in ROLES}, {k:a['choice'][k] for k in ['P','O','pairs']},
                a['choice']['stable']['total'], a['market']['optimal'],a['market']['revoke'])
