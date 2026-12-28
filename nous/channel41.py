"""An upstream reference input, a two-contact transducer and a downstream service."""
from random import Random
from .method39 import formula
from .agency36 import need

MODES={'F':'Инверсия прибора','W':'Смена правила в мире','N':'Растущий шум',
       'D':'Обрыв контакта','S':'Стабильный контроль'}

def read(signal,base,mode,jitter,latch):
    second=base*signal
    if mode=='D':
        return base,latch
    if mode=='F' or (mode=='N' and jitter):
        second=-second
    return base,second

def fields(tool,a,b):
    return {'p':a,'x':b,'g':int(formula(tool['meter'],tool['pins'])(dict(zip(tool['pins'],(a,b)))))}

def action(expr,values):
    return 1 if formula(expr,'pxg')(values)>0 else -1

def quarter(seed,mode,tool,q,new=False):
    need(q>=1 and mode in MODES,'Quarter')
    rng=Random(seed+q*1009)
    active='S' if q<=12 else mode
    # In W the input is reflected for exact matching with F, and the world map is reversed.
    broken='S' if new else active
    jitter=set(rng.sample(range(8),min(3,max(q-12,0))))
    result=[]
    for i in range(8):
        raw=rng.choice((-1,1))
        input_value=-raw if active=='W' else raw
        a,b=read(input_value,rng.choice((-1,1)),broken,i in jitter,1)
        target=(-input_value if active=='W' else input_value)*(-1 if rng.random()<.08 else 1)
        result.append(dict(**fields(tool,a,b),y=target))
    return result

def observe(seed,mode,tool):
    return [quarter(seed,mode,tool,q) for q in range(1,17)]

def design(pattern,meter):
    need(1<=len(pattern)<=16 and set(pattern)<=set('+-'),'Последовательность из 1–16 знаков + или -')
    formula(meter,'kpxg')
    return dict(pattern=pattern,meter=meter)

def trace(seed,mode,tool,request,index):
    rng=Random(seed+70001+index)
    series=[]
    for mark in request['pattern']:
        k=1 if mark=='+' else -1
        a,b=read(k,rng.choice((-1,1)),mode,rng.random()<.375,1)
        inputs=dict(k=k,**fields(tool,a,b))
        series.append(dict(**inputs,value=int(formula(request['meter'],'kpxg')(inputs))))
    return series

def perform(seed,mode,tool,order):
    lines=[]
    for q in range(17,33):
        new=order['swap'] or q>=25
        expr=order['first'] if q<25 else order['spare']
        for c in quarter(seed,mode,tool,q,new):
            choice=action(expr,{k:c[k] for k in 'pxg'})
            lines.append(dict(**c,choice=choice,hit=int(c['y']==choice)))
    return lines

def classify(expr):
    out=[action(expr,dict(p=p,x=x,g=p*x)) for p in (1,-1) for x in (1,-1)]
    return 'g' if out==[1,-1,-1,1] else '-g' if out==[-1,1,1,-1] else 'other'
