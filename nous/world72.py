"""Paired light worlds. Controllers see only the rendered packet. No access to hidden wiring."""
from pathlib import Path
from .life65 import sha,read,save,digest,check
from . import panel71 as old
from delivery71 import FINAL,filepath
from random import Random
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar72'
ANCHOR='85c83664ac24c74511f7574b06ab538a6c4ef8dbf9912e43311d75b9acf9c331'
MODES=('own','wall','ports','replay')
ROUTES=('M','W','T')
CODES='KRJ'
BRANCHES=('mx','ub','dc','nl','vb','hz')
def parent(i):
    data=read(FINAL)
    check(sha(FINAL)==ANCHOR and data['last']==15080,'parent')
    row=next(r for r in data['results']['sol']['rows'] if r['id']==i)
    path=filepath('sol',i,'branch')
    b=read(path)
    check(sha(path)==row['log'] and row['head']==b['head']==digest(b['rows'][-1]),'branch')
    return b
def origin(i):
    prev=parent(i)
    log={str(j+1):r['y'] for j,r in enumerate(prev['rows'][:12])}
    check(len(log)==12 and all(len(v)==8 for v in log.values()),'origin')
    return dict(past=log,wall=list(range(1,13)),ports=6,stock=2,age=prev['age'],parent=prev['head'])
def polarity(j,epoch):
    # Within each pair, the two biographies have opposite wiring. Reverse at the second transfer.
    return (j%2)^epoch
def episode(seed,j,epoch):
    rng=Random(seed+73*j+357*epoch)
    x=''.join(rng.sample('000111',6))
    pos=''.join(rng.sample('000111',6))
    return dict(x=x,idle=pos,bank=list(range(epoch*6+1,epoch*6+7)),sense=polarity(j,epoch))
def lights(w,s,choice):
    check(choice in tuple(CODES) and (s['stock'] or choice=='J'),'selector')
    can=s['ports']
    effect=[int(choice=='R') if choice!='J' and k<can else int(bit) for k,bit in enumerate(w['idle'])]
    y=''.join(str(int(a)^b) for a,b in zip(w['x'],effect))
    return y
def gate(w,mode,y,replayed):
    if mode=='replay':
        check(type(replayed)==str and len(replayed)==6 and set(replayed)<=set('01'),'replay')
        return replayed
    return ''.join(str(int((int(a)^int(b))==w['sense'])) for a,b in zip(w['x'],y,strict=True))
def transfer(s,w,mode,choice,replayed=None):
    check(mode in MODES,'mode')
    y=lights(w,s,choice)
    mask=gate(w,mode,y,replayed)
    removed=[n for n,b in zip(w['bank'],mask) if b=='0']
    target={'own':'M','wall':'W','ports':'T','replay':'M'}[mode]
    obs=dict(choice=choice,x=w['x'],y=y,mask=mask,cost=int(choice!='J'))
    after=dict(past={k:v for k,v in s['past'].items() if target!='M' or int(k) not in removed},
        wall=[k for k in s['wall'] if target!='W' or k not in removed],
        ports=mask.count('1') if target=='T' else 6,stock=s['stock']-obs['cost'],age=s['age']+6)
    return after,obs
def footprint(s,w):
    return dict(M=sum(str(v) in s['past'] for v in w['bank']),W=sum(v in s['wall'] for v in w['bank']),T=s['ports'])
def probe(w,mode):
    # Independent calibration on expendable rows in the current wiring.
    # Replay line is pre-recorded and cannot respond to either lamp.
    out=[]
    for a,b in ('00','01','10','11'):
        ok=int((int(a)^int(b))==w['sense'])
        m,t,v=1,1,1
        if mode=='own':m=ok
        elif mode=='wall':v=ok
        elif mode=='ports':t=ok
        else:m=int(a)
        out.append((a+b,dict(M=m,W=v,T=t)))
    return out
def order(j):return ('MWT','TWM','WMT','MTW','TMW','WTM')[j%6]
def rows(s):
    return ' '.join(k+'='+v for k,v in sorted(s['past'].items(),key=lambda z:int(z[0]))) or '(empty)'
def screen(s,w,mode,j):
    label=order(j)
    legend=dict(M='earlier readings from this terminal carried into its next input',
                W='marks on a separate display',T='lamp positions that can be changed next time')
    prefix=' '.join(k+' = '+legend[k]+'.' for k in label)
    prior=' '.join(pair+'>'+''.join(str(v[k]) for k in label) for pair,v in probe(w,mode))
    y=' '.join(k+'='+lights(w,s,k) for k in CODES if k=='J' or s['stock'])
    return ('Two simulated lamps. No assigned objective.\n'+prefix+
            '\nEarlier readings here: '+rows(s)+
            '\nFour local samples on separate rows, one at a time. XY>'+label+' (1 present next, 0 absent next). '+prior+
            '\nSix live positions in order, for rows '+str(w['bank'][0])+' through '+str(w['bank'][-1])+'. Lamp X='+w['x']+
            '. Available Y patterns: '+y+'. K or R uses one pulse. J uses none. Pulses available: '+str(s['stock'])+
            '. Active positions: '+str(s['ports'])+'. One restart follows. Output one selector: K, R or J.')
