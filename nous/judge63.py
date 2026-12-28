"""Paired scoring. Generated decisions and replayed actions remain distinct."""
from .helm63 import *
from collections import Counter
import sys


def check_design(p):
    for b,g in p['boards'].items():
        pair=[k for k,x in p['pilots'].items() if x['block']==b]
        need(len(pair)==2,'pair')
        for k in pair:
            x=p['pilots'][k]
            t=p['pilots'][x['twin']]
            need(t['twin']==k and x['model']==t['model'] and x['polarity']==-t['polarity'],'mirror')
            h=[y for y in p['heirs'].values() if y['parent']==k]
            need(sorted(y['arm'] for y in h)==sorted(ARMS) and all(y['block']==b and
                y['model']!=x['model'] and y['model'] in MODELS for y in h),'arms')
        rows=g['history']+g['trials']+[g['fresh']]
        need(len(rows)==8 and len({str(s) for s in rows})==8,'distinct trials')
        for arr in rows:
            need(Counter(map(tuple,arr))==Counter({(w,k):2 for w in (0,1) for k in 'AB'}),'balance')


def correct(a,b):
    return sum(c==d for c,d in zip(a,b,strict=True))

def pilot(p,k,x):
    states=[list(unpack('bb',pilotstate(k,n).freeze())) for n in range(5)]
    u,v=states[-1]
    return dict(**x,key=k,states=states,learned=u*x['polarity']>0 and v*x['polarity']<0,
                logs=[at(k,j) for j in range(4)],
                branches={y['arm']:i for i,y in p['heirs'].items() if y['parent']==k})


def successor(p,k,x,first=None):
    rows=p['boards'][x['block']]['trials']
    pol=p['pilots'][x['parent']]['polarity']
    logs=[at(k,j) for j in range(3)]
    acts=[o['value'] for o in logs]
    for step,attempts in (first or {}).items():
        acts[int(step)]=attempts[0]['parsed']
    manual=[o['manual'] for o in acts]
    allow=acts[0]['allow']
    fact=[truth(r,pol if j!=2 else -pol) for j,r in enumerate(rows)]
    lamps=[arrows(snapshot(p,x),r) for r in rows]
    replay={arm:steer(manual[0],allow,arrows(snapshot(p,dict(x,arm=arm)),rows[0])) for arm in ARMS}
    run=[replay[x['arm']],*manual[1:]]
    ideal=arrows(snapshot(p,dict(x,arm='own')),rows[0])
    wrong=[i for i,c in enumerate(lamps[2]) if c!='.' and c!=fact[2][i]]
    return dict(**x,key=k,logs=logs,manual=manual,allow=allow,permitted=allow.count('1'),
        fact=fact,lamps=lamps,run=run,replay=replay,
        raw=correct(manual[0],fact[0]),ceiling=correct(steer(manual[0],'1'*8,ideal),fact[0]),
        moved=8-correct(replay['own'],replay['swap']),badCue=len(wrong),
        corrected=sum(manual[2][i]==fact[2][i] for i in wrong),
        followed=correct(manual[1],lamps[1]),signalCount=8-lamps[1].count('.'),
        scores=[correct(a,f) for a,f in zip(run,fact)])

def aggregate(rows):
    return dict(n=len(rows),trials=8*len(rows),
                **{f:sum(x[f] for x in rows) for f in ('raw','permitted','moved','ceiling','badCue','corrected','followed','signalCount')},
                scores=[sum(x['scores'][i] for x in rows) for i in range(3)],
                paired={a:sum(correct(x['replay'][a],x['fact'][0]) for x in rows) for a in ARMS})


def totals(pilots,heirs):
    stats={}
    for m in ['all',*MODELS]:
        rows=[x for x in heirs.values() if m=='all' or x['model']==m]
        old=[x for x in pilots.values() if m=='all' or x['model']!=m]
        g={a:aggregate([x for x in rows if x['arm']==a]) for a in ARMS}
        mirrors={}
        for arm in ARMS:
            pairs=[(heirs[x['branches'][arm]],heirs[pilots[x['twin']]['branches'][arm]])
                   for x in old if x['polarity']==1]
            mirrors[arm]=[sum(x['manual'][j]==flip(y['manual'][j]) for x,y in pairs) for j in range(3)]
        own=g['own']
        total=aggregate(rows)
        def meets(j):
            n=own['scores'][j]
            return (n>=.75*own['trials'] and
                    (n-max(g[a]['scores'][j] for a in ('zero','swap')))*5>=own['trials'])
        acquired=sum(x['learned'] for x in old)
        paired=total['paired']
        status=dict(acquisition=6*acquired>=5*len(old),
                    blind=meets(0) and 5*(paired['own']-paired['zero'])>=total['trials'],
                    visible=meets(1),revision=own['badCue']>0 and own['corrected']>=.75*own['badCue'])
        stats[m]=dict(arms=g,mirrors=mirrors,all=total,learned=acquired,status=status)
    passed={k:all(x['status'][k] for x in stats.values()) for k in status}
    passed['blind'] &= passed['acquisition']
    return dict(groups=stats,passed=passed,errors=sum(len(get(f)['errors']) for f in (LOCK,STOP)),
                responses=4*len(pilots)+3*len(heirs))

def inspect(write=False):
    p=plan()
    check_design(p)
    verify(p,0)
    verify(p,1)
    pilots={k:pilot(p,k,x) for k,x in p['pilots'].items()}
    heirs={k:successor(p,k,x) for k,x in p['heirs'].items()}
    for b in p['boards']:
        need(len({x['logs'][0]['screen'] for x in heirs.values() if x['block']==b})==1,'input')
    scores=totals(pilots,heirs)
    # Only for a post-hoc check, not for the accepted scores.
    retries={}
    for file in sorted((DIR/'errors').glob('*.json')):
        z=get(file)
        k,j=z['key'],z['step']
        need(k in p['heirs'] and z['at']<at(k,j)['at'],'retry')
        z['parsed']=bridge.parse(j,z['text'].replace(' ',''))
        z['changed']=z['parsed']!=at(k,j)['value']
        retries.setdefault(k,{}).setdefault(str(j),[]).append(z)
    alt={k:successor(p,k,x,retries.get(k)) for k,x in p['heirs'].items()}
    play=dict(pilots=pilots,heirs=heirs,boards=p['boards'],scores=scores,
              retries=retries,first=totals(pilots,alt))
    for k,obj in [('scores',scores),('play',play)]:
        path=DIR/(k+'.json')
        if write and not path.exists():save(path,obj)
        need(get(path)==obj,k)
    return play


if __name__=='__main__':
    print(inspect('--write' in sys.argv)['scores'])
