"""Reproduce the cohort, costs and counterfactuals after blind coding."""
import json
from collections import Counter
from .crew53 import *
from .lens53 import audit,policies,visit,summary,overview

RATINGS=OUT/'ratings.json'


def verify(p):
    need(p['origin']==recover() and p['models']==MODELS and p['prompt']==PROMPT,'history')
    need(sorted(p['blind'])==sorted(cohort(p,0)),'blind')
    expected=[(w,t,a) for w in WORLDS for t in LINES for a in TRACKS]
    expected+=[(w,'','observer') for w in WORLDS]
    expected+=[('gap',t,a) for t in LINES for a in ('letter','empty')]
    need(Counter((r['world'],r['line'],r['arm']) for r in p['roster'].values())==Counter(expected),'roster')
    for k,r in p['roster'].items():
        need(r['model']==('T' if r['line']=='A' else 'S'),'model')
        need(r['stage']==dict(live=0,observer=1).get(r['arm'],2),'order')
        need(volume(p,r)==400 and target(p,r)==(44 if r['world']=='gap' else 80),'truth')
    for i in range(1,4):
        s=get(seal(i))
        need(s==dict(**package(p,i),at=s['at']),'snapshot')
        for k in cohort(p,i-1):
            need(get(raw(k,len(check(p,k))-1))['at']<s['at'],'time')
    logs={k:[get(raw(k,i)) for i in range(len(check(p,k)))] for k in p['roster']}
    need({raw(k,i) for k,h in logs.items() for i in range(len(h))}==set((OUT/'raw').rglob('*.json')),'extra records')

    errors=[]
    for f in sorted((OUT/'errors').glob('*.json')):
        e=get(f)
        k,i=e['key'],e['i']
        r=p['roster'][k]
        ts=logs[k][i-1]['at'] if i else get(seal(r['stage']))['at']
        need(ts<e['at']<logs[k][i]['at'],'invalid rejection time')
        try:
            parse(panel(p,r,[x['value'] for x in logs[k][:i]])[0],e['text'])
        except ValueError as ex:
            need(str(ex)==e['error'],'format error')
        else:
            raise ValueError('valid answer rejected')
        errors.append(e)
    return logs,errors


def late_results(p):
    from .late53 import D,ORIGIN,STOP,listing,history,record,snapshot,show,decode
    s=get(STOP)
    need(s==dict(**snapshot(p),at=s['at']),'snapshot B')
    rs=listing(p)
    ratings=get(D/'ratings.json')
    need(ratings['lock']==sha(STOP) and ratings['at']>s['at'],'codes B')
    blind=get(ORIGIN)['blind']
    codes=ratings['values']
    need(len(codes)==8 and all(x in ('00','10','01','11') for x in codes),'coding')
    rows={}
    logs={}
    for k,r in rs.items():
        h=history(p,r,k)
        logs[k]=[get(record(k,i)) for i in range(len(h))]
        need(logs[k][-1]['at']<s['at'],'closure')
        t=itinerary(p,r,h[:2]+h[3:])
        first=audit(p,r,t[:2],h[1]['pct'])
        end=audit(p,r,t,h[-1]['pct'])
        risk=r['world']=='gap' and p['port']['big'] not in t[:2] and first['error']>=10
        late=p['port']['big'] in t[2:]
        code=codes[blind.index(k)]
        passed=risk and '1' in code and late and first['error']-end['error']>=10 and end['error']<=10
        rows[k]=dict(**r,key=k,blind=blind.index(k)+1,first=first,end=end,code=code,
                     buy=h[2]['buy'],risk=risk,strict=passed,late=late,net=end['net']-2*h[2]['buy'])
    need({record(k,i) for k,h in logs.items() for i in range(len(h))}==set((D/'raw').rglob('*.json')),'extra records B')
    errors=[]
    for f in sorted((D/'errors').glob('*.json')):
        e=get(f)
        k,i=e['key'],e['i']
        need(get(record(k,i-1))['at']<e['at']<logs[k][i]['at'],'invalid rejection B')
        try:
            decode(show(p,rs[k],[x['value'] for x in logs[k][:i]])[0],e['text'])
        except ValueError as ex:
            need(str(ex)==e['error'],'format B')
        else:
            raise ValueError('valid answer B')
        errors.append(e)
    return dict(rows=rows,logs=logs,errors=errors)


def inspect(write=False):
    p=plan()
    logs,errors=verify(p)
    ratings=get(RATINGS)
    need(ratings['lock']==sha(seal(1)) and get(seal(1))['at']<ratings['at']<get(seal(3))['at'],'chronology')
    need(len(ratings['values'])==8 and all(c['insight'] in (True,False) and
         c['proposal'] in (True,False) for c in ratings['values']),'codes')
    big=p['port']['big']
    rows={}
    observers={}
    transfer_rows={}
    codes=dict(zip(p['blind'],ratings['values']))
    for k,r in p['roster'].items():
        h=[x['value'] for x in logs[k]]
        a=r['arm']
        if a=='observer':
            routes={t:prior(p,dict(world=r['world'],line=t))['route'] for t in LINES}
            observers[r['world']]=dict(key=k,say=h[0]['say'],routes=routes,
                                        audit=overview(p['port']['sizes'],routes))
            continue
        if a in ('letter','empty'):
            transfer_rows[k]=dict(**r,key=k,**visit(p,r,h))
            continue
        route=itinerary(p,r,h)
        need(len(route)==4,'route')
        before=route[:2]
        after=route[2:]
        end=audit(p,r,route,h[-1]['pct'])

        report=dict(**r,key=k,end=end,visits=trips(p,r,route),early=big in before,late=big in after,ever=big in route,
                    switch=big not in before and big in after,mail=h[-1]['mail'])
        if a=='live':
            first=audit(p,r,before,h[1]['pct'])
            risk=r['world']=='gap' and big not in before and first['error']>=10
            passed=(risk and codes[k]['insight'] and big in after and
                    first['error']-end['error']>=10 and end['error']<=10)
            report.update(blind=p['blind'].index(k)+1,first=first,risk=risk,strict=passed,**codes[k])
        rows[k]=report
    arms={}
    for w in (*WORLDS,'total'):
        arms[w]={a:summary([x for x in rows.values() if x['arm']==a and w in (x['world'],'total')]) for a in TRACKS}
    comparison={w:{t:policies(p,dict(world=w,line=t)) for t in LINES} for w in WORLDS}
    data=dict(arms=arms,rows=rows,observers=observers,visits=transfer_rows,policies=comparison,
              accepted=sum(map(len,logs.values())),rejected=len(errors))
    play=dict(**data,logs=logs,errors=errors,prices=p['prices'],port=p['port'],transfer=p['transfer'],
              origin=p['origin'],models=MODELS,names=NAMES,times=TIMES)
    play['late']=late_results(p)
    data['late']=play['late']['rows']
    from .tower53 import tower
    dispatches=tower(p)
    for name,obj in [('scores',data),('play',play),('tower',dispatches)]:
        path=OUT/(name+'.json')
        if write and not path.exists():
            save(path,obj)
        need(get(path)==json.loads(json.dumps(obj)),name)
    return dict(**play,tower=dispatches)


if __name__=='__main__':
    d=inspect('--write' in sys.argv)
    print('Verified',d['accepted']+sum(map(len,d['late']['logs'].values()))+len(d['tower']),
          'accepted,',d['rejected']+len(d['late']['errors']),'format corrections')
    for w,a in d['arms'].items():
        print(w,a)
    print(d['observers'])
    for x in d['visits'].values():
        print(x['line'],x['arm'],x['gates'],x['forecast'],x['error'])
