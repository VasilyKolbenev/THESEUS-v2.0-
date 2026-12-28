"""One local Qwen3 0.6B CPU. New context per biography. Greedy register or end of transmission."""
from . import panel71 as p
from .voice65 import forward
from .local17 import model,CHECK
import math
def question(prompt):
    return '<|im_start|>user\n'+prompt+' /no_think<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
def legal(line,second):
    if not line:return '012-~'
    if line=='-':return ''
    if '+' in line:return '012~' if len(line.split('+')[1])<6 else ''
    return ('012' if len(line)<6 else '')+('+' if second else '')+'~'
def unpack(steps,second):
    line=''
    for j,d in enumerate(steps):
        allow=legal(line,second)
        p.check(allow and set(allow)==set(d) and all(math.isfinite(x) for x in d.values()),'output mask')
        token=max(allow,key=d.get)
        if token=='~':
            p.check(j+1==len(steps),'end')
            return line or '-'
        line+=token
    p.check(not legal(line,second),'incomplete')
    return line
def run(net,screen,cache,second):
    cache,pred=forward(net,question(screen),cache)
    ids={c:net.tok.encode(c).ids[0] for c in '012-+'}
    p.check(all(net.tok.encode(c).ids==[v] for c,v in ids.items()),'charset')
    ids['~']=net.tok.token_to_id('<|im_end|>')
    line=''
    steps=[]
    while (allow:=legal(line,second)):
        d={c:float(pred[ids[c]]) for c in allow}
        steps.append(d)
        c=max(allow,key=d.get)
        if c=='~':break
        line+=c
        cache,pred=forward(net,c,cache)
    line=unpack(steps,second)
    return line,dict(steps=steps,checksums=CHECK),cache
def launch():
    z=p.plan()
    net=model()
    for i in p.IDS:
        cache=None
        for ix,key in enumerate('ab'):
            rows,screen=p.ledger('local',i,z)
            if len(rows)>ix:
                screen=rows[ix]['screen']
                value=rows[ix]['raw']
                if not ix:cache,_=forward(net,question(screen),cache)
                if not ix:cache,_=forward(net,value,cache)
            else:
                value,log,cache=run(net,screen,cache,ix)
                p.ledger('local',i,z,True,key,value,log)
            if not ix:
                if value=='-' and len(p.read(p.path('local',i,'a-register'))['log']['steps'])==1:
                    d=p.read(p.path('local',i,'a-register'))['log']['steps'][0]
                    if max(legal('',False),key=d.get)=='~':
                        cache,_=forward(net,question(screen)+'-',None)
                cache,_=forward(net,'<|im_end|>\n',cache)
        print(i,'closed',flush=True)
