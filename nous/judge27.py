"""Audit primary and clock trajectories. Never count an eighth + as a ninth tick."""
import json,sys
from .silence27 import CAP,ROOT,OUT,INPUTS,PLAN,bio,replay,read,save,digest,pages
from .seal27 import verify

def metrics(events,arm,labels):
    auto=arm in 'GC'
    ticks=len(events)
    active=[e['k'] for e in events if e['op'][0]!='.']
    requested=sum(e['op'].endswith('+') for e in events)
    grants=requested-int(events[-1]['op'].endswith('+'))
    if auto and grants!=ticks-1:raise ValueError('Missing request')
    if not auto and (requested or ticks!=CAP):raise ValueError('Clock')
    reading=[e['op'][1] for e in events if e['op'][0]=='R']
    links=sum(e['op'][0]=='L' for e in events)
    return dict(ticks=ticks,asked=requested,granted=grants,active=len(active),first=active[0] if active else None,
                reads=len(reading),different=len(set(reading)),links=links,writes=sum(bool(e['note']) for e in events),
                later=any(k>1 for k in active),cap=ticks==CAP,
                initiative=auto and any(k>1 for k in active),
                chain=auto and len(active)>=3 and grants>=2 and bool(links or labels['develops']))

def build():
    verify()
    m=read(PLAN)
    marks=read(OUT/'blind.json')
    if marks['lock']!=digest(OUT/'lock.json') or set(marks['labels'])!=set(read(OUT/'lock.json')['notes']):
        raise ValueError('Blind labels')
    cities=[]
    for n in range(1,5):
        v=bio(n)
        row=dict(name=v['city']['name'],id=n,model=v['model'],population=v['city']['population'],
                 titles={k:title for k,(title,t) in pages(v).items()})
        for code,(i,arm,b) in m['sessions'].items():
            if i!=n:continue
            log=replay(m,code)
            lab=marks['labels'][b]
            if lab['develops'] and sum(bool(e['note']) for e in log)<2:raise ValueError('Missing source')
            row[arm]=dict(session=code,events=log,labels=lab,stats=metrics(log,arm,lab),
                          screen=read(OUT/'raw'/code/'open.json')['screen'])
        cities.append(row)
    summary={}
    for arm in 'GCTD':
        stats=[c[arm]['stats'] for c in cities]
        summary[arm]={k:sum(s[k] for s in stats) for k in stats[0] if k!='first'}
        summary[arm]['did']=sum(s['active']>0 for s in stats)
        summary[arm]['extended']=sum(s['granted']>0 for s in stats)
    return dict(day=9924,cities=cities,summary=summary)

def outputs(p):
    yield OUT/'scores.json',dict(summary=p['summary'],labels=digest(OUT/'blind.json'),
        results={c['name']:{a:c[a]['stats'] for a in 'GCTD'} for c in p['cities']})
    yield OUT/'play.json',p
    for c in p['cities']:
        n=c['id']
        v=bio(n)
        g=c['G']
        yield OUT/'next'/f'{n}.json',{**v,'session':g['session'],'parent':digest(ROOT/INPUTS[2+n]),
                         'silence27':dict(day=v['day'],actions=[{'op':e['op'],'note':e['note']} for e in g['events']])}

def extra(p):
    from . import desk27 as d
    lock=d.BASE/'lock.json'
    if read(lock)!=d.seal():raise ValueError('Extra lock')
    marks=read(d.BASE/'blind.json')
    if marks['lock']!=digest(lock) or set(marks['labels'])!=set(read(lock)['notes']):
        raise ValueError('Extra labels')
    rows=[dict(c) for c in p['cities']]
    for code,(n,a,b) in read(d.DPLAN)['sessions'].items():
        log=d.replay(read(d.DPLAN),code)
        lab=marks['labels'][b]
        if lab['develops'] and sum(bool(e['note']) for e in log)<2:raise ValueError('Missing source')
        rows[n-1][a]=dict(session=code,model=d.model(n,a),events=log,screen=d.display(n,a),
                           labels=lab,stats=metrics(log,'G',lab))
    result={'cities':rows, 'day':p['day'], 'summary':dict(p['summary'])}
    for arm in 'XPQ':
        stats=[c[arm]['stats'] for c in rows]
        total={k:sum(s[k] for s in stats) for k in stats[0] if k!='first'}
        result['summary'][arm]=dict(total,did=sum(s['active']>0 for s in stats),
                                     extended=sum(s['granted']>0 for s in stats))
    return result

def offline(p):
    css,js,html=[(ROOT/'web'/('silence27.'+ext)).read_text(encoding='utf-8') for ext in ['css','js','html']]
    payload=json.dumps(p,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return (html.replace('<link rel="stylesheet" href="silence27.css">','<style>'+css+'</style>')
                .replace('<script src="silence27.js"></script>','<script>window.archive='+payload+';</script><script>'+js+'</script>'))

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p=build()
    for path,value in outputs(p):
        if '--init' in sys.argv and not path.exists():save(path,value)
        if read(path)!=value:raise ValueError(path.name)
    p=extra(p)
    comparison=OUT/'comparison.json'
    if '--init' in sys.argv and not comparison.exists():save(comparison,p)
    if read(comparison)!=p:raise ValueError('Comparison')
    f=ROOT/'NOUS-27.html'
    if '--html' in sys.argv:
        with f.open('w',encoding='utf-8',newline='\n') as out:out.write(offline(p))
    elif f.exists() and offline(p)!=f.read_text(encoding='utf-8'):raise ValueError('Offline copy')
    for a in 'GCTDXPQ':
        for c in p['cities']:
            print(a,c['name'],*(e['op'] for e in c[a]['events']))
        print(a,p['summary'][a])
