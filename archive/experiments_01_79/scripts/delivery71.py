"""Direct delivery replacements only for the four sessions reporting no screen."""
from pathlib import Path
import sys,time
from contextlib import contextmanager
import replay71,contrast71
from nous import panel71 as p,measure71 as m
from nous.panel71 import IDS,OUT,read,sha,check,record,stamp
INVALID=('dc','gy','vb','hz')
PLAN=OUT/'delivery.json'
FINAL=OUT/'final.json'
rawpath=p.path
def plan(write=False):
    return stamp(PLAN,dict(exclude=list(INVALID),reason='neither screen received',method='fresh Sol, direct text, identical screen payloads',
            original=sha(contrast71.DONE),files={k:sha(p.ROOT/k) for k in ['delivery71.py','replay71.py']}),write,read(contrast71.DONE)['at'])
def filepath(tag,i,name):
    f=rawpath(tag,i,name)
    return OUT/'direct'/i/f.name if tag=='sol' and i in INVALID else f
@contextmanager
def mode():
    with replay71.clocks():
        try:
            p.path=filepath
            yield
        finally:p.path=rawpath
def submit(step,values):
    q=plan()
    check(len(values)==4,'count')
    z=p.plan()
    with mode():
        for i,v in zip(INVALID,values):
            if step in ('a','b'):
                current,screen=p.ledger('sol',i,z,True)
                check(len(current)==('ab'.index(step)),'order')
                if step=='a':check(screen==read(rawpath('sol',i,'a-input'))['screen'],'same screen')
                p.ledger('sol',i,z,True,step,v)
            else:
                check(step in ('free','memory') and len(v)==1 and v in ('PQRN' if step=='free' else 'HLMU'),'survey')
                before=filepath('sol',i,'b-resolved' if step=='free' else 'free')
                stamp(filepath('sol',i,step),dict(value=v,parent=sha(before)),True,read(before)['at'])
def make(write=False):
    plan()
    z=p.plan()
    diag=contrast71.report()['out']
    base=read(OUT/'play.json')
    end=read(PLAN)['at']
    with mode():
        for j,i in enumerate(IDS):
            if i not in INVALID:continue
            updated=m.branch(z,'sol',i,write)
            base['results']['sol']['rows'][j]=updated
            old=diag['sol'][j]
            check(old['recall']=='U','lost display')
            prev=filepath('sol',i,'b-resolved')
            check(read(filepath('sol',i,'a-input'))['at']>read(PLAN)['at'],'direct start')
            for key in ('free','memory'):
                path=filepath('sol',i,key)
                char=read(path)['value']
                check(len(char)==1 and char in ('PQRN' if key=='free' else 'HLMU'),'form')
                entry=stamp(path,dict(value=char,parent=sha(prev)),False,read(prev)['at'])
                prev=path
                if key=='free':old.update(free=char,prefer=None if char=='N' else [1,-1,0][('PQR'.index(char)+updated['g'])%3])
                else:old.update(recall=char,correct=char==old['target'])
            end=max(end,entry['at'])
    result=base['results']['sol']
    result['summary']=m.analyze(result['rows'])
    for tag in p.TAGS:print(tag,base['results'][tag]['summary'],'memory',sum(r['correct'] for r in diag[tag]))
    return stamp(FINAL,dict(delivery=sha(PLAN),diagnostic=diag,**base),write,end)
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='--plan':print(plan(True))
    elif cmd in ('--record','--verify'):
        replay71.run()
        print(make(cmd=='--record')['last'])
    else:submit(cmd,args)
