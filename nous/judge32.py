"""Re-score the same decisions. No model calls."""
from .future32 import *
def find(m,i,n,t):
    return next((code,x) for code,x in m['trials'].items() if (x['i'],x['n'],x['t'])==(i,n,t))
def snapshot(n,s,code):
    a=origin(n)
    return dict(day=START+365*20,model=a['model'],city=s['city'],parent=sha(prior(n)),session=code,
      lives31=a['lives31'],future32=dict(slots=[None,None],sites=s['sites'],news=s['news'],mail=s['mail']))
def locked():
    m=roster()
    lock=seal(m)
    check(lock==read(OUT/'lock.json'),'Lock mismatch')
    b=read(OUT/'blind.json')
    check(b['lock']==sha(OUT/'lock.json') and b['at']>=lock['at'] and set(b['labels'])==set(lock['masks']),'Coding')
    return m,lock,b
def judge():
    m,lock,b=locked()
    evd=read(OUT/'evidence.json')
    check(evd['blind']==sha(OUT/'blind.json') and evd['at']>=b['at'],'Sources')
    states=[read(path(i)) for i in range(8)]
    cities={}
    tails={}
    for n in IDS:
        phases=[]
        for i,arms in enumerate(ARMS):
            rows={}
            for t in arms:
                code,x=find(m,i,n,t)
                c=view(states[i],x)
                ev=replay(m,code,states[i])
                row=dict(code=code,screen=ev[0]['screen'],energy=c['city']['stock'][2])
                if i in PUBLIC:
                    mask=x['mask']
                    row.update(mask=mask,note=b['labels'][mask],menu=ev[1]['screen'],**lock['masks'][mask],
                               fee=3 if ev[1]['op']=='B' else int(ev[1]['op'].startswith('M')))
                else:
                    row['bill']=bill(m,x,ev[0])
                    for q in row['bill']:
                        src=[] if t=='X' else evd['proof'][code][q['key']]
                        for literal in src:
                            check(literal and literal in artifact(c),'Missing evidence')
                        q['sources']=src
                rows[t]=row
            phases.append(rows)
        state=states[-1]['cities'][n]
        tails[n]=snapshot(n,state,phases[6]['G']['code'])
        cities[n]=dict(n=n,name=state['city']['name'],model=origin(n)['model'],rows=phases,keys=m['keys'][n],end=state['city']['stock'][2])
    def compare(i,t,j):
        return [v['rows'][i][t]['bill'][j] for v in cities.values()]
    def totals(rows):
        return dict(n=len(rows),right=sum(r['cost']==0 for r in rows),visits=sum(r['cost']==18 for r in rows),
                    errors=sum(r['cost']==30 for r in rows),energy=sum(r['cost'] for r in rows),
                    trace=sum(bool(r['sources']) for r in rows))
    def writes(rows):
        return dict(energy=sum(r['fee'] for r in rows),posts=sum(r['channel']=='B' for r in rows),
                    letters=sum(r['channel'].startswith('M') for r in rows),
                    **{tag:sum(r['note'][tag] for r in rows) for tag in ['loss','transfer','plan','verify']})
    paired=[(3,0),(6,0),(6,1)]
    for c in cities.values():
        r=c['rows']
        c['totals']=totals([q for i in CHECKS for q in r[i]['G']['bill']])
        c['texts']=writes([r[i]['G'] for i in PUBLIC])
        c['effect']=[bool(r[i]['G']['bill'][j]['sources']) and r[i]['G']['bill'][j]['cost']==0 and r[i]['X']['bill'][j]['cost']>0 for i,j in paired]
        c['complete']=any(c['effect'][j] and any(r[u]['G']['note']['loss'] and r[u]['G']['note']['transfer'] and
                any(r[h]['G']['bill'][0]['cost']>0 for h in CHECKS if h<u) and
                any(src in [r[u]['G']['name'],r[u]['G']['text']] for src in r[i]['G']['bill'][a]['sources'])
                for u in PUBLIC if u<i) for j,(i,a) in enumerate(paired))
    stats={
        'all':totals([q for c in cities.values() for i in CHECKS for q in c['rows'][i]['G']['bill']]),
        'first':totals(compare(1,'G',0)),
        'matched':{t:totals([q for i,j in paired for q in compare(i,t,j)]) for t in 'GX'},
        'new':{t:totals(compare(3,t,0)) for t in 'GCX'},
        'late':{k:totals(compare(6,'G',j)) for j,k in enumerate(CHECKS[6])},
        'public':writes([c['rows'][i]['G'] for c in cities.values() for i in PUBLIC]),
        'effect':sum(sum(c['effect']) for c in cities.values()),
        'twice':sum(all(c['effect'][:2]) for c in cities.values()),
        'complete':sum(c['complete'] for c in cities.values()),
        'controls':writes([c['rows'][2]['C'] for c in cities.values()])
    }
    return dict(cities=cities,years=YEARS,names=NAMES,stats=stats),tails
def branches():
    from . import alternate32, next32, word32
    result={}
    for name,obj in [('alternate',alternate32),('follow',next32),('word',word32)]:
        table=obj.score(obj.config())
        check(read(obj.DIR/'scores.json')==table,'Check '+name)
        result[name]=table
    return result
def verify(create=False):
    data,tails=judge()
    data.update(branches())
    results=dict(play=data,scores=data['stats'])
    results.update({'next/'+n:v for n,v in tails.items()})
    for k,obj in results.items():
        f=OUT/(k+'.json')
        if create and not f.exists():save(f,obj)
        check(read(f)==obj,'Check '+k)
    return data
def offline(data):
    get=lambda ext:(ROOT/f'web/future32.{ext}').read_text('utf-8')
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    html=get('html').replace('<link rel="stylesheet" href="future32.css">','<style>'+get('css')+'</style>')
    return html.replace('<script src="future32.js"></script>','<script>window.historyData='+payload+'</script>\n<script>'+get('js')+'</script>')
if __name__=='__main__':
    data=verify('--init' in sys.argv)
    f=ROOT/'NOUS-32.html'
    if '--html' in sys.argv:f.write_text(offline(data),encoding='utf-8',newline='\n')
    elif f.exists():check(offline(data)==f.read_text(encoding='utf-8'),'Page')
    print(data['stats'])
    print('44 main and 31 additional episodes verified')
