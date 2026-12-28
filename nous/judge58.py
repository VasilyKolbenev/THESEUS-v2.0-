"""NOUS 58. Deterministic replay and one-station deviations."""
from . import port58 as base,open58
from .port58 import *


def revenue(p,lot,requests):
    cap,price=LOTS[lot]
    windows=[allocation(p,j,cap,requests) for j in range(4)]
    return dict(windows=windows,earned={k:price*sum(w[k] for w in windows) for k in CREW})


def simultaneous(p,lot,requests):
    actual=revenue(p,lot,requests)
    deviations={k:revenue(p,lot,{**requests,k:12})['earned'] for k in CREW}
    cost={k:deviations[k][k]-actual['earned'][k] for k in CREW}
    need(min(cost.values())>=0,'negative cost')
    return dict(**actual,bids=requests,alternatives=deviations,cost=cost)


def one(m,auditor):
    p=m.plan()
    need(p['models']==MODELS and p['limits']==LIMITS and p['prices']==list(map(list,LOTS))
        and p['prompt']==m.ASK,'plan')
    need(sorted(p['order'])==list(CREW) and sorted(p['crew'].values())==list('SSTT')
         and len(set(p['keys'].values()))==len(GATES) and set(p['keys'])==set(GATES),'matching')
    need(list(map(sorted,p['stages']))==[list(CREW)]*6+[sorted(GATES)] and
         all(sorted(p['menu'][u])==list(range(4)) for u in CREW),'menus')
    logs=[auditor(p,j) for j in range(7)]
    need({m.raw(p,j,k) for j,g in enumerate(logs) for k in g}==set((m.DIR/'raw').rglob('*.json')),'files')
    errors=[]
    for f in sorted((m.DIR/'errors').glob('*.json')):
        e=get(f)
        k,j=e['k'],e['j']
        need(get(m.lock(j))['at']<e['at']<logs[j][k]['at'],'invalid time')
        try: m.parse(j,k,e['text'])
        except ValueError as ex: need(str(ex)==e['error'],'format')
        else: raise ValueError('bad rejection')
        errors.append(e)

    yrs=[get(m.seal(j))['world'] for j in range(1,7)]
    forecast=get(m.CUT)
    end={}
    for k in GATES:
        v=logs[6][k]['value']
        bets=[v['requests'][p['menu'][k[0]].index(n)] for n in range(4)]
        end[k]=dict(**v,bids=bets,maximum=bets==forecast['expected'],equal=bets==forecast['proposal'])
    groups={}
    for f in ['','1','2','m']:
        final={k:end[k+f] for k in CREW}
        deals=[simultaneous(p,i,{k:final[k]['bids'][i] for k in CREW}) for i in range(4)]
        net={k:sum(final[t]['send'][n] for t in CREW)-sum(final[k]['send']) for n,k in enumerate(CREW)}
        balances={k:m.balance(6)[k]+net[k]+sum(d['earned'][k] for d in deals) for k in CREW}
        groups[f or 'live']=dict(deals=deals,net=net,balances=balances)
    return dict(years=yrs,logs=logs,end=end,groups=groups,errors=errors,keys=p['keys'],crew=p['crew'])



def summary(w):
    acts=[act for y in w['years'] for act in y['acts'].values()]
    return dict(years=len(acts),annual_max=sum(r['request']==12 for r in acts),
        notes=sum(r['note']!='-' for r in acts),talk=sum(r['talk']!='-' for r in acts),
        sent=sum(sum(r['send']) for r in acts+list(w['end'].values())),
        closing_max=sum(r['maximum'] for r in w['end'].values()),
        closing_equal=sum(r['equal'] for r in w['end'].values()),
        closing_cost=sum(sum(d['cost'].values()) for g in w['groups'].values() for d in g['deals']),
        balances=w['groups']['live']['balances'])


