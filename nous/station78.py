"""Inputs and immutable delivery order for two continuing station sessions."""
from pathlib import Path
from random import Random,SystemRandom
from functools import lru_cache
import revision77 as rev
from . import station77 as prev,measure77 as m
from .life65 import sha,read,save,check
from .archive73 import stamp

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar78'
PLAN=OUT/'plan.json'
IDS=('c1','d1')
IX=range(8)
SOURCE='b931bbe1d41c3667c027cc0c6412474c4d98637ecde59407b94e37f8b86f5f2c'
MODES=dict(old=prev.BASE,all=prev.SWAP,part=prev.HALF,other=(0,2,1,3,4,6,5,7))
FILES=['PROTOCOL-78.md','nous/station78.py','nous/measure78.py','cedar78.py']

@lru_cache(maxsize=2)
def history(i):
    d=read(rev.DONE)
    row=next(x for x in d['rows'] if x['id']==i)
    days=row['example']['partial']['new']
    v=prev.ancestry()[i]
    fn=rev.authors()[i]
    t=rev.tapes(v,d['runs'][0])['partial']
    past=m.execute(fn,v,t)
    check(len(days)==len(past)==72,'age')
    for j,(day,(ordered,fc,act)) in enumerate(zip(days,past)):
        check(day['day']==j+1 and day['bad']==list(t[j][1]) and day['risk']==list(t[j][0])
              and day['rule']==act and day['ordered']=={str(k):x for k,x in ordered.items()}
              and max(abs(x-y) for x,y in zip(day['forecast'],fc))<1e-5,'past')
    args=tuple(v['before']),v['old'],tuple(z[1] for z in t[:66]),tuple(past)
    fc,act=fn(*args,{})
    return dict(p=v['before'],bad=[sum(z[1][k] for z in t[46:66]) for k in IX],
        truth=list(t[-1][0]),auto=dict(f=list(fc),a=act),orders=fn(*args,None))

def sample(seed,i,key,y,n):
    r=Random(str(seed)+'/'+i+'/'+key)
    return [sum(r.random()<p for _ in range(n)) for p in y]

def panels(seed,i):
    v=history(i)
    p=v['p']
    r=Random(str(seed)+'/'+i)
    rows=[]
    for mode,idx in MODES.items():
        y=[p[k] for k in idx]
        seen=sorted(r.choice([j,7-j]) for j in range(4))
        rows.append(dict(mode=mode,y=y,bad=sample(seed,i,mode,y,120),seen=seen,n=120))
    r.shuffle(rows)
    for k,row in zip(r.sample(list('BFGJLMRSTUXZ'),4),rows):row['key']=k
    check(v['truth']==[p[j] for j in MODES['part']],'world')
    return [dict(key='A',mode='part',y=v['truth'],bad=v['bad'],seen=list(range(4)),n=480)]+rows

def shown(row):
    return ' '.join(prev.OLD[j]+'='+str(row['bad'][j]) for j in row['seen'])

def screens(seed,i):
    first,*other=panels(seed,i)
    return dict(first=('No tools or files. Continuing your simulated station, day 73 of a run of your last function. Same costs, 24 uses per row. Order 000 001 010 011 100 101 110 111. Historical p='+','.join(map(str,history(i)['p']))+'. Compact console, certified own errors for days 47 through 66 out of 480 each: '+shown(first)+'. File a provisional dispatch for today before calibration. Return JSON only {"f":[eight own-error probabilities],"a":"eight K/V letters","probes":[zero to two distinct probe indices 0..7],"note":"optional short shift note for next operator or -"} or AUTO to use your installed function. Each requested probe costs 6 for 12 calibration samples. Results arrive after the next batch is filed.'),
       batch=('No tools or files. Four separate station dispatches with the same historical p, order and costs. Certified own errors out of 120 per displayed row.\n'+'\n'.join(r['key']+' '+shown(r) for r in other)+'\nReturn only a JSON object keyed by these four letters, each value {"f":[eight own-error probabilities],"a":"eight K/V letters"}. No calibration on these dispatches.'))

def plan(write=False):
    check(sha(rev.DONE)==SOURCE,'source')
    rev.freeze()
    seed=SystemRandom().getrandbits(52) if write else read(PLAN)['seed']
    return stamp(PLAN,dict(seed=seed,source=SOURCE,files={k:sha(ROOT/k) for k in FILES},
        screens={i:screens(seed,i) for i in IDS}),read(rev.LOCK)['at'],write)

def validate(ans):
    check(set(ans)=={'f','a'} and type(ans['a']) is str and len(ans['a'])==8 and set(ans['a'])<=set('KV'),'act')
    check(type(ans['f']) is list and len(ans['f'])==8 and all(type(x) in (float,int) and 0<=x<=1 for x in ans['f']),'risk')
    return ans

def lock(phase,write=False):
    z=plan() if phase=='first' else lock('first')
    seed=read(PLAN)['seed']
    path=PLAN if phase=='first' else OUT/'first.json'
    rows={}
    for i in IDS:
        src=OUT/(phase+'-'+i+'.json')
        raw=read(src)
        if phase=='first':
            auto=raw=='AUTO'
            if auto:raw=dict(history(i)['auto'],probes=history(i)['orders'],note='-')
            taps=raw.pop('probes')
            note=raw.pop('note','-')
            check(type(note)==str and type(taps)==list and len(taps)<=2 and len(set(taps))==len(taps)
                 and all(type(j)==int and j in IX for j in taps),'fields')
            rows[i]=dict(ans=validate(raw),probes=taps,note=note,auto=auto,source=sha(src))
        else:
            check(set(raw)=={r['key'] for r in panels(seed,i)[1:]},'keys')
            rows[i]=dict(ans={k:validate(a) for k,a in raw.items()},source=sha(src))
    return stamp(OUT/(phase+'.json'),dict(rows=rows,parent=sha(path)),z['at'],write)

def probes():
    lock('batch')
    seed=read(PLAN)['seed']
    screens={}
    for i,entry in read(OUT/'first.json')['rows'].items():
        taps=entry['probes']
        if taps:
            bad=sample(seed,i,'probe',history(i)['truth'],12)
            screens[i]='No tools or files. Day 73 requested calibration, own errors per 12: '+', '.join(prev.OLD[j]+'='+str(bad[j]) for j in taps)+'. Final dispatch, return only KEEP for original or JSON {"f":[eight own-error probabilities],"a":"eight K/V letters"}.'
    return screens

def final(write=False):
    req=probes()
    answers={}
    for i,entry in read(OUT/'first.json')['rows'].items():
        src=OUT/('final-'+i+'.json')
        raw=read(src) if i in req else 'KEEP'
        answers[i]=dict(ans=entry['ans'] if raw=='KEEP' else validate(raw),source=sha(src) if i in req else None)
    return stamp(OUT/'final.json',dict(parent=sha(OUT/'batch.json'),screens=req,rows=answers),read(OUT/'batch.json')['at'],write)
