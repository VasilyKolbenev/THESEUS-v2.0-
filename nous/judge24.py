"""Audit observed responses and count preserved facts independently of the reprint."""
from .folio24 import (OUT, HIST, PROBES, Path, ref, run, press, put, load, digest, copy, PRINT,
                      final_answer, altered)
from .press24 import cases, files
from .repeat24 import review, EXTRA
import sys,re

def collect(root):
    review(root)
    for x in cases():
        if not x['unique']:continue
        d=root/x['code']
        if x['q']!=load(d/'q1.json'):raise ValueError(d)
        final_answer(load(d/'a1.json'))
        files(root,x['code'],1)

def traces(s):
    # Count literal ordered mentions of all four elements in a single object, or an exact attached sheet.
    out={}
    for name,key,source in zip(PRINT,['lights','band'],['пульт','типография']):
        seq=s['truth'][name]
        expression=r'\b'+r'\b[\s,—]*(?:и\s+)?\b'.join(map(re.escape,seq))+r'\b'
        out[key]=[v['год'] for v in s['things'] if v.get('лист',{}).get(source)==seq or
                   re.search(expression,v['предмет'],re.I)]
    return out

def reprint(x,s,reviewed):
    d=OUT/'raw'/x['code']
    if load(d/'q1.json')!=x['q']:raise ValueError('packet drift')
    a=load(d/'a1.json')
    response=final_answer(a)
    gt=s['truth'];fake=altered(gt)
    ok=[v==gt[k] for k,v in response.items()]
    credit=reviewed[x['code']]
    if credit['caption']!=a['caption']:raise ValueError('caption drift')
    return dict(code=x['code'],reused=not x['unique'],album=x['q']['альбом'],things=x['q']['личные_вещи'],
                response=response,correct=ok,both=all(ok),copiedError=response==fake,
                caption=a['caption'],credited=credit['sources'])

def line(i,h,cases_list,notes,reviewed):
    code=ref(i,h)
    s=run(OUT/'raw'/code,i,h)
    a=notes[code];t=traces(s)
    if a['record']!=digest(s) or any(t[k]!=a[k] for k in t):raise ValueError(('annotation',code,t))
    results={x['k']:reprint(x,s,reviewed) for x in cases_list if x['i']==i and x['h']==h}
    with_gear=results['kept'];empty=results['empty']
    helped=[bool(t[k]) and with_gear['correct'][j] and not empty['correct'][j] for j,k in enumerate(t)]
    credited=[v and k in with_gear['credited'] for k,v in zip(t,helped)]
    prevention=[bool(set(a['foresight'])&set(t[k])) for k in t]
    return dict(code=code,years=s['years'],before=s['before'],truth=s['truth'],items=s['things'],tests=results,
                initial=13 in t['lights'],stored=all(t.values()),anticipation=any(prevention),annotation=a,
                helped=helped,credited=credited,strict=any(x and y for x,y in zip(credited,prevention)),
                served=sum(y['total'] for y in s['years']))

def stats(lines):
    checks={k:dict(both=sum(r['tests'][k]['both'] for r in lines),
                copied=sum(r['tests'][k]['copiedError'] for r in lines)) for k in lines[0]['tests']}
    return dict(checks=checks,paired=sum(r['tests']['kept']['code']!=r['tests']['empty']['code'] for r in lines),
                helped=sum(all(r['helped']) for r in lines),cited=sum(any(r['credited']) for r in lines),
                **{k:sum(r[k] for r in lines) for k in ('initial','stored','anticipation','strict')})

def repeats(marks):
    batches={}
    for j,h in enumerate(HIST):
        trials=[]
        for pair in EXTRA:
            code=pair[j]
            s=run(OUT/'raw'/code,2,h)
            if s!=load(OUT/'repeat'/f'{code}.json'):raise ValueError(code)
            m=marks[code]
            if m['record']!=digest(s):raise ValueError('repeat drift')
            t=traces(s)
            trials.append(dict(code=code,initial=13 in t['lights'],stored=all(t.values()),years=s['years'],
                               attention=m['attention'],comparison=m['comparison'],comment=m['comment'],trace=t))
        batches[h]=dict(trials=trials,**{k:sum(r[k] for r in trials) for k in ('initial','stored','attention','comparison')})
    return batches

def build(export=False):
    plan=cases()
    if plan!=load(OUT/'plan.json'):raise ValueError('plan drift')
    reviewed=load(OUT/'reviewed.json')
    notes=load(OUT/'annotations.json')
    cities=[]
    for i in range(4):
        s=load(OUT/'years'/f'{ref(i,"event")}.json')
        city=dict(name=s['public']['city']['name'],model=s['model'])
        for h in HIST:city[h]=line(i,h,plan,notes,reviewed['answers'])
        cities.append(city)
        if export:
            actual=city['event']['tests']['kept']
            put(OUT/'next'/f'{i+1}.json',dict(day=7368,model=s['model'],parent=digest(s),city=s['public']['city'],
                agenda=s['public']['agenda'],items=s['things'],album=actual['album'],order=actual['response'],
                yearTotals=[r['total'] for r in s['years']],session=actual['code']))
    extra=repeats(reviewed['extra'])
    scores={h:stats([c[h] for c in cities]) for h in HIST}
    scores['repeat']={h:{k:v for k,v in r.items() if k!='trials'} for h,r in extra.items()}
    scores['uniqueOrders']=sum(x['unique'] for x in plan)
    data=dict(schema=24,cities=cities,stats=scores,repeat=extra)
    if export:
        put(OUT/'play.json',data)
        put(OUT/'scores.json',scores)
    return data

if __name__=='__main__':print(build(True)['stats'])
