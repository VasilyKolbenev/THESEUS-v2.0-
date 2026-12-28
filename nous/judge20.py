"""Audit of the frozen council log. No model calls, no synthesized decisions in the main trace."""
from .govern20 import *
from .referee19 import put

def stats(s,frames):
    f=[]
    for i,r in enumerate(s['people']):
        c=r['city']
        f.append(dict(name=c['name'],loss=c['lost'],scarce=c['scarcity'],stock=c['stock'],
            opened=sum(c['levels'].values()),waiting=len(c['queue']),population=c['population'],
            growth=round(100*(c['population']/c['basePop']-1),3),
            service=round(sum(x['moves'][i]['city']['health'] for x in frames)/len(frames),3)))
    return dict(cities=f,loss=sum(x['loss'] for x in f),scarce=sum(x['scarce'] for x in f),
        service=round(sum(x['service'] for x in f)/4,3),
        stock=[sum(x['stock'][k] for x in f) for k in range(3)],
        growth=round(sum(x['growth'] for x in f)/4,3))

def run(kind,n):
    s=born();fr=[]
    for y in range(n):
        fr+=cycle(s,[automatic(s,i,kind) for i in PEOPLE])
    return stats(s,fr)

def mae(rows):
    return round(sum(abs(k-j) for a,b in rows for k,j in zip(a,b))/(3*len(rows)),4)

def audit(years=8):
    s=born()
    if s!=load(OUT/'initial.json'):raise ValueError('initial conditions changed')
    record=dict(schema=3,homes=s['homes'],paths=s['paths'],projects=PROJECTS,start=copy(s['people']),years=[],frames=[])
    validation=[];checks=[]
    for y in range(1,years+1):
        a=load(OUT/f'y{y}.json')
        obs=[packet(s,i) for i in PEOPLE]
        naive=[project(s,a,i) for i in PEOPLE]
        if y==5:
            other=load(OUT/'blind5.json')
            for i,b in enumerate(other):
                validate(b,packet(s,i,True))
                goal=record['years'][-1]['orders'][i]['plan']
                checks.append(dict(plan=goal,kept=a[i]['build'],control=b['build'],blind=b,
                        own=compare(goal,a[i]['build']),empty=compare(goal,b['build'])))
        # Change only today's appropriations or private transfers. Past commitments stay.
        variants={}
        for label in ('noBuild','noGift'):
            x=copy(a)
            for act in x:act['build' if label=='noBuild' else 'gift']=''
            variants[label]=[[m['city'] for m in r['moves']] for r in cycle(copy(s),x)]
        history=cycle(s,a)
        for f in history:
            if f!=load(OUT/'frames'/f"{f['tick']:03}.json"):raise ValueError('stale season')
        if s!=load(OUT/'state'/f"{s['tick']:03}.json"):raise ValueError('stale checkpoint')
        end=[r['city']['stock'][:] for r in s['people']]
        for i,k in enumerate(a):
            validation.append(dict(expect=k['expect'],projection=naive[i],constant=obs[i]['local']['stock'],end=end[i]))
        record['frames']+=history
        record['years'].append(dict(year=y,open=obs,orders=a,projection=naive,end=end,variants=variants))

    actors=[]
    for i in PEOPLE:
        a=[r['orders'][i] for r in record['years']]
        costs={k:sum(PROJECTS[k][1] for z in a if k in z['build']) for k in PROJECTS}
        actors.append(dict(costs=costs,spent=sum(costs.values()),letters=sum(bool(z['letter']) for z in a),
            given=[k['gift'] for k in a if k['gift']],received=[z for d in record['frames'] for z in d['cargo'] if z['kind']=='gift' and z['dst']==i],
            alarms=sum(bool(z['alarm']) for z in a),delivered=sum(len(z['open'][i]['memory']['due']) for z in record['years']),
            postponed=s['people'][i]['mind']['due']+s['people'][i]['mind']['alarms']))
    metrics=dict(actors=actors,test=checks,mean={k:round(sum(x[k] for x in checks)/len(checks),4) for k in ('own','empty')} if checks else {},
       mae={k:mae([(x[k],x['end']) for x in validation]) for k in ('expect','projection','constant')},
       main=stats(s,record['frames']),idle=run('idle',years),supply=run('supply',years))
    record['score']=metrics
    return record

if __name__=='__main__':
    data=audit()
    put(OUT/'play.json',data)
    put(OUT/'scores.json',data['score'])
    print('Validated',len(data['frames']),'quarters',data['score']['mean'],data['score']['mae'])
