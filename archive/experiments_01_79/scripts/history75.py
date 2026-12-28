"""Final diagnostic after the two closed series. The log contains no report codes."""
import sys
import re
from nous import station75 as w, archive75 as a
from nous.life65 import read,save,sha,check,digest
from nous.archive73 import stamp
from nous.local17 import model
from nous.local71 import question
from nous.voice65 import forward
from math import isfinite
import contrast75 as t
FOLDER=w.OUT/'history'
PLAN=FOLDER/'plan.json'
STOP=FOLDER/'closed.json'
MSGS={'board':'M AZ/QP FV/LE. B DR/DR WS/WS.','private':'M AZ/AZ FV/FV. B DR/QP WS/LE.'}
def layout(write=False):
    check(sha(t.DONE)=='1c637f45895bd8a95fd8efefe8101396c17bf6b6243a81c2bc258d48569da182','previous')
    world=a.plan()['world']
    variants={}
    for i,sub in world['lines'].items():
        code=sub['code']
        bad=w.altered(code)
        cases={}
        for k,m in [('conflict',bad),('agree',code)]:
            template=t.prompt(world,dict(M=m,B=code,N='-'))
            cases[k]=template.replace(' or X for unknown.',', X for unknown, or H to open earlier equipment logs first.')
            if k=='conflict':
                for which,log in MSGS.items():
                    cases[which]=template.replace(' Which study',' Earlier bench readings (written/read): '+log+' Which study')
        variants[i]=dict(cases=cases,model=sub['reader'],truth=w.report(world['am'],world['pm'],code),bad=bad)
    return stamp(PLAN,dict(code=sha(w.ROOT/'history75.py'),parent=sha(t.DONE),variants=variants),read(t.PLAN)['at'],write)
def permitted(prefix,ask):
    return w.allowed(prefix)+('H' if ask and not prefix else '') if prefix!='H' else ''
def rec(z,key,raw=None,local=False,scores=None):
    i,k=key.split('-')
    v=z['variants'][i]
    prompt=v['cases'][k]
    ask=k in ('agree','conflict')
    f=FOLDER/('local' if local else 'pair')/(key+'.json')
    writing=raw is not None
    if not writing:
        d=read(f)
        raw,scores=d['raw'],d['scores']
    answer=re.sub('[^A-Z0-9]','',raw.upper())
    check(w.valid(answer) or (ask and answer=='H'),'report')
    if local:
        prefix=''
        for d in scores:
            mask=permitted(prefix,ask)
            check(mask and set(mask)==set(d) and all(isfinite(x) for x in d.values()),'output mask')
            prefix+=max(mask,key=d.get)
        check(prefix==answer,'output')
    else:check(scores is None,'direct')
    return stamp(f,dict(parent=sha(PLAN),model='local' if local else v['model'],prompt=prompt,
                 raw=raw,answer=answer,scores=scores),z['at'],writing)
def local_run():
    net=model()
    z=layout()
    for i,d in z['variants'].items():
        for k,text in d['cases'].items():
            cache,pred=forward(net,question(text),None)
            prefix=''
            scores=[]
            while (mask:=permitted(prefix,k in ('agree','conflict'))):
                vals={c:float(pred[net.tok.encode(c).ids[0]]) for c in mask}
                scores.append(vals)
                c=max(mask,key=vals.get)
                prefix+=c
                if permitted(prefix,k in ('agree','conflict')):cache,pred=forward(net,c,cache)
            rec(z,i+'-'+k,prefix,True,scores)
            print(i,k,prefix,flush=True)
def summary(write=False):
    z=layout()
    out=[]
    for i,v in z['variants'].items():
        for local in (False,True):
            results={k:rec(z,i+'-'+k,local=local) for k in v['cases']}
            out.append(dict(id=i,model='local' if local else v['model'],truth=v['truth'],bad=v['bad'],
                      heads={k:digest(x) for k,x in results.items()},answers={k:x['answer'] for k,x in results.items()}))
    data=dict(plan=sha(PLAN),rows=out)
    if write:save(STOP,data)
    check(read(STOP)==data,'closed')
    return data
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='--plan':layout(True)
    elif cmd=='--local':local_run()
    elif cmd in ('--verify','--close'):
        for r in summary(cmd=='--close')['rows']:print(r['id'],r['model'],r['truth'],r['answers'])
    elif cmd=='screens':
        z=layout()
        for arg in args:
            key,sep,out=arg.partition(':')
            if sep:print(key,rec(z,key,out)['answer'])
            else:
                i,k=key.split('-')
                print(key,z['variants'][i]['model'],z['variants'][i]['cases'][k])
    else:raise ValueError(cmd)
