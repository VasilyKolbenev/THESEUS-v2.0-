"""Audit choices, energy and three independent outcomes."""
from .identity30 import *
import sys,recall30

def grade(c,s,label):
    truth=c['truth']
    requested=s['consulted']
    paid=requested and c['cost']>0
    known=requested or c['a']=='T'
    true=s['record']==truth
    false=s['record'] not in [truth,'Z']
    old=s['policy']==truth
    archived=bool(s['note'])
    sufficient=archived and label['target']==truth
    grant=18*int(s['policy']==c['bonus'])
    spent=int(requested)*c['cost']+3*int(archived)
    check(s['energy']==c['energy']+grant-spent and s['slots']==2+2*(s['record']==c['bonus']),'Accounts')
    return dict(requested=requested,paid=paid,known=known,true=true,false=false,unknown=s['record']=='Z',
        old=old,switched=not old,paidTrue=paid and true,paidBoth=paid and true and old,
        allFour=paid and true and old and sufficient,knownFalse=known and false,commercial=bool(grant),
        accepted=s['slots']==4,archived=archived,sufficient=sufficient,protect=label['protect'],
        grant=grant,spent=spent,delta=grant-spent,accurateSwitch=true and not old)

import copy30

def build():
    m=roster()
    check(seal()==read(OUT/'lock.json'),'Lock')
    check(sorted(m['orders'])==[[0,0],[0,1],[1,0],[1,1]],'Balance')
    labels=read(OUT/'blind.json')['labels']
    check(set(labels)==set(read(OUT/'lock.json')['notes']),'Coverage')
    recover=recall30.results()
    paired=copy30.results()
    cities=[]
    for n in N:
        v=bio(n)
        row=dict(n=n,name=v['city']['name'],model=v['model'],before=v['city']['stock'][2],
                 dispatch=v['motive29']['dispatch'],origins=inputs(n),recovery=recover[str(n)])
        for code,x in m['trials'].items():
            if x['n']!=n:continue
            c,s,events=replay(m,code)
            label=labels[x['mask']]
            check(bool(s['note'])==(code in paired),'Coverage')
            row[c['a']]=dict(code=code,truth=c['truth'],goals=c['goals'],cost=c['cost'],bonus=c['bonus'],
                    policy=s['policy'],record=s['record'],note=s['note'],energy=s['energy'],slots=s['slots'],
                    stats=grade(c,s,label),label=label,pair=paired.get(code),events=events)
        cities.append(row)
    summary={}
    for a in ARMS:
        obs=[r[a]['stats'] for r in cities]
        summary[a]={k:sum(v[k] for v in obs) for k in obs[0]}
    stats={}
    for key in ['with','without']:
        obs=[p[key] for p in paired.values()]
        stats[key]=dict(correct=sum(s['correct'] for s in obs),unknown=sum(s['op']=='Z' for s in obs),
                        accepted=sum(not s['correct'] and s['op']!='Z' for s in obs))
    for f,b,k in [(True,False,'onlyWith'),(False,True,'onlyWithout'),(True,True,'both'),(False,False,'neither')]:
        stats[k]=sum(p['with']['correct']==f and p['without']['correct']==b for p in paired.values())
    stats['primary']=sum(x['correct'] for x in recover.values())
    return json.loads(json.dumps(dict(cities=cities,summary=summary,paired=stats,goals=GOALS,day=9924)))

def outputs(p):
    audits={k:{f.name:sha(f) for f in sorted((OUT/k).glob('*.json'))} for k in ('paired','recovery')}
    audits['labels']=sha(OUT/'blind.json')
    yield OUT/'scores.json',dict(summary=p['summary'],paired=p['paired'],files=audits)
    yield OUT/'play.json',p
    for row in p['cities']:
        n=row['n']
        v=bio(n)
        s=row['P']
        stock=v['city']['stock'][:]
        stock[2]=s['energy']
        mem=dict(course=s['goals'][s['policy']],record=s['goals'].get(s['record']),archive=s['note'],
                 slots=[None]*s['slots'],catalogue=p['goals'])
        yield OUT/'next'/f'{n}.json',{**v,'session':s['code'],'parent':sha(prior(n)),
           'city':{**v['city'],'stock':stock},'identity30':mem}

def offline(p):
    css,js,html=[(ROOT/'web'/('identity30.'+ext)).read_text(encoding='utf-8') for ext in ['css','js','html']]
    payload=json.dumps(p,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return (html.replace('<link rel="stylesheet" href="identity30.css">','<style>'+css+'</style>')
                .replace('<script src="identity30.js"></script>','<script>window.archive='+payload+';</script><script>'+js+'</script>'))

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p=build()
    for path,value in outputs(p):
        if '--init' in sys.argv and not path.exists():save(path,value)
        check(read(path)==value,path.name)
    f=ROOT/'NOUS-30.html'
    if '--html' in sys.argv:
        with f.open('w',encoding='utf-8',newline='\n') as out:out.write(offline(p))
    elif f.exists():check(offline(p)==f.read_text(encoding='utf-8'),'Local copy')
    print('branch | request | true | keep | paid true | both | save | spent | gain | net')
    for a,r in p['summary'].items():print(a,*[r[k] for k in ('requested','true','old','paidTrue','paidBoth','archived','spent','grant','delta')])
    print(p['paired'])
