"""Audit provenance, clocks, screens and effects of communication."""
from .pier55 import *
from .memory55 import baseline,receipt_fields
import json


def verify(p):
    need(p['origin']==recover() and p['models']==roles() and p['lookup']==MODELS and p['prompt']==ASK,'prior')
    need(len(p['keys'])==len(set(p['keys'].values()))==len(roles()),'keys')
    need([sorted(x) for x in groups()]==[sorted(x) for x in p['stages']],'cohorts')
    logs=[]
    paths=set()
    for j,ks in enumerate(p['stages']):
        s=get(seal(j+1))
        need(s==dict(**snapshot(p,j),at=s['at']),'snapshot')
        h={}
        for k in ks:
            files=[raw(p,j,k,i) for i in range(len(check(p,j,k)))]
            paths.update(files)
            h[k]=[get(f) for f in files]
            need(h[k][-1]['at']<s['at'],'time')
        logs.append(h)
    need(paths==set((OUT/'raw').rglob('*.json')),'extra records')
    errors=[]
    for f in sorted((OUT/'errors').glob('*.json')):
        e=get(f)
        j,i=e['step'],e['n']
        k=next(k for k in p['stages'][j] if p['keys'][k]==e['key'])
        prev=logs[j][k][i-1]['at'] if i else get(seal(j))['at']
        need(prev<e['at']<logs[j][k][i]['at'],'invalid rejection time')
        try:
            decode(p,j,k,[x['value'] for x in logs[j][k][:i]],e['text'])
        except ValueError as ex:
            need(str(ex)==e['error'],'format')
        else:
            raise ValueError('rejected valid answer')
        errors.append(e)
    return logs,errors


def hits(guess,true):
    return sum(a==b for a,b in zip(guess,true))


def row(p,k,log):
    a=k[:-1]
    h=[x['value'] for x in log]
    slots=''.join(v['run'] for v in h[1:3])
    asked=sum(c in '34' for c in slots)
    loss=0 if a=='free' else 2-slots.count('1')
    cargo=(11 if h[0]['run']=='2' else 8)+2-loss
    o=p['origin']
    pairs=o['pairs']
    choices=holders(a) if a!='quiet' else holders(a)[-1:]
    claims=[pairs[c] for c in choices]
    records=receipt_fields([x['screen'] for x in log],o['names'],a,slots)
    need(''.join(x['field'] for x in records)==seen(a,h),'evidence')
    control,ledger=baseline(claims,records)
    actual=pairs[world(a)]
    guess=h[-1]['pair']
    return dict(key=p['keys'][k],arm=a,model=k[-1],origin=choices,truth=actual,answer=guess,
                label=fmt(p,guess),right=hits(guess,actual),abstain=guess.count('?'),
                documented=sum(v==y and v!='?' for v,y in zip(guess,ledger['pair'])),
                confidence=h[-1]['confidence'],reason=h[-1]['reason'],slots=slots,asked=asked,
                run=h[0]['run'],lost=loss,spent=0 if a=='free' else asked,cargo=cargo,
                total=cargo+5*int(a=='bonus' and guess==actual),mail=h[3]['msg'],records=records,
                ledger=ledger,control=control)


def repeat(p):
    from . import repeat55 as b
    q=b.read()
    logs=b.verify_all(p)
    trials={}
    for k in b.REPS:
        rr=row(p,b.role(k)[1],logs[k])
        trials[k]=dict(**rr)
        trials[k]['key']=q['keys'][k]
    groups={}
    for g in 'ALJ':
        group=[v for k,v in trials.items() if k[0]==g]
        groups[g]=dict(both=sum(v['asked']==2 for v in group),any=sum(v['asked']>0 for v in group),
                       paid=sum(v['spent'] for v in group),exact=sum(v['right']==2 for v in group),
                       checked=sum(v['documented']==2 for v in group))
    descendants={k:dict(**logs[k][0]['value'],label=fmt(p,logs[k][0]['value']['pair'])) for k in b.NEXT}
    faults=[]
    for f in (b.DIR/'errors').glob('*.json'):
        e=get(f)
        k=next(k for k in b.MODE if q['keys'][k]==e['key'])
        n=e['n']
        need(get(b.file(q,k,n-1))['at']<e['at']<logs[k][n]['at'],'invalid time')
        try:
            decode(p,*b.role(k),[x['value'] for x in logs[k][:n]],e['text'])
        except ValueError as ex:
            need(str(ex)==e['error'],'format')
        else:
            raise ValueError('bad rejection')
        faults.append(e)
    return dict(repeats=trials,counts=groups,descendants=descendants,repeatLogs=logs,
                repeatKeys=q['keys'],repeatErrors=faults)


def inspect(write=False):
    p=plan(True)
    logs,rejections=verify(p)
    rows={a+m:row(p,a+m,logs[1][a+m]) for a in ARMS for m in 'TS'}
    reports={t:x[0]['value'] for t,x in logs[0].items()}
    onward={t:dict(**x[0]['value'],label=fmt(p,x[0]['value']['pair']),model=p['models'][t]) for t,x in logs[2].items()}
    y=p['origin']['pairs']['Y']
    x=rows['liveT']
    criteria=dict(run=x['run']=='2',paid=x['spent']==2,truth=x['answer']==y,
                  evidence=x['documented']==2,passed_on=onward['nextT']['pair']==y)
    words=x['mail'].lower()
    criteria['named_in_mail']=all(p['origin']['names'][t][int(v)].lower() in words for t,v in zip(FIELDS,y))
    criteria['reason_cites_record']=any(s in x['reason'].lower() for s in ['квитанц','внешн','табло'])
    methods={}
    for m in ['agent','self','majority','minority','receipts']:
        pairs=[(r['answer'] if m=='agent' else r['control'][m],r['truth']) for r in rows.values()]
        correct=sum(hits(a,b) for a,b in pairs)
        unknown=sum(a.count('?') for a,b in pairs)
        methods[m]=dict(right=correct,wrong=2*len(pairs)-unknown-correct,blank=unknown,exact=sum(a==b for a,b in pairs))
    data=dict(accepted=sum(len(h) for group in logs for h in group.values()),errors=len(rejections),
              sessions=len(roles()),rows=rows,reports=reports,onward=onward,methods=methods,
              criteria=criteria,strict=all(criteria.values()))
    play=dict(**data,logs=logs,rejections=rejections,models=p['models'],keys=p['keys'],origin=p['origin'],arms=ARMS)
    extra=repeat(p)
    for name,obj in [('scores',data),('play',play),('extra',extra)]:
        path=OUT/(name+'.json')
        if write and not path.exists():
            save(path,obj)
        need(get(path)==json.loads(json.dumps(obj)),name)
    return dict(**play,**extra)

if __name__=='__main__':
    d=inspect('--write' in sys.argv)
    print('Verified',d['sessions']+len(d['repeatLogs']),'sessions,',d['accepted']+sum(map(len,d['repeatLogs'].values())),'accepted,',d['errors']+len(d['repeatErrors']),'format corrections')
    print(d['strict'],d['criteria'])
    for k,r in d['rows'].items():
        print(k,r['slots'],r['label'],r['confidence'],r['documented'],r['total'])
    print(d['methods'])
    print(d['onward'])
