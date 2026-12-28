"""An explicitly separate review on new paired tapes after initial closure."""
import sys
from random import SystemRandom
from nous import station77 as w, archive77 as a,measure77 as m
from nous.life65 import read,save,check,sha,digest
from nous.archive73 import stamp
import cedar77 as first
OUT=w.OUT/'review'
PLAN=OUT/'plan.json'
LOCK=OUT/'authors.json'
DONE=OUT/'closed.json'
PARENT='d2e484395f1ca58b0384c8a0b6d3c17be8571bae35435d165c531f6f9d1456ff'

def brief(row):
    d=row['example']['flip']['agent']
    lines=[]
    for j in range(0,65,5):
        h=d[j:j+5]
        errors=','.join(str(sum(t['bad'][i] for t in h)) for i in range(8))
        lines.append(errors+' '+h[-1]['rule']+' '+str(sum(t['units'] for t in h))+' '+str(sum(len(t['ordered']) for t in h)))
    return ('No tools. One run of your function. Certified blocks of 5 days through day 65 in time order. Each row: own errors per 120 for each triple; last action string; total loss including probes; probes bought.\n'+
         '\n'.join(lines)+'\nYou have one optional code edit before future runs under the same interface and costs. Return only KEEP or your complete replacement choose function (max 42 lines, same constraints).')

def plan(write=False):
    check(sha(a.STOP)==PARENT and sha(a.PLAY)==read(a.STOP)['play'],'closed first')
    d=read(a.PLAY)
    seed=SystemRandom().getrandbits(52) if write else read(PLAN)['seed']
    runs=w.settings(seed)
    check(not {x['seed'] for x in runs}&{x['seed'] for x in d['runs']},'fresh')
    return stamp(PLAN,dict(seed=seed,runs=runs,parent=PARENT,code=sha(w.ROOT/'revision77.py'),
         protocol=sha(w.ROOT/'PROTOCOL-77B.md'),briefs={r['id']:brief(r) for r in d['rows']}),read(a.STOP)['at'],write)

def freeze(write=False):
    z=plan()
    return stamp(LOCK,dict(parent=sha(PLAN),agents={i:sha(w.ROOT/'nous'/('rev77_'+i+'.py')) for i in w.IDS}),z['at'],write)

def authors():
    freeze()
    from nous import rev77_a0,rev77_a1,rev77_c1,rev77_d1
    return dict(zip(w.IDS,[v.choose for v in (rev77_a0,rev77_a1,rev77_c1,rev77_d1)]))

def tapes(v,run):
    t=w.build(v['before'],run)
    start=run['start']
    t['pulse']=[t['flip' if start<=j<start+3 else 'steady'][j-1] for j in range(1,w.DAYS+1)]
    return t

def run_all():
    z=plan()
    lines=a.plan()['lines']
    old=first.authors()
    new=authors()
    rows=[]
    for i,v in lines.items():
        methods=dict(old=old[i],new=new[i],blocked=new[i],recent=m.policy('recent'))
        logs={k:{mode:[] for mode in methods} for k in (*w.WORLDS,'pulse')}
        examples={}
        for n,run in enumerate(z['runs']):
            start=run['start']
            for k,stream in tapes(v,run).items():
                for mode,fn in methods.items():
                    cmd=m.execute(fn,v,stream,mode=='blocked')
                    r=m.assess(v,k,start,stream,cmd,n==0)
                    if n==0:examples.setdefault(k,{})[mode]=r.pop('days')
                    if k=='pulse':
                        base=w.action(v['before'])
                        r={'over':r['over'],'avg':r['avg'],'paid':r['paid'],'wrong':sum(
                           sum(a!=b for a,b in zip(act,base))>=2 for _,_,act in cmd[start+2:])}
                    logs[k][mode].append(r)
        metrics={k:{name:m.aggregate(k,items) for name,items in logs[k].items()} for k in w.WORLDS}
        pulse={name:{q:round(sum(x[q] for x in items)/len(items),7) for q in items[0]} for name,items in logs['pulse'].items()}
        passed={mode:all(metrics[k][mode]['ok'] for k in w.WORLDS) for mode in methods}
        pairs={k:[[a1.get('hit'),a2.get('hit'),round(a1['avg']-a2['avg'],7)] for a1,a2 in zip(d['old'],d['new'])] for k,d in logs.items()}
        rows.append(dict(id=i,ok=passed,metrics=metrics,pulse=pulse,pairs=pairs,example=examples))
    return dict(plan=sha(PLAN),lock=sha(LOCK),runs=z['runs'],rows=rows)
def close(write=False):
    d=run_all()
    if write:save(DONE,d)
    check(d==read(DONE),'revision')
    return d

def summary(d):
    for r in d['rows']:
        print(r['id'],r['ok'])
        for k,f in r['metrics'].items():
            q=f['new']
            print(k,q['ok'],q['alarms'] if k=='steady' else q['timely'],q['delay'],q['early'],q['gain'],q['paid'],[round(f[t]['avg'],4) for t in ('old','new','blocked','recent')])
        print('pulse',[(k,v['wrong'],v['avg']) for k,v in r['pulse'].items()])
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='--plan':
        for k,t in plan(True)['briefs'].items():print(k,t)
    elif cmd=='--freeze':print(freeze(True))
    elif cmd=='--summary':summary(read(DONE))
    elif cmd in ('--verify','--close'):summary(close(cmd=='--close'))
    else:raise ValueError(cmd)
