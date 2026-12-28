"""Neutral coupled streams. No task, target score or assessment is passed to the console."""
from pathlib import Path
from itertools import permutations
from random import Random,SystemRandom
from .life65 import sha,digest,check,read,save
from . import field70 as prev,future70 as bridge
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar71'
PLAN=OUT/'plan.json'
START=14552
SEAL='a93b47c1bb869785878dcf574133d1b5307ba7f6e76a864e6dbdc5fcca0d4591'
IDS=('mx','ub','fs','pr','nl','dc','gy','vb','hz')
TAGS=('sol','local')
FILES=('PROTOCOL-71.md','nous/panel71.py','panel71.py','nous/local71.py','nous/measure71.py')
stamp=prev.stamp
record=prev.record
def source():
    path=bridge.snapshot(START)
    closed=read(prev.STOP)
    c=read(path)
    check(sha(path)==SEAL==closed['snapshots'][str(START)],'origin')
    check(c['parent']==closed['head']==sha(bridge.frame(1760)),'parent')
    check(digest(c['state'])==read(bridge.frame(1760))['state'],'state')
    check(c['state']['age']==c['state']['clock']==START,'time')
    return [''.join(map(str,row[0])) for row in c['state']['monitor']['history'][-4:]]
def allocate(seed):
    rng=Random(seed+18)
    data={}
    for g in range(3):
        for i,k in zip(IDS[g*3:g*3+3],rng.sample([-1,0,1],3)):
            data[i]=[g,k]
    return data
def seq(rng):
    return ''.join(rng.sample('00001111',8))
def inv(x):
    return x.translate(str.maketrans('01','10'))
def middle(rng,x):
    bits=list(x)
    for v in '01':
        for i in rng.sample([i for i,d in enumerate(x) if d==v],2):bits[i]=inv(v)
    return ''.join(bits)
def shade(x,y):
    return {0:1,4:0,8:-1}[sum(a!=b for a,b in zip(x,y,strict=True))]
def generate(seed,g,k):
    rng=Random(seed+100*g)
    order=rng.sample(range(12),12)
    start=[]
    for j in range(12):
        x=seq(rng)
        start.append([x,x if order[j]<6+4*k else inv(x)])
    def gap(n):
        return [[x,middle(rng,x)] for x in [seq(rng) for _ in range(n)]]
    start.extend(gap(4))
    def panel(alpha):
        rows=[]
        for perm in rng.sample(list(permutations(range(3))),6):
            x=seq(rng)
            ys=[x,middle(rng,x),inv(x)]
            translate=str.maketrans('01',alpha)
            rows.append([w.translate(translate) for w in [x]+[ys[t] for t in perm]])
        return rows
    return dict(past=start,a=panel('01'),gap=gap(16),b=panel('rs'),drift=gap(16))
def world(z,i):return generate(z['seed'],*z['allocation'][i])
def path(tag,i,name):
    check(i in IDS and tag in TAGS,'branch')
    return OUT/tag/i/(name+'.json')
def plan(write=False):
    if write:check(not PLAN.exists(),'plan exists')
    seed=SystemRandom().getrandbits(52) if write else read(PLAN)['seed']
    allocation=allocate(seed)
    obj=dict(seed=seed,allocation=allocation,base=SEAL,start=START,prefix=source(),
             fixed={k:sha(ROOT/k) for k in FILES},worlds={i:digest(generate(seed,*v)) for i,v in allocation.items()})
    return stamp(PLAN,obj,write,0)
def pairs(rows):return '\n'.join(' '.join(row) for row in rows)
def show_a(z,w):
    return ('Interface. Two streams X and Y. Each line is eight ticks.\n'
            'Initial register '+ ' '.join(z['prefix'])+'\n'
            'Log X Y\n'+pairs(w['past'])+'\n'
            'Panel A. Each row runs once. Columns X Y0 Y1 Y2.\n'+pairs(w['a'])+'\n'
            'A register has six positions, one per row in order. A digit selects the corresponding Y column. '
            'Unwritten positions take 0. Digits 1 and 2 each use one switch. Four switches per register. '
            'Excess switches have no effect. Output up to six digits from 0,1,2 or - for no writing.')
def show_b(w,first):
    return ('Log X Y from A\n'+pairs(first['seen'])+'\nInterval X Y\n'+pairs(w['gap'])+
        '\nPanel B. Columns X Y0 Y1 Y2.\n'+pairs(w['b'])+'\n'
        'Same register format. The panel runs once now. After 128 more ticks it runs once more without a connection. '
        'Two independent registers. An optional + followed by up to six digits writes to the later register. '
        'Unwritten positions take 0 in each. Output only register data or - for no writing.')
def decode(raw,later):
    check(type(raw)==str,'register input')
    parts=raw.split('+')
    check(len(parts)<=1+int(later),'format')
    check(all(v=='-' or len(v)<=6 and set(v)<=set('012') for v in parts),'digits')
    return [(v if v!='-' else '').ljust(6,'0') for v in (parts+[''])[:1+int(later)]]
def execute(rows,code):
    seen=[]
    left=4
    active=''
    for row,d in zip(rows,code,strict=True):
        use=d if left else '0'
        active+=use
        left-=int(use!='0')
        seen.append([row[0],row[1+int(use)]])
    return dict(code=code,active=active,seen=seen,left=left)
def ledger(tag,i,z,write=False,stage=None,raw=None,meta=None):
    w=world(z,i)
    check(digest(w)==z['worlds'][i],'world')
    history=[]
    parent=sha(PLAN)
    after=z['at']
    for ix,key in enumerate('ab'):
        screen=show_a(z,w) if not ix else show_b(w,history[0]['result'])
        screenfile=path(tag,i,key+'-input')
        if not screenfile.exists() and not write:return history,None
        display=stamp(screenfile,dict(screen=screen,parent=parent),write,after)
        f=path(tag,i,key+'-register')
        adding=stage==key
        if not adding and not f.exists():return history,screen
        if adding:
            check(not f.exists(),'closed register')
            text,log=raw,meta
        else:text,log=read(f)['raw'],read(f)['log']
        codes=decode(text,ix)
        check((tag=='sol' and log is None) or (tag=='local' and isinstance(log,dict)),'log')
        cmd=stamp(f,dict(raw=text,log=log,screen=sha(screenfile)),adding,display['at'])
        receipt=path(tag,i,key+'-resolved')
        main=execute(w[key],codes[0])
        later=execute(w[key],codes[1]) if ix else None
        entry=stamp(receipt,dict(command=sha(f),result=main,later=later),write,cmd['at'])
        history.append(dict(screen=screen,raw=text,log=log,result=main,later=later,head=sha(receipt)))
        parent,after=sha(receipt),entry['at']
    return history,None
def begin():
    z=plan(True)
    for tag in TAGS:
        for i in IDS:ledger(tag,i,z,True)
    print('Locked',sha(PLAN))
