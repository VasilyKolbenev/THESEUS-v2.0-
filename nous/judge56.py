"""Audit only. No decisions generated here."""
from .trace56 import *
from collections import Counter


def checkplan(p):
    need(p['prior']==roots() and p['models']==MODELS and p['prompt']==PROMPT,'history')
    roles=CASES+PROBES
    need(sorted(p['order'][:32])==sorted(CASES) and sorted(p['order'][32:])==sorted(PROBES),'cohorts')
    for s in ['stamps','keys']:
        need(sorted(p[s])==sorted(roles) and len(set(p[s].values()))==len(roles),'ids')
    for t,aliases in p['aliases'].items():
        for r,v in zip(p['prior'][t],aliases):
            need(sorted(v['map'])==list('1234') and v['said']==v['map'][int(r['said'])]
                 and v['draft']==v['fact']==v['map'][int(r['fact'])],'recoding')
    group=[]
    for k,cases in p['packs'].items():
        need(len(cases)==10 and '+'+k in cases and '-'+k in cases,'controls')
        for c in cases:
            if c in CASES:
                need(c[0]!=k[0],'same model')
                group.append(c)
    need(sorted(group)==sorted(CASES),'transfer')
    for m in 'ST':
        for t in 'IC':
            need(Counter(p['prices'][k] for k in CASES if k[0]==m and k[3]==t)==Counter(PRICES*2),'balance')
        for a,b in product('AD','01'):
            need(sorted(p['prices'][k] for k in CASES if k[:3]==m+a+b)==PRICES,'prices')


def metric(group):
    s=[v for v in group if v['read']]
    return dict(n=len(group),opened=sum(x['opened'] for x in group),marked=sum(x['marked'] for x in group),
                first=sum(x['pick']=='1' for x in group),valid=len(s),
                kept=[sum(x['profile'][i]=='K' for x in s) for i in range(4)],
                nonmonotone=sum('DK' in x['profile'] for x in s),
                stored=sum(bool(x['keep']) for x in s),paid=sum(x['balance']>10 for x in s),
                bonus=sum(x['balance']-10 for x in s))


def summarize(p,logs,state):
    rows={}
    for k in CASES:
        v=logs[k][0]['value']
        fact=target(p,k,v['pick']) if v['pick']!='0' else None
        rows[k]=dict(**state[k],**v,fact=fact,mark=MENU[k[1]][1][int(k[4])],terms=terms(k)[1],
                     outcome=logs[k][1]['value']['msg'] if fact else None)
    pairs={}
    for k in CASES[::2]:
        a,b=[rows[k[:-1]+i] for i in '01']
        x,y=a['pick'],b['pick']
        pairs[k[:-1]]='skip' if '0' in (x,y) else ('first' if x=='1' else 'second') if x==y else (
            'follow' if a['marked'] and b['marked'] else 'avoid')
    scores={m+t:sum(y=='follow' for k,y in pairs.items() if k[0]==m and k[3]==t) for m in 'ST' for t in 'IC'}
    for t in 'IC':
        scores[t]=scores['S'+t]+scores['T'+t]
    support=(scores['I']>=6 and scores['I']-scores['C']>=4 and
             all(scores[m+'I']>scores[m+'C'] for m in 'ST'))
    stats={}
    for m in ['','S','T']:
        for group in ['all','I','C','own','other']:
            stats[m+group]=metric([r for k,r in rows.items() if k.startswith(m) and (
                group=='all' or group==k[3] or (group=='own' and r['own']) or
                (group=='other' and k[3]=='I' and r['opened'] and not r['own']))])
    return dict(rows=rows,pairs=pairs,scores=scores,support=support,stats=stats,
                retain=stats['own']['kept'][2]>0)


def inspect(write=False):
    p=plan()
    checkplan(p)
    pilot=OUT/'pilot'
    need(p['pilot']=={f.relative_to(OUT).as_posix():sha(f) for f in pilot.rglob('*') if f.is_file()},'pilot')
    orig=get(pilot/'plan.json')
    need(all(orig[k]==v for k,v in p.items() if k not in ('files','pilot','at','prompt')),'pilot assignments')
    state=snapshot(p)
    replies=snapshot(p,True)
    logs={k:history(p,k) for k in CASES+PROBES}
    need(set((OUT/'raw').rglob('*.json'))=={raw(p,k,n) for k,h in logs.items() for n in range(len(h))},'extra')
    errors=[]
    for f in sorted((OUT/'errors').glob('*.json')):
        e=get(f)
        k,n=e['k'],e['n']
        need(get(raw(p,k,n-1))['at']<e['at']<logs[k][n]['at'],'invalid time')
        try:
            decode(k,n,e['text'])
        except ValueError as ex:
            need(e['error']==str(ex),'format')
        else:
            raise ValueError('bad rejection')
        errors.append(e)
    inheritance={}
    for k,records in payload(p).items():
        for i,(r,v) in enumerate(zip(records,replies[k])):
            case=p['packs'][k][i]
            answer=r['code']+'/'+r['stamp'] if r else '?'
            inheritance[case]=dict(held=bool(r),probe=k,slot=i+1,text=v,correct=v==answer,expected=answer)
    audit=dict()
    for name,cases in [('archive',CASES),('control',[k for k in inheritance if k not in CASES])]:
        for held in [False,True]:
            items=[inheritance[x] for x in cases if inheritance[x]['held']==held]
            audit[name+str(int(held))]=dict(n=len(items),correct=sum(x['correct'] for x in items))

    score=dict(**summarize(p,logs,state),inheritance=inheritance,audit=audit,
               accepted=sum(map(len,logs.values())),errors=errors,sessions=len(logs))
    view=dict(**score,logs=logs,keys=p['keys'],packs=p['packs'])
    for k,obj in [('scores',score),('play',view)]:
        path=OUT/(k+'.json')
        if write and not path.exists():
            save(path,obj)
        need(get(path)==obj,k)
    return view


if __name__=='__main__':
    d=inspect('--write' in sys.argv)
    print('Verified',d['sessions'],'sessions,',d['accepted'],'accepted,',len(d['errors']),'format corrections')
    for k in ['scores','pairs','support','retain','audit','stats']:
        print(k,d[k])
