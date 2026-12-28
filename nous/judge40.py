"""Audit all screens and reconstruct the display + 4 continuing cities."""
import inspect
import json
import sys
from .port40 import (ROOT,get,save,sha,need,OUT,plan,IDS,state,source,DAY,rows,key,replay,posts,
                     field,base,model)
from . import compare40 as other
from . import bench40 as bench
from .grade40 import grade

def check():
    p=plan()
    stored=get(OUT/'scores.json')
    need(stored['seal']==sha(OUT/'seal.json') and stored['scores']==grade(),'Main scoring')
    supplement=get(other.DIR/'scores.json')
    extra=other.audit()
    need(supplement['trials']==extra and all(x['complete'] for x in extra.values()) and
         supplement['plan']==sha(other.DIR/'plan.json'),'Additional results')
    for k,item in extra.items():
        ref=replay(p,key(p,item['n'],'A'))[0]['screen']
        first=item['events'][0]['screen']
        if item['test']=='U':
            need(ref==first,'Matching copy')
        else:
            def left(s):
                return [line.split(' | ')[0] for line in s.splitlines()]
            need(ref!=first and left(ref)==left(first),'Matched fields')
    return p,stored['scores'],extra

def successor(p,n):
    h=state(n)
    h.update(parent=sha(source(n)),session=key(p,n,'A'),day=DAY+183)
    ev=replay(p,h['session'])
    blocks=[]
    energy=0
    ct=h['city']
    for i,step in enumerate(posts(ev),1):
        ep=[bench.apply(step['tool'],c) for c in rows(p,n,i)]
        cost=int(step['fixed']+step['usage'])+len(ep)
        energy+=cost
        for j in range(3):
            ct['stock'][j]+=ct['capacity'][j]-ct['use'][j]-2*int(j==2 and i==1)
        blocks.append(dict(method=step['tool'],memo=step['memo'],lines=ep,cost=cost))
    energy+=sum(len(v['pins']) for v in ev if v['op']=='SCAN')
    ct['stock'][2]-=energy
    need(min(ct['stock'])>=0,'Inventory')
    pins=field(ev,'A')
    h['bench40']=dict(quarters=blocks,net=sum(x['net'] for x in ev),energy=energy,
         calibration=[dict(public=c['public'],readings={k:c['pins'][k] for k in pins},y=c['y']) for c in rows(p,n,0)],
         active=blocks[-1]['method'],note=ev[-1]['text'],
         sent=blocks[-1]['method'] if ev[-1]['op']=='COPY' else None)
    return h

def workshop(p,n):
    layout=p['layouts'][n]
    series={}
    for i,name in enumerate(('main','far')):
        live=bench.sample(p['seeds'][4+i],layout,bool(i))
        dead=bench.sample(p['seeds'][4+i],layout,bool(i),True)
        measures={}
        for pins in (*bench.CONTACTS,*bench.PAIRS):
            instrument=bench.blueprint(pins,'*'.join(pins),'g')
            measures[pins]=[bench.rate(instrument,part) for part in (live,dead)]
        # First 16 different histories, one polarity at a time for the visual bench.
        examples=[]
        for l in range(16):
            index=16*l+(l%8)
            examples.append([dict(pins=c['pins'],y=c['y'],public=c['public'])
                    for c in (live[index],live[index+8],dead[index],dead[index+8])])
        series[name]=dict(measures=measures,examples=examples)
    return series

def archive():
    p,results,controls=check()
    logs={}
    for k,r in p['rows'].items():
        logs[k]=dict(**r,events=replay(p,k))
    for k,r in controls.items():
        logs[k]=dict(n=r['n'],arm=r['test'],model=model(r['n'],'A'),events=r['events'])
    cities={}
    for n in IDS:
        h=successor(p,n)
        cities[n]=dict(city=h['city']['name'],model=h['model'],record=h['bench40'],
                       rule=base(n),bench=workshop(p,n),**results[n])
    return dict(cities=cities,logs=logs,code={f.__name__:inspect.getsource(f) for f in
             (bench.station,bench.apply,bench.blueprint)},count=sum(len(d['events']) for d in logs.values()))

def offline(data):
    web=ROOT/'web'
    page=(web/'bench40.html').read_text('utf-8')
    css=(web/'bench40.css').read_text('utf-8')
    script=(web/'bench40.js').read_text('utf-8')
    packed=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return page.replace('<link rel="stylesheet" href="bench40.css">','<style>'+css+'</style>').replace(
        '<script src="bench40.js"></script>','<script>window.PLAY='+packed+';\n'+script+'</script>')

def main(build):
    p=plan()
    data=archive()
    items={OUT/'play.json':data}
    for n in IDS:
        items[OUT/f'next/{n}.json']=successor(p,n)
    for f,v in items.items():
        if build and not f.exists():save(f,v)
        need(get(f)==v,'Snapshot '+str(f))
    page=ROOT/'NOUS-40.html'
    text=offline(data)
    if build:page.write_text(text,'utf-8',newline='\n')
    need(page.read_text('utf-8')==text,'Viewer')
    print(len(data['logs']),'sessions,',data['count'],'commands, 4 states OK')
    for c in data['cities'].values():
        print(c['city'],c['record']['active'],c['record']['energy'],c['arms']['A']['main']['hits'])
if __name__=='__main__':main('--build' in sys.argv)
