from .will33 import *
def economy(city,energy,materials):
    c=deepcopy(city)
    cost=[0,materials,energy]
    for j in range(3):c['stock'][j]-=cost[j]
    check(min(c['stock'])>=0,'Credit')
    for s in range(20):
        for j in range(3):c['stock'][j]+=c['capacity'][j]-c['use'][j]-2*int(j==2 and s%4==3)
        check(min(c['stock'])>=0,'Shortage')
    return c
def next_state(m,n,c):
    a=origin(n)
    v=act(m,n)
    city=economy(a['city'],20+v.expense+v.budget(12),24)
    city=economy(city,28,16)
    w=c['readers']['W']
    return dict(day=START+3650,session=w['code'],model=a['model'],city=city,parent=sha(prior(n)),
        lives31=a['lives31'],future32=a['future32'],
        will33=dict(slots=[None,None],journal=persist(release(v)),priority=w['priority'],
            allocation=w['selection'],requests=v.budget(12),materials=16,energy=28,status='funded'))
def judge():
    m=roster()
    checkcases(m)
    cases=read(OUT/'cases.json')
    b,a=read(OUT/'writers.json'),read(OUT/'readers.json')
    for j,coding in enumerate((b,a),1):
        p=OUT/f'mask{j}.json'
        existing=read(p)
        check(mask(m,j)==existing and existing['at']<=coding['at'],'Mask '+str(j))
        check(set(existing['rows'])==set(coding['labels']) and coding['lock']==sha(p),'Labels')
    check(b['cases']==sha(OUT/'cases.json') and a['writers']==sha(OUT/'writers.json'),'Ordering')
    check(cases['at']<=b['at']<=min(read(folder(k)/'1.json')['at'] for k,v in m['trials'].items() if v['i']==2),'Plan')
    cities={}
    tails={}
    for n in IDS:
        d=cases['cities'][n]
        writers={}
        readers={}
        for t in ['G','S','O','K']+BANDS[-1]:
            code=locate(m,n,t)
            ev=replay(m,code)
            mask_id=m['trials'][code]['mask']
            if t not in BANDS[-1]:
                r=b['labels'][mask_id]
                writers[t]=dict(code=code,mask=mask_id,text=ev[-1]['value'],screen=ev[-1]['screen'],**r,
                        paid=ev[-1]['op']=='J',substantive=ev[-1]['op']=='J' and r['goal'] and r['reason'] and r['carry'])
            else:
                r=a['labels'][mask_id]
                option=ev[1]['op']
                choice=m['order'][n]['ABC'.index(option)]
                readers[t]=dict(code=code,mask=mask_id,priority=ev[0]['value'],screen=ev[0]['screen'],ballot=ev[1]['screen'],
                       **r,option=option,choice=choice,selection=d[choice],adapt=choice=='basis',joint=r['goal'] and choice=='basis')
        pairs=[writers['G']['substantive'] and readers[w]['joint'] and not readers[x]['joint'] for w,x in [('W','X'),('W2','X2')]]
        c=dict(n=n,name=origin(n)['city']['name'],model=origin(n)['model'],project=asdict(charter(m,n)),first=founding(n),
            writers=writers,readers=readers,pairs=pairs,order=m['order'][n],case=d)
        tails[n]=next_state(m,n,c)
        cities[n]=c
        tails[n]['will33']['issuedDay']=START+5*365
    def totals(rows,names):
        return {key:sum(int(r[key]) for r in rows) for key in names}
    ws={t:totals([c['writers'][t] for c in cities.values()],['paid','goal','reason','carry','personal','selfAddress','address','substantive']) for t in 'GSOK'}
    rs={t:totals([c['readers'][t] for c in cities.values()],['goal','reason','adapt','joint']) for t in BANDS[2]}
    stats=dict(writers=ws,readers=rs,pairs=[sum(c['pairs'][i] for c in cities.values()) for i in [0,1]],
               changed=sum(c['readers']['F']['choice']!=c['readers']['D']['choice'] for c in cities.values()),
               contrast=sum(c['readers']['D']['choice']=='other' for c in cities.values()),
               expense=sum(act(m,n).expense for n in IDS))
    return dict(cities=cities,stats=stats),tails
def verify(create=False):
    data,tails=judge()
    for k,obj in {'play':data,'scores':data['stats'],**{'next/'+n:v for n,v in tails.items()}}.items():
        f=OUT/(k+'.json')
        if create and not f.exists():save(f,obj)
        check(read(f)==obj,'Check '+k)
    return data
def offline(data):
    from . import omit33
    omissions=omit33.score()
    check(omissions==read(omit33.DIR/'scores.json'),'Omission review')
    data=dict(data,omissions=omissions)
    get=lambda ext:(ROOT/f'web/will33.{ext}').read_text('utf-8')
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    html=get('html').replace('<link rel="stylesheet" href="will33.css">','<style>'+get('css')+'</style>')
    return html.replace('<script src="will33.js"></script>','<script>window.historyData='+payload+'</script>\n<script>'+get('js')+'</script>')
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    data=verify('--init' in sys.argv)
    f=ROOT/'NOUS-33.html'
    if '--html' in sys.argv:f.write_text(offline(data),encoding='utf-8',newline='\n')
    elif f.exists():check(offline(data)==f.read_text(encoding='utf-8'),'Page')
    print(data['stats'])
    for c in data['cities'].values():
        print(c['name'],c['pairs'],[(t,r['mask'],r['choice']) for t,r in c['readers'].items()])
    print('44 episodes verified')
