"""Reconstruct the recorded screens, the city ledgers and the app without inference."""
import inspect
import sys
import json
from .office39 import (get,save,sha,ROOT,need,plan,state,slot,prior,commits,OUT,DAY,replay)
from .routes39 import run,totals,trials,batch,NAMES,inspect_case
from . import method39,score39,mirror39

def verify():
    p=plan()
    seal=get(OUT/'seal.json')
    marks=get(OUT/'labels.json')
    saved=get(OUT/'scores.json')
    need(marks['seal']==sha(OUT/'seal.json') and saved['labels']==sha(OUT/'labels.json')
         and seal['at']<=marks['at']<=saved['at'],'Order')
    need(saved['scores']==score39.evaluate(p),'Main scoring')
    add=mirror39.DIR
    saved2=get(add/'scores.json')
    need(saved['at']<=get(add/'plan.json')['at']<=get(add/'labels.json')['at']<=saved2['at']
         and saved2['labels']==sha(add/'labels.json') and saved2['scores']==mirror39.evaluate(),'Follow-up')
    return p,marks['cities'],saved['scores'],saved2['scores']

def successor(p,n):
    h=state(n)
    h.update(parent=sha(prior(n)),day=DAY+273,session=slot(p,n,'A'))
    steps=replay(p,h['session'])
    city=h['city']
    periods=[]
    for i,step in enumerate(commits(steps)):
        rows=[run(step['method'],case) for case in batch(p['draws'][i])]
        spent=len(rows)+totals(rows)['cost']
        for j in range(3):
            city['stock'][j]+=city['capacity'][j]-city['use'][j]-int(j==2)*spent
        need(min(city['stock'])>=0,'Inventory')
        periods.append(dict(method=step['method'],memo=step['memo'],lines=rows,energy=spent,result=totals(rows)))
    h['method39']=dict(quarters=periods,active=periods[-1]['method'],note=steps[-1]['text'],
         probes=[dict(method=v['method'],memo=v['memo'],response=steps[i+1]['screen'].split('Доступны')[0].strip())
                 for i,v in enumerate(steps) if v['op']=='TRY'])
    return h

def shadow(method,case):
    live=run(method,case)
    off=run(mirror39.free(method),case)
    return dict(live=live,off=off,delta=off['net']-live['net'])

def archive():
    p,marks,scores,extra=verify()
    cities={}
    logs={}
    for k,r in p['slots'].items():
        logs[k]=dict(city=state(r['n'])['city']['name'],model=r['model'],role=r['role'],steps=replay(p,k))
    for k,v in extra['events'].items():
        logs[k]=dict(city='Волгоград',model='Sol 6.2',role=v['tag'],steps=[v])
    cases=batch(p['draws'][2])
    near=trials(p['draws'][3])
    far=trials(p['draws'][4],True)
    for n,z in scores.items():
        h=successor(p,n)
        m=z['methods']['end']
        off=mirror39.free(m)
        cities[n]=dict(city=h['city']['name'],model=h['model'],log=h['session'],mark=marks[n],
           passed=marks[n][0] and z['improved'] and bool(sum(z['main']['end']['diff'].values())),
           record=h['method39'],results=z,rows=[shadow(m,c) for c in cases],
           disabled=dict(main=score39.rate(off,near),far=score39.rate(off,far)))
    pairs=[]
    for i in range(0,len(near),6):
        w,t=near[i:i+2]
        need(w['truth']==-t['truth'] and inspect_case(w)==inspect_case(t),'Twins')
        pairs.append(dict(public=run(scores['4']['methods']['end'],w)['public'],check=inspect_case(w),
                          w=w['truth'],t=t['truth']))
    sweep=get(OUT/'sensitivity.json')
    need(sweep['source']==sha(OUT/'scores.json'),'Wrong sensitivity source')
    return dict(cities=cities,logs=logs,extra=extra,names=NAMES,pairs=pairs,sweep=sweep['series'],
           code={f.__name__:inspect.getsource(f) for f in (method39.decide,shadow,mirror39.free)})

def offline(data):
    web=ROOT/'web'
    page=(web/'method39.html').read_text('utf-8')
    css=(web/'method39.css').read_text('utf-8')
    script=(web/'method39.js').read_text('utf-8')
    packed=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return page.replace('<link rel="stylesheet" href="method39.css">','<style>'+css+'</style>').replace(
        '<script src="method39.js"></script>','<script>window.PLAY='+packed+';\n'+script+'</script>')

def main(build):
    p=plan()
    data=archive()
    items={OUT/'play.json':data}
    for n in '1234':
        items[OUT/f'next/{n}.json']=successor(p,n)
    for f,v in items.items():
        if build and not f.exists():save(f,v)
        need(get(f)==v,'Snapshot '+str(f))
    page=ROOT/'NOUS-39.html'
    text=offline(data)
    if build:page.write_text(text,'utf-8',newline='\n')
    need(page.read_text('utf-8')==text,'Viewer')
    print(len(data['logs']),'sessions,',sum(len(v['steps']) for v in data['logs'].values()),'commands, 4 states OK')
    for n,c in data['cities'].items():
        print(c['city'],c['results']['main']['end']['delta'],c['results']['far']['end']['delta'],
              c['results']['improved'],c['passed'])

if __name__=='__main__':main('--build' in sys.argv)
