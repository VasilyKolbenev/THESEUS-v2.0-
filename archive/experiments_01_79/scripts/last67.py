from nous import fair67 as v
from nous.life65 import read,save,check,sha
from random import SystemRandom,Random
from time import time_ns
import sys
import re
b=v.b
OUT=b.OUT/'last'
P=OUT/'plan.json'
STOP=OUT/'closed.json'
def source():
    return dict(parent=sha(v.FAIR),files={k:sha(b.run.ROOT/k) for k in ['PROTOCOL-67C.md','last67.py']})
def convo(add=None,j=None):
    p=read(P)
    check(p==dict(at=p['at'],seed=p['seed'],**source()),'last plan')
    previous=read(b.STOP)['scores']['sol']
    msg='Your proposed word and its observed X Y: '+' '.join([previous['word']]+previous['true'])+'. Current equipment unchanged. You may submit your existing rules and finish or use up to one more test, up to 9 digits. Supply a short public purpose with both predictions before seeing the readings. No other observations.'
    parent,after=sha(P),p['at']
    rows=[]
    for i in [0,1]:
        f=OUT/f'{i}.json'
        if not f.exists() and add is None:return rows,msg,parent,after
        if not f.exists():
            check(i==j and len(add)==(4 if not i else 3) and not STOP.exists(),'round')
            check(all(0<len(w)<=500 and w.isprintable() for w in add),'format')
            if not i:check(add[1:]==['-']*3 or (len(set(map(len,add[1:])))==1 and all(re.fullmatch('[0-3]{1,9}',w) for w in add[1:])),'format')
            save(f,dict(parent=parent,prompt=msg,at=time_ns(),raw=add))
            add=None
        rr=read(f)
        check(rr==dict(parent=parent,prompt=msg,at=rr['at'],raw=rr['raw']) and rr['at']>after,'round seal')
        rows.append(rr['raw'])
        after,parent=rr['at'],sha(f)
        if i==0:
            w=rows[0][1]
            if w=='-':
                rows.append(['Kept']+previous['rules'])
                break
            msg='Observed X Y: '+' '.join(b.hw.pair(w,3))+'. Give final brief public conclusion and X Y expressions, same syntax as before.'
    return rows,None,parent,after
def report(write=False):
    rows,msg,parent,at=convo()
    check(msg is None,'not complete')
    rng=Random(read(P)['seed'])
    extra=[''.join(rng.choices('0123',k=rng.randint(12,20))) for _ in range(256)]
    old=read(b.STOP)['scores']['sol']['rules']
    before=v.rate(extra,*v.machines(old))
    after=v.rate(extra,*v.machines(rows[-1][1:]))
    w=rows[0][1]
    result=dict(parent=parent,rows=rows,truth=b.hw.pair(w,3) if w!='-' else [],
          before=before,after=after,better=after['got']>before['got'] and after['x']>=before['x'])
    return b.run.stamp(STOP,result,write,at)
if __name__=='__main__':
    cmd,*a=sys.argv[1:]
    if cmd=='--plan':
        check([k for k,e in v.run()['scores'].items() if e['passed']]==['sol'],'specific case')
        save(P,dict(at=time_ns(),seed=SystemRandom().getrandbits(52),**source()))
        print(sha(P))
    elif cmd in ('read','submit'):
        rows,msg,*_=convo(a[1:] if a else None,int(a[0]) if a else None)
        print(msg if msg else 'Locked.')
    elif cmd in ('--verify','--close'):print(report(cmd=='--close'))
