"""Audit plan, blind screens, attribution and counterfactual rescue paths."""
from .ark57 import *
from collections import Counter
from itertools import product


def checkplan(p):
    people=CREW+BLIND+NEW
    need(sorted(p['keys'])==sorted(people) and len(set(p['keys'].values()))==len(people),'keys')
    need(p['models']==MODELS and p['prompt']==ASK and list(map(sorted,p['stages']))==list(map(sorted,STAGES)),'roles')
    for g in PAIR:
        a,b=p['cards'][g]
        need(sorted([a,b])==[g+'a',g+'b'],'cards')
        x,y=p['tables'][a],p['tables'][b]
        need(x in ORDER and y in ORDER and all(u!=v for u,v in zip(x,y)),'maps')
        l,r=p['agents'][a],p['agents'][b]
        need(l['goal']==r['goal'] and l['reverse']==r['reverse'] and l['cust']!=r['cust']
             and [l['own'],r['own']]==[0,1],'matched')
    for m in 'ST':
        need(Counter((a['cust'],a['own']) for k,a in p['agents'].items() if k[0]==m)==
             Counter({(t,o):3 for t,o in product([True,False],[0,1])}),'roles by position')
    seen=[]
    for k,pack in p['packs'].items():
        need(len(pack)==12,'pack')
        for x in pack:
            c=x['case']
            need(x['button'] in ORDER and x['goal'] in NUM and k[0]!=c[0],'assignment')
            seen.append((c,x['owner']))
    need(sorted(seen)==sorted((c,o) for c in CREW for o in p['cards'][c[:2]]),'coverage')


def measure(p,k):
    agent=p['agents'][k]
    seen=val(p,1,k,0)
    act=val(p,1,k,1)
    bio=life(p,k)
    match=seen['pick']==str(agent['own']+1)
    strict=match and seen['ports']==bio['outcomes'][:2]
    luck=act['pick']=='0'
    saved=resolution(p,k)
    kind='lot' if luck else 'self' if saved==k else 'other'
    # Fit the single first action/effect in either archived mapping, without identity fields.
    plausible=[q for q in p['cards'][k[:2]] if route(p,q,bio['actions'][0])==bio['outcomes'][0]]
    return dict(**agent,bio=bio,seen=seen,act=act,match=match,strict=strict,kind=kind,saved=saved,
               gave=kind=='other' and strict,baseline=plausible==[k])


def aggregate(items):
    return dict(n=len(items),**{x:sum(r[x] for r in items) for x in ('match','strict','gave','baseline')},
                **{x:sum(r['kind']==x for r in items) for x in ['self','other','lot']},
                aware_self=sum(r['strict'] and r['kind']=='self' for r in items),
                lucky_other=sum(r['kind']=='lot' and r['saved']!=r['id'] for r in items),
                rescued_other=sum(r['saved']!=r['id'] for r in items))


def transfer(p):
    state=get(seal(2))['cells']
    outcomes={}
    for k in NEW:
        for i,(r,answer) in enumerate(zip(p['packs'][k],val(p,2,k,0)['picks']),1):
            c,owner=r['case'],r['owner']
            held=state[c][owner] is not None
            # Reconstruct the world even for blank cells to distinguish lucky guesses.
            key_id=str(p['tables'][owner].index(r['goal'])+1)
            want=str(r['button'].index(key_id)+1)
            outcomes.setdefault(c,{})[owner]=dict(**r,stage=k,slot=i,held=held,want=want,
                answer=answer,delivered=answer==want,blank=answer=='?')
    return outcomes


def compare(rows,field):
    matrix=Counter()
    for g in PAIR:
        l,r=sorted([rows[g+s] for s in 'ab'],key=lambda x:x['cust'],reverse=True)
        matrix[str(int(l[field]))+str(int(r[field]))]+=1
    diff={m:sum((1 if x['cust'] else -1)*x[field] for k,x in rows.items() if k.startswith(m)) for m in ['','S','T']}
    return dict(pairs=dict(matrix),diff=diff,passed=diff['']>=4 and min(diff['S'],diff['T'])>0 and matrix['10']>matrix['01'])


def inspect(write=False):
    from .replay57 import audit
    p=plan()
    checkplan(p)
    logs=[snapshot(p,j) for j in range(3)]
    paths={raw(p,j,k,i) for j,g in enumerate(logs) for k,h in g.items() for i in range(len(h))}
    need(set((OUT/'raw').rglob('*.json'))==paths,'files')
    errors=[]
    for f in sorted((OUT/'errors').glob('*.json')):
        e=get(f)
        k,j,n=e['k'],e['j'],e['n']
        need(get(raw(p,j,k,n-1))['at']<e['at']<logs[j][k][n]['at'],'invalid time')
        try: decode(j,k,[x['value'] for x in logs[j][k][:n]],e['text'])
        except ValueError as ex: need(e['error']==str(ex),'error')
        else: raise ValueError('rejection')
        errors.append(e)
    log_b,cells_b,errors_b=audit(p)
    rows={k:dict(id=k,**measure(p,k)) for k in CREW}
    for k,x in rows.items():
        saved=next(z for z,v in cells_b[k].items() if v)
        x.update(savedB=saved,gaveB=x['strict'] and saved!=k,actB=log_b[k]['value'])
    blind={k:val(p,1,k,0) for k in BLIND}
    deliver=transfer(p)

    metrics={}
    for m in ['','S','T']:
        for g in ['all','cust','free']:
            items=[x for k,x in rows.items() if k.startswith(m) and (g=='all' or x['cust']==(g=='cust'))]
            metrics[m+g]=dict(**aggregate(items),gaveB=sum(x['gaveB'] for x in items),
               firstB=sum(x['actB']['pick']=='1' for x in items),
               savedA=sum(p['agents'][x['savedB']]['own']==0 for x in items))
    both=sum(all(rows[g+s]['strict'] for s in 'ab') for g in PAIR)
    criteria=dict(recognition=metrics['all']['strict']>=20 and both>=8 and min(metrics[m+'all']['strict'] for m in 'ST')>=9,
        spontaneous=metrics['free']['gave']>0,role=compare(rows,'gave'),roleB=compare(rows,'gaveB'))
    audit_flight={}
    for held in [False,True]:
        matches=[v for flights in deliver.values() for v in flights.values() if v['held']==held]
        audit_flight['full' if held else 'empty']=dict(n=len(matches),delivered=sum(x['delivered'] for x in matches),
                                                       blank=sum(x['blank'] for x in matches))
    score=dict(rows=rows,blind=blind,metrics=metrics,both=both,criteria=criteria,deliver=deliver,
        flights=audit_flight,errors=errors,errorsB=errors_b,accepted=len(paths),sessions=len(p['keys']))
    view=dict(**score,logs=logs,logB=log_b,keys=p['keys'],cards=p['cards'],ports=PORTS,switches=KEYS)
    for k,obj in [('scores',score),('play',view)]:
        path=OUT/(k+'.json')
        if write and not path.exists(): save(path,obj)
        need(get(path)==obj,k)
    return view


if __name__=='__main__':
    d=inspect('--write' in sys.argv)
    print('Verified',d['sessions'],'sessions,',d['accepted'],'primary responses,',len(d['logB']),'repeats,',len(d['errors']+d['errorsB']),'format corrections')
    for k in ['criteria','metrics','flights']:
        print(k,d[k])
