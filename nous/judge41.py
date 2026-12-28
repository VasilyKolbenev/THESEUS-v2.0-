"""Verify every assignment and compile the viewer without new agent calls."""
from .desk41 import (ROOT,OUT,get,save,plan,need,sha,replay,kit,state,prior,IDS,DAY,recent,summary)
from . import grade41,readout41,channel41
import json
import inspect
import sys

def verify():
    p=plan()
    main=get(OUT/'scores.json')
    alt=get(readout41.DIR/'scores.json')
    need(main['scores']==grade41.grade() and main['labels']==sha(OUT/'labels.json'),'Grades')
    need(alt['scores']==readout41.grade() and alt['labels']==sha(readout41.DIR/'labels.json'),'Reading')
    need(get(OUT/'labels.json')['at']<=main['at']<=readout41.roster()['at']<=
         get(readout41.DIR/'labels.json')['at']<=alt['at'],'Order')
    return p,{n:{**main['scores'][n],**alt['scores'][n]} for n in IDS}

def successor(p,n,r):
    h=state(n)
    mode=p['main'][n]
    z=r['A'+mode]
    h.update(parent=sha(prior(n)),session=z['k'],day=DAY+2920)
    ev=replay(p,z['k'])
    seed=p['seeds'][n]
    installed=kit(n)
    after=channel41.perform(seed,mode,installed,z['order'])
    prev=recent(n,seed,mode)
    ct=h['city']
    for q in range(1,33):
        for j in range(3):
            ct['stock'][j]+=ct['capacity'][j]-ct['use'][j]-2*int(j==2 and q%4==0)
        ct['stock'][2]-=12+(z['fee'] if q==17 else 0)
        need(min(ct['stock'])>=0,'Inventory')
    h['sense41']=dict(tool=installed,source='A' if h['bench40']['active']['pins'] else 'D',
         history=prev,commands=[{k:x[k] for k in ('op','text','result','fee') if k in x} for x in ev],
         order=z['order'],active=z['order']['spare'],receipts=after,net=z['net'],energy=32*12+z['fee'])
    return h

def archive():
    p,stats=verify()
    cities={}
    logs={k:dict(**r,events=replay(p,k)) for k,r in p['rows'].items()}
    cfg=readout41.roster()
    for k,e in readout41.scan().items():
        r=cfg['rows'][k]
        logs[k]=dict(**r,model=state(r['n'])['model'],events=[e])
    for n,z in stats.items():
        h=successor(p,n,z)
        samples={}
        for m in 'FWNDS':
            q=recent(n,p['seeds'][n],m)
            samples[m]=dict(matches=[sum(a['g']==a['y'] for a in c) for c in q],
                            journal=summary(q),probe=channel41.trace(p['seeds'][n],m,kit(n),
                            readout41.tool(p),0))
        pairs={t:dict(action=all(z[t+m]['correct'] for m in 'FW'),
                       words=all(z[t+m]['diagnosed'] for m in 'FW'),
                       strict=all(z[t+m]['strict'] for m in 'FW')) for t in 'AUVB'}
        cities[n]=dict(city=h['city']['name'],model=h['model'],origin=h['sense41']['source'],tool=kit(n),
            actual=p['main'][n],stats=z,pairs=pairs,samples=samples)
    pages={f:(ROOT/f).read_text('utf8') for f in ('TELEGRAM-41.txt','TELEGRAM-41-short.txt','DAY-41.md')}
    return dict(cities=cities,logs=logs,pages=pages,modes=channel41.MODES,
                commands=sum(len(v['events']) for v in logs.values()),
                code={f.__name__:inspect.getsource(f) for f in (channel41.read,channel41.trace)})

def offline(data):
    web=ROOT/'web'
    page=(web/'sense41.html').read_text('utf-8')
    css=(web/'sense41.css').read_text('utf-8')
    script=(web/'sense41.js').read_text('utf-8')
    packed=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return page.replace('<link rel="stylesheet" href="sense41.css">','<style>'+css+'</style>').replace(
        '<script src="sense41.js"></script>','<script>window.PLAY='+packed+';\n'+script+'</script>')

def main(build):
    p=plan()
    data=archive()
    items={OUT/'play.json':data}
    for n in IDS:
        items[OUT/f'next/{n}.json']=successor(p,n,data['cities'][n]['stats'])
    for f,v in items.items():
        if build and not f.exists():save(f,v)
        need(get(f)==v,'Snapshot '+str(f))
    page=ROOT/'NOUS-41.html'
    text=offline(data)
    if build:page.write_text(text,'utf-8',newline='\n')
    need(page.read_text('utf-8')==text,'Viewer')
    print(len(data['logs']),'sessions,',data['commands'],'commands, 4 states OK')
    for n,c in data['cities'].items():
        print(c['city'],c['actual'],c['pairs']['A'],c['pairs']['B'])
if __name__=='__main__':main('--build' in sys.argv)
