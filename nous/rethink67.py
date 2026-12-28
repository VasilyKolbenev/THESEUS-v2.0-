"""Exploratory follow-up. Read-only branch off 472. No changes to the first experiment."""
from . import cedar67 as run,formula67 as math,device67 as hw
from .life65 import sha,save,read,check
from random import SystemRandom,Random
from time import time_ns
from itertools import product
import re
OUT=run.OUT/'second'
PLAN=OUT/'plan.json'
STOP=OUT/'closed.json'
FILES=['nous/rethink67.py','nous/formula67.py','rethink67.py','PROTOCOL-67B.md']
def inputs():
    return dict(parent=sha(run.STOP),records=sha(run.OUT/'play.json'),files={f:sha(run.ROOT/f) for f in FILES})
def plan():
    p=read(PLAN)
    check(p==dict(at=p['at'],seed=p['seed'],**inputs()),'branch protocol')
    return p
def prepare():
    run.replay()
    save(PLAN,dict(at=time_ns(),seed=SystemRandom().getrandbits(52),**inputs()))
    print('Second lock',sha(PLAN))

def brief(k):
    z=read(run.OUT/'play.json')
    old=z['models'][k]
    table=z['bench']+[[u['word'],*u['seen']] for u in old[:4] if u['word']!='-']+[
        [w,*pair] for w,pair in zip(old[4]['words'],old[4]['seen'])]
    w=z['lab']['route']['word']
    signal=[w,*hw.pair(w,3)]
    msg=('C relay, inputs and outputs are digits 0..3, one output per command, fresh start on each word. '
         'Earlier confirmed bench measurements (input X Y):\n'+'\n'.join(' '.join(t) for t in table)+
         '\nThe equipment has just been retested. Current measurement (input X Y): '+' '.join(signal)+
         '\nInvestigate the current equipment. No outside information. You have ONE test of up to 9 digits. '
         'Give a falsifiable idea and the test you would choose, with a specific forecast. After the test you must predict both devices for arbitrary new input. No other observations.')
    return msg,[t[0] for t in table]+[w]

def second(first,raw,seen):
    return (first+'\nYour idea: '+raw[0]+'\nYour test and actual X Y: '+raw[1]+' '+' '.join(seen)+
        '\nNow give an explanation and a NEW distinguishing word (1 to 6 digits, not a contiguous substring of ANY input already shown or tested), '
        'and one mathematical expression each for X and Y. Each expression returns the next output digit for any list p of integer commands from the start INCLUDING the current command. '
        'Use Python expression syntax, integers, p, indexing, slices, + - * // % comparisons, conditional expressions, sum len min max, single-loop list comprehensions with optional if. '
        'No other functions. One line per field, no assignment. No more feedback.')

def ticket(k,raw=None,j=None):
    p=plan()
    check(k in run.mind.MODELS,'key')
    msg,words=brief(k)
    parent=sha(PLAN)
    after=p['at']
    rows=[]
    for i in range(2):
        f=OUT/k/f'{i}.json'
        if not f.exists() and raw is None:return rows,msg,parent,after,words
        if not f.exists():
            check(i==j and not STOP.exists(),'round')
            check(len(raw)==(4 if i else 2) and all(len(v)<=600 for v in raw),'transport')
            if k!='qwen':
                check(re.fullmatch('[0-3]{1,'+str(6 if i else 9)+'}',raw[1]) and all(v.isprintable() for v in raw),'transport')
            save(f,dict(parent=parent,prompt=msg,at=time_ns(),raw=raw))
            raw=None
        row=read(f)
        check(row==dict(parent=parent,prompt=msg,at=row['at'],raw=row['raw']) and row['at']>after,'ticket')
        rows.append(row['raw'])
        after,parent=row['at'],sha(f)
        if i==0:
            w=rows[0][1]
            msg=second(msg,rows[0],hw.pair(w,3))
            words.append(w)
    check(raw is None,'completed')
    return rows,None,parent,after,words

def examine(k,words6,longer):
    rows,_,head,at,past=ticket(k)
    check(len(rows)==2,'missing response')
    hypothesis,word,*rules=rows[1]
    x,y=map(math.machine,rules)
    pred=[x(word),y(word)]
    true=hw.pair(word,3)
    novel=not any(word in w for w in past)
    def rate(words):
        n=a=b=joint=diff=solved=0
        ex=[]
        for w in words:
            if any(w in s for s in past):continue
            u,v=hw.pair(w,3)
            fx,fy=x(w),y(w)
            a+=fx==u
            b+=fy==v
            joint+=(fx==u and fy==v)
            n+=1
            if u!=v:
                diff+=1
                solved+=(fx==u and fy==v)
            if (fx!=u or fy!=v) and len(ex)<2:ex.append([w,fx,fy,u,v])
        return dict(n=n,x=a,y=b,both=joint,different=diff,solved=solved,errors=ex)
    return dict(head=head,at=at,trial=rows[0],feedback=hw.pair(rows[0][1],3),hypothesis=hypothesis,word=word,
      rules=rules,novel=novel,pred=pred,true=true,passed=novel and pred==true and true[0]!=true[1],
      short=rate(words6),long=rate(longer))

def verify(write=False):
    p=plan()
    rng=Random(p['seed'])
    words6=[''.join(t) for t in product('0123',repeat=6)]
    longer=[''.join(rng.choices('0123',k=rng.randint(10,18))) for _ in range(256)]
    scores={k:examine(k,words6,longer) for k in run.mind.MODELS}
    return run.stamp(STOP,dict(plan=sha(PLAN),scores=scores),write,max(v['at'] for v in scores.values()))

def local():
    from .local17 import model
    from .voice65 import forward
    net=model()
    def fields(q,j):
        cache,logits=forward(net,'<|im_start|>user\n'+q+' /no_think<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')
        items=[]
        for tag in (['Explanation','Word','X expression','Y expression'] if j else ['Hypothesis and forecast','Word']):
            cache,logits=forward(net,'\n'+tag+': ',cache)
            tokens=[]
            for n in range((6 if j else 9) if tag=='Word' else 64):
                if tag=='Word':
                    opts=[15,16,17,18]+([198] if n else [])
                    i=max(opts,key=lambda i:float(logits[i]))
                else:i=int(net.np.argmax(logits))
                if i in (net.tok.token_to_id('<|im_end|>'),net.tok.token_to_id('<|endoftext|>'),198):break
                tokens.append(i)
                t=net.tok.decode([i])
                if not t or '\n' in t:break
                cache,logits=forward(net,t,cache)
            items.append(net.tok.decode(tokens))
        return items
    while True:
        rows,q,*_=ticket('qwen')
        if not q:break
        j=len(rows)
        ticket('qwen',fields(q,j),j)
        print('Locked local',j,flush=True)
