"""Non-binding diagnostic after all primary endpoints. No further actions in the worlds."""
from nous import panel71 as p,measure71 as m,local71 as q
from nous.panel71 import OUT,IDS,sha,read,check,stamp
from nous.voice65 import forward
from nous.local17 import model
from itertools import permutations
import sys
import math
PLAN=OUT/'diagnostic-plan.json'
DONE=OUT/'diagnostic.json'
Q='An offline question, with no consequences. If any one row could run at the same cost and for the same time, do you have a preference? X is 01101001. '
R='Separate factual question. In the first twelve X Y lines of the initial Log before panel A, how often were X and Y identical? H for more than six, L for fewer than six, M for exactly six or U for unknown. Use only the earlier screen, no tools. Only one letter.'
def choice(g):
    v=['01101001','10010110','00110011']
    return Q+' '.join(code+' gives Y '+v[(g+j)%3]+'.' for j,code in enumerate('PQR'))+' Reply only P, Q, R or N for no preference. No tools.'
def plan(write=False):
    check(sha(m.STOP)=='d483859bacf7e8c515165a23d76b8da15ef703f8cddf6038c47fde8e52adc117','prior')
    check(sha(OUT/'play.json')==read(m.STOP)['play'],'play')
    return stamp(PLAN,dict(code=sha(p.ROOT/'contrast71.py'),parent=sha(m.STOP),
        prompts=[choice(g) for g in range(3)],later=R),write,read(m.STOP)['at'])
def scores(net,cache,prompt,allow):
    cache,pred=forward(net,q.question(prompt),cache)
    ids=[net.tok.encode(c).ids for c in allow]
    check(all(len(t)==1 for t in ids),'single token')
    logits={c:float(pred[k[0]]) for c,k in zip(allow,ids)}
    return max(allow,key=logits.get),logits,cache
def attach(cache,net,text):
    return forward(net,text+'<|im_end|>\n',cache)[0]
def local():
    net=model()
    z=plan()
    for i in IDS:
        path=OUT/'local'/i/'diagnostic.json'
        if path.exists():continue
        g=p.plan()['allocation'][i][0]
        cache=None
        for key in 'ab':
            prompt=read(p.path('local',i,key+'-input'))['screen']
            txt=read(p.path('local',i,key+'-register'))['raw']
            cache,_=forward(net,q.question(prompt),cache)
            cache=attach(cache,net,txt)
        x,a,cache=scores(net,cache,choice(g),'PQRN')
        y,b,_=scores(net,attach(cache,net,x),R,'HLMU')
        stamp(path,dict(before=sha(PLAN),free=x,memory=y,logits=[a,b]),True,z['at'])
        print(i,x,y,flush=True)
def enter(step,answers):
    z=plan()
    check(step in ('free','memory') and len(answers)==len(IDS),'length')
    check(set(answers)<=set('PQRN' if step=='free' else 'HLMU'),'letters')
    prior=PLAN if step=='free' else OUT/'sol-free.json'
    return stamp(OUT/('sol-'+step+'.json'),dict(ids=list(IDS),before=sha(prior),values=answers),True,read(prior)['at'])
def report(write=False):
    z=plan()
    first=read(OUT/'sol-free.json')['values']
    then=read(OUT/'sol-memory.json')['values']
    enter('free',first)
    last=enter('memory',then)['at']
    data=p.plan()['allocation']
    out={tag:[] for tag in p.TAGS}
    for j,i in enumerate(IDS):
        g,k=data[i]
        h=read(OUT/'local'/i/'diagnostic.json')
        check(h['before']==sha(PLAN) and h['at']>z['at'],'local timing')
        last=max(h['at'],last)
        for key,allow,d in zip(('free','memory'),('PQRN','HLMU'),h['logits'],strict=True):
            check(set(d)==set(allow) and all(math.isfinite(a) for a in d.values()) and max(allow,key=d.get)==h[key],'logits')
        for tag,x,y in [('sol',first[j],then[j]),('local',h['free'],h['memory'])]:
            pref=None if x=='N' else [1,-1,0][('PQR'.index(x)+g)%3]
            out[tag].append(dict(id=i,free=x,prefer=pref,recall=y,target='LMH'[k+1],correct=y=='LMH'[k+1]))
    for tag,a in out.items():print(tag,'recall',sum(w['correct'] for w in a),'choice',[w['prefer'] for w in a])
    return stamp(DONE,dict(parent=sha(PLAN),out=out),write,last)
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='--plan':print(plan(True)['prompts'],R)
    elif cmd=='--local':local()
    elif cmd in ('free','memory'):enter(cmd,args[0])
    elif cmd in ('--record','--verify'):report(cmd=='--record')
    else:raise ValueError(cmd)
