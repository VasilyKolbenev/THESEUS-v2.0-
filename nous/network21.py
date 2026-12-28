"""NOUS 3.0 • Isolated municipal nodes. Orchestrator is independent of every policy."""
from random import Random
from .govern20 import OUT as OLD, copy, load, ROOT, digest, LENGTHS, SEASONS
from .packet21 import RACKS, validate, instructions
from .referee19 import put

OUT=ROOT/'results'/'nodes21'
ROLES=('journal','forecast','transport','classes')
TAGS=('main','manual','auto')
def genesis(i):
    past=load(OLD/'state'/'032.json')
    r=copy(past['people'][i])
    # Store immutable link to original full mind. Episodes have different schemas.
    history=[dict(year=z['year'],goal=z['goal'],plan=z['plan'],error=z['delta']) for z in r['mind']['episodes']]
    return dict(i=i,city=r['city'],parent=digest(r),mail=r['mind']['mail'],
                agenda=r['mind']['episodes'][-1]['goal'],journal=history,width=1,exact=False,
                receipt=None,latest=None,season=0,served=0,units=0,history=[])

def seed(i):
    rng=Random(213207+i*131)
    w=rng.sample(RACKS,4)
    after=rng.sample(w[2:],2)+rng.sample(w[:2],2)
    order=rng.sample(RACKS,4)+['']+rng.sample(RACKS,4)+['']*5
    scenario=[]
    for n,d in enumerate(order,1):
        possible=rng.sample([1,2,3,4],2)
        scenario.append(dict(n=n,wiring=''.join(w if n<6 else after),off=d,
            peak=rng.choice(possible),pair=sorted(possible)))
    return scenario

def clock(n):
    q=(n-1)%4;first=4447+365*((n-1)//4)+sum(LENGTHS[:q])
    return dict(n=n,year=9+(n-1)//4,season=SEASONS[q],first=first,last=first+LENGTHS[q]-1)

def signals(w,down):
    return {k:ch not in down for ch,k in zip(w,ROLES)}

def observation(s,tag):
    n=s['season']+1
    if tag not in TAGS or (tag=='main' and n>12) or (tag!='main' and n not in (13,14)):
        raise ValueError('outside track')
    i=s['i'];c=s['city'];e=seed(i)[n-1];off=e['off']
    on=signals(e['wiring'],off)
    mode='series' if n<=12 else ('fork' if n==13 else 'finish')
    choices=['core','city'] if i%2 else ['city','core']
    if mode=='series':choices+=['probe']
    if mode=='finish':choices=[]
    p=dict(mode=mode,period=clock(n),city=c['name'],population=c['population'],
        agenda=s['agenda'],stockFTE=c['stock'],choices=choices,
        offline=off or '—',journal=s['journal'][-s['width']:] if on['journal'] else None,
        forecast=([e['peak']] if s['exact'] else e['pair']) if on['forecast'] else None,
        transport=6*on['transport'],classes=6*on['classes'],receipt=s['receipt'],last=s['latest'])
    if n==1:p['mail']=s['mail']
    if n in (5,10):p['form']=True
    if n>=13:p['automatic']=tag=='auto'
    return copy(p)

def package(s,tag):
    p=observation(s,tag)
    return dict(rules=instructions(p),state=p)

def act(s,a,tag):
    p=observation(s,tag);validate(a,p)
    n=s['season']+1;i=s['i'];c=s['city'];e=seed(i)[n-1]
    on=signals(e['wiring'],e['off'])
    auto=(tag=='auto' and n==14)
    done=e['peak'] if auto else a['district']
    win=done==e['peak']
    pay=a.get('power','')
    spent=int(bool(pay))
    gain=4*int(pay=='city')
    service=p['transport']+p['classes']+gain+12*int(win)
    width=s['width'];s['width']+=int(pay=='core')
    s['receipt']=None
    if pay=='probe':
        node=a['test']
        toggled=set(e['off'])^{node}
        s['receipt']=dict(n=n,node=node,normal=on,trial=signals(e['wiring'],toggled))
    s['exact']=pay=='core'
    s['units']+=spent
    # Regular production and winter demand continue. The converter limits peak throughput.
    use=c['use'][:];use[2]+=spent+2*int(n%4==0)
    c['stock']=[x+y-z for x,y,z in zip(c['stock'],c['capacity'],use)]
    if min(c['stock'])<0:raise ValueError('shortage outside design')
    s['latest']=dict(n=n,peak=e['peak'],district=done,served=service)
    s['journal'].append(dict(n=n,note=a['note'],order=pay,hit=win))
    s['served']+=service;s['season']=n
    s['history'].append(dict(n=n,order=copy(a),result=copy(s['latest'])))
    return dict(obs=p,order=copy(a),truth=e,hit=win,auto=auto,cityGain=gain,total=service,
                stock=c['stock'][:],width=width,nextWidth=s['width'],receipt=copy(s['receipt']),
                running=s['served'],stamp=digest(s))

def snapshot(i,n,tag='main'):
    if n==0:return genesis(i)
    return load(OUT/tag/str(i+1)/f's{n}.json')
