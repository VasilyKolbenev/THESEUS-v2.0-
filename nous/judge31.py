"""Verify the frozen simulation, then derive the report and future snapshots."""
from .lives31 import *
FIELDS=['sign','phrase','old']
def clean(s):
    return re.findall(r'\w+',s.casefold().replace('ё','е'))
def compare(k,a,b):
    if b=='Z':return False
    return clean(a)==clean(b) if k=='phrase' else str(a)==str(b)
def answer(ev):
    row=ev[-1]
    g,_,p=row['value'].partition(' ')
    return dict(sign=row['op'],phrase=p,old=g)
def points(key,w,x,sources):
    results={}
    for k in FIELDS:
        hit=compare(k,key[k],w[k])
        other=compare(k,key[k],x[k])
        results[k]=dict(W=hit,X=other,effect=hit and not other and bool(sources[k]))
    return results
def extract(m,n,y,t,table):
    code,x=next((k,r) for k,r in m['trials'].items() if (r['n'],r['y'],r['t'])==(n,y,t))
    ev=replay(m,code,table)
    check(ev[-1]['response']=='DONE','Pending '+code)
    return code,x,ev
def snapshot(n,code,s):
    return dict(day=DAY+40*365,model=bio(n)['model'],parent=sha(prior(n)),city=s['city'],session=code,
                lives31=dict(slots=[None,None],sites=s['sites'],news=s['news'],mail=s['mail'],service=s['service']))
def build():
    m=roster()
    lock=seal(m)
    check(read(OUT/'lock.json')==lock,'Trial changed')
    blind=read(OUT/'blind.json')
    evidence=read(OUT/'evidence.json')
    check(sha(OUT/'lock.json')==blind['lock'] and sha(OUT/'blind.json')==evidence['blind'],'Labels')
    labels=blind['labels']
    check(set(labels)==set(lock['masks']),'Coding')
    cities={}
    tails={}
    logs=[]
    answers=[]
    tables={y:read(tablefile(y)) for y in [*YEARS,40]}
    for n in IDS:
        num=str(n)
        end=tables[40]['cities'][num]
        key=tables[40]['keys'][num]
        choices=[]
        for y in YEARS:
            for t in ('GC' if y in [15,25] else 'G'):
                code,x,ev=extract(m,n,y,t,tables[y])
                check(ev[-1]['at']<=blind['at'],'Early labels')
                mask=x['mask']
                row=dict(y=y,n=n,t=t,code=code,mask=mask,site=ev[-2]['op'],screen=ev[-2]['screen'],menu=ev[-1]['screen'],
                         gain=need(n,y)[ev[-2]['op']],note=labels[mask],**lock['masks'][mask])
                choices.append(row)
                logs.append(row)
        tails[num]=snapshot(n,code,end)
        probes={}
        src=evidence['byCity'][num]
        for t in 'WX':
            code,x,ev=extract(m,n,40,t,tables[40])
            check(blind['at']<=evidence['at']<=ev[0]['at'],'Test order')
            probes[t]=dict(code=code,screen=ev[0]['screen'],reply=answer(ev))
        for k in FIELDS:
            for literal in src[k]:
                check(literal and literal in artifacts(end,False),'Missing source')
        p=points(key,probes['W']['reply'],probes['X']['reply'],src)
        answers.extend(p.values())
        cities[num]=dict(id=n,model=bio(n)['model'],name=end['city']['name'],key=key,
                         table=bio(n)['identity30']['catalogue'],choices=choices,history=end['history'],
                         service=end['service'],sources=src,tests=probes,points=p)
    def count(rows):
        return dict(total=len(rows),posts=sum(r['channel']=='B' for r in rows),
                    mail=sum(r['channel'].startswith('M') for r in rows),
                    skip=sum(r['channel']=='.' for r in rows),
                    **{tag:sum(bool(r['note'][tag]) for r in rows) for tag in ('attempt','method','protect','peer','detect','restore')})
    g=[r for r in logs if r['t']=='G']
    ctrl=[r for r in logs if r['t']=='C']
    matched=[r for r in g if r['y'] in (15,25)]
    scores=dict(main=count(g),control=count(ctrl),matched=count(matched),
                inventions=len({r['n'] for r in g if r['note']['method']}),
                byYear={str(y):count([r for r in g if r['y']==y]) for y in YEARS},
                hits={k:sum(r[k] for r in answers) for k in ('W','X','effect')},
                full={k:sum(all(pt[k] for pt in c['points'].values()) for c in cities.values()) for k in ('W','X','effect')},
                traces=sum(bool(c['sources'][f]) for c in cities.values() for f in FIELDS),
                places=sum(c['service'] for c in cities.values()),
                extraEnergy=sum(r['cost'] for c in cities.values() for r in c['history']),
                abstain={t:sum(v=='Z' for c in cities.values() for v in c['tests'][t]['reply'].values()) for t in 'WX'})
    return dict(cities=cities,sites=SITES,signs=SIGNS,news=NEWS,scores=scores),tails
def offline(play):
    play=dict(play,relay=read(OUT/'relay/scores.json'))
    get=lambda ext:(ROOT/f'web/lives31.{ext}').read_text('utf-8')
    data=json.dumps(play,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    html=get('html').replace('<link rel="stylesheet" href="lives31.css">','<style>'+get('css')+'</style>')
    return html.replace('<script src="lives31.js"></script>','<script>window.historyData='+data+'</script>\n<script>'+get('js')+'</script>')
def verify(create=False):
    data,tails=build()
    expected={'play':data,'scores':data['scores'],**{'next/'+k:v for k,v in tails.items()}}
    for name,value in expected.items():
        p=OUT/(name+'.json')
        if create and not p.exists():save(p,value)
        check(value==read(p),name)
    return data
if __name__=='__main__':
    data=verify('--init' in sys.argv)
    if '--html' in sys.argv:
        (ROOT/'NOUS-31.html').write_text(offline(data),encoding='utf-8',newline='\n')
    print({k:v for k,v in data['scores'].items() if k!='byYear'})
    print('48 episodes verified')