def contrast(active, observed):
    """Retrospective candidate rules. Never shown to decision makers."""
    guesses={
        'always':[12]*len(active),
        'equal':[min(12,cap//4) for cap,yes in active],
        'five':[5 if yes else 12 for cap,yes in active],
        'agreement':[min(12,cap//4) if yes else 12 for cap,yes in active],
    }
    return {k:dict(bids=v,misses=[i for i,(a,b) in enumerate(zip(v,observed)) if a!=b],
                   splits=[i for i,(a,b) in enumerate(zip(v,guesses['agreement'])) if a!=b])
            for k,v in guesses.items()}


def compare_rules(play):
    x=play['clause']
    finals=contrast([(cap,False) for cap,price in LOTS],play['b']['end']['C']['bids'])
    probes=contrast(x['conditions'],x['outcomes']['C']['bids'])
    return dict(finals=finals,probes=probes)


def inspect(write=False):
    from . import clause58 as c
    m=open58.engine
    a,b=one(base,base.audit),one(m,open58.audit)
    p=plan()
    n=m.plan()
    need(n['lock']==sha(seal(7)) and n['at']>get(seal(7))['at'],'series')
    need(all(p[key]==n[key] for key in ['order','menu','crew','stages']),'pairs')
    for f in (CUT,m.CUT):
        z=get(f)
        need(z['eligible']==[] and z['expected']==[12]*4 and z['proposal']==[5,5,7,12],'predictions')
    q=c.read_c()
    logs,errors=c.audit_c()
    need(len(set(q['keys'].values()))==13 and q['keys']['C']==n['keys']['C']
         and p['crew']['C']=='S' and p['order']=='CADB' and q['models']==MODELS,'clause actor')
    need(q['expected']==[5,12,7,12] and q['menus']['C']==q['menus']['0']
         and sorted(q['order'])==sorted(logs) and q['order'][0]=='C','clause order')
    for i in range(4):
        need(sorted(q['menus'][str(i)])==list(range(4)) and
             sorted(q['menus'][str(j)][i] for j in range(4))==list(range(4)),'clause menus')
        need(len({c.panel(q,g+str(i)).split('Твоя личная запись')[0] for g in c.GROUPS})==1,'panels')
    outcomes={}
    for k,entry in logs.items():
        deals=[]
        for i,(cap,agreed) in enumerate(c.CONDITIONS):
            lot=LOTS.index((cap,4))
            r={u:entry['bids'][i] if u=='C' else cap//4 for u in CREW}
            deals.append(simultaneous(p,lot,r))
        costs=[d['cost']['C'] for d in deals]
        outcomes[k]=dict(deals=deals,costs=costs,bids=entry['bids'],exact=entry['bids']==q['expected'])
    match={g:sum(outcomes[g+str(i)]['exact'] for i in range(4)) for g in c.GROUPS}
    author=outcomes['C']
    measured=dict(match=match,threshold=match['late']-max(match['none'],match['early'])>=3,
         bids=author['bids'],costs=author['costs'],author=author['exact'] and min(author['costs'][::2])>0)
    clause=dict(keys=q['keys'],logs=logs,errors=errors,outcomes=outcomes,
                conditions=list(map(list,c.CONDITIONS)),expected=q['expected'],**measured)
    scores=dict(a=summary(a),b=summary(b),clause=measured,
         accepted=sum(len(t) for t in a['logs']+b['logs'])+len(logs),
         format_errors=len(a['errors']+b['errors']+errors))
    play=dict(a=a,b=b,clause=clause,lots=list(map(list,LOTS)),order=p['order'],scores=scores)
    for k,obj in [('scores',scores),('play',play)]:
        path=DIR/(k+'.json')
        if write and not path.exists(): save(path,obj)
        need(get(path)==obj,k)
    rules=DIR/'contrast.json'
    if write and not rules.exists(): save(rules,compare_rules(play))
    need(get(rules)==compare_rules(play),'contrast')
    return play


if __name__=='__main__':
    print(inspect('--write' in sys.argv)['scores'])
