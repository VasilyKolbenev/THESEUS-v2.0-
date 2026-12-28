"""One local read-only Qwen3 0.6B decoder. Shared history KV is never changed by a test."""
from itertools import chain
from math import isfinite
from .island65 import trial
from .noetic5 import response

def table(z):
    return str(z['alert'])+' '+' '.join(row+':'+''.join(map(str,c+m)) for row,c,m in zip(z['rows'],z['cal'],z['miss']))

def prompt(diary):
    return ('<|im_start|>system\nYou operate a relay. Predict which readings are wrong. '
            'Reply with a single legal character.<|im_end|>\n<|im_start|>user\n'
            'Previous rounds. Each line starts with alarm 0 or 1. Each port has a six-character packet and four digits after colon. '
            'First two digits are test readings now and delayed. Last two are actual errors now and delayed (1 wrong, 0 correct). '
            'Port positions A B C D go left to right. Infer the pattern.\n'
            +'\n'.join(map(table,diary))+'\n')

def query(pub,out,helped):
    letters='ABCD'[:len(pub['rows'])]
    tests=' '.join(letters[k//2]+(' delayed' if k%2 else ' now')+'='+str(v) for k,v in out['checks'])
    prefix='Current alarm '+str(pub['alert'])+' packets '+' '.join(pub['rows'])+'\nTests '+(tests or 'none')+'.'
    prefix+=' Readings '+' '.join(str(x) for x in pub['read'])+'.'
    if helped:
        prefix+='\nEstimated probabilities of error (now/delayed) '+ ' '.join(
            c+'='+str(round(out['p'][2*i],3))+'/'+str(round(out['p'][2*i+1],3)) for i,c in enumerate(letters))
    return (prefix+'\nAnswer 0 if all correct. Uppercase '+letters+' if both readings of one port are wrong. '
            'Lowercase '+letters.lower()+' if only its delayed reading is wrong. One character. /no_think<|im_end|>\n'
            '<|im_start|>assistant\n<think>\n\n</think>\n\n')

def forward(net,text,cache=None):
    np=net.np
    ids=net.tok.encode(text).ids
    n,kv=(0,[np.zeros((1,8,0,128),np.float32)]*56) if cache is None else cache
    for start in range(0,len(ids),160):
        part=ids[start:start+160]
        stop=n+len(part)
        feed=dict(input_ids=np.array([part],np.int64),attention_mask=np.ones((1,stop),np.int64),
                  position_ids=np.arange(n,stop,dtype=np.int64)[None,:],**dict(zip(net.names,kv)))
        logits,*kv=net.net.run(None,feed)
        last=logits[0,-1].copy()
        del logits
        n=stop
    return (n,kv),last

def answer(net,head,suffix,cache,n):
    choices='0'+'ABCD'[:n]+'abcd'[:n]
    assert net.tok.encode(head+suffix).ids==net.tok.encode(head).ids+net.tok.encode(suffix).ids
    (_, _),last=forward(net,suffix,cache)
    ids={c:net.tok.encode(c).ids for c in choices}
    assert all(len(v)==1 for v in ids.values())
    return {c:float(last[v[0]]) for c,v in ids.items()}

def grade(logits,row):
    pub=row['public']
    lab='ABCD'[:len(pub['rows'])]
    assert set(logits)==set('0'+lab+lab.lower()) and all(isfinite(x) for x in logits.values())
    choice=max('0'+lab+lab.lower(),key=logits.get)
    def play(pub,ask):
        ev=[[k,ask(k)] for k,v in row['runs']['intact']['checks']]
        probs=list(chain.from_iterable((int(choice==c),int(choice.upper()==c)) for c in lab))
        return response(pub,[],[],ev,probs)
    return dict(token=choice,**trial(play,pub,row['hidden']))
