"""CPU-only Qwen3. The next controller never receives model cache, diagnostics or raw lost rows."""
from .local17 import model,CHECK
from .local71 import question
from .voice65 import forward
from . import record72 as r,world72 as w
from math import isfinite
def allowed(key,prefix):
    if key=='decision':return '' if prefix else 'KRJ'
    if key=='forecast':return ('MWTZ','KRZ','')[len(prefix)]
    return '' if prefix=='Z' or len(prefix)==8 else '01' if prefix else '01Z'
def unpack(key,log):
    w.check(log['source']==CHECK,'weights')
    text=''
    for scores in log['steps']:
        menu=allowed(key,text)
        w.check(menu and set(menu)==set(scores) and all(isfinite(x) for x in scores.values()),'output')
        text+=max(menu,key=scores.get)
    w.check(not allowed(key,text),'truncated')
    return text
def respond(net,key,msg,cache=None):
    cache,pred=forward(net,question(msg),cache)
    steps=[]
    text=''
    while (menu:=allowed(key,text)):
        ids={c:net.tok.encode(c).ids for c in menu}
        w.check(all(len(v)==1 for v in ids.values()),'single symbol')
        d={c:float(pred[v[0]]) for c,v in ids.items()}
        c=max(menu,key=d.get)
        text+=c
        steps.append(d)
        if allowed(key,text) or key=='decision':cache,pred=forward(net,c,cache)
    return text,dict(source=CHECK,steps=steps),cache
def run():
    z=r.plan()
    net=model()
    for i in r.IDS['local']:
        for mode in w.MODES:
            cache=None
            while True:
                t,key,msg=r.status(z,'local',i,mode,True)
                if key=='done':break
                if key=='forecast':
                    if cache is None:
                        s=r.panel(z,'local',i,mode,t,False)['text']
                        x=r.response(z,'local',i,mode,t,'decision')['raw']
                        cache,_=forward(net,question(s))
                        cache,_=forward(net,x,cache)
                    cache,_=forward(net,'<|im_end|>\n',cache)
                else:cache=None
                value,log,cache=respond(net,key,msg,cache)
                r.response(z,'local',i,mode,t,key,value,log)
                if key!='decision':cache=None
            print(i,mode,'closed',flush=True)
