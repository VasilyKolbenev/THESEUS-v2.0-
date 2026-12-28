"""Local 0.6B CPU decoder. Free hypothesis text and digit-only fields, no solution list."""
from .voice65 import forward

def generate(net,text,exam):
    np=net.np
    head=('<|im_start|>system\nYou operate a relay. Keep replies short.<|im_end|>\n<|im_start|>user\n'+text+
            ' /no_think<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')
    cache,logits=forward(net,head)
    def advance(i):
        nonlocal cache,logits
        n,kv=cache
        inp=dict(input_ids=np.array([[i]],np.int64),attention_mask=np.ones((1,n+1),np.int64),
            position_ids=np.array([[n]],np.int64),**dict(zip(net.names,kv)))
        pred,*kv=net.net.run(None,inp)
        cache=n+1,kv
        logits=pred[0,-1].copy()
    def append(s):
        nonlocal cache,logits
        cache,logits=forward(net,s,cache)
    ids={c:net.tok.encode(c).ids[0] for c in '0123-\n'}
    assert all([i]==net.tok.encode(c).ids for c,i in ids.items())
    def digits(label,n=None):
        append(label)
        part=''
        for j in range(n or 6):
            choices='0123'+('' if n else ('-' if not j else '\n'))
            c=max(choices,key=lambda c:float(logits[ids[c]]))
            if c=='\n':break
            advance(ids[c])
            part+=c
            if c=='-':break
        return part
    def preds(word):
        return [digits('\nX: ',len(word)),digits('\nY: ',len(word))] if word!='-' else ['-','-']
    if exam:
        out=[]
        for w in exam:
            append('Input: '+w)
            out+=preds(w)
            append('\n')
        return out
    append('Hypothesis: ')
    tokens=[]
    for j in range(50):
        i=int(np.argmax(logits))
        if i in (net.tok.token_to_id('<|im_end|>'),net.tok.token_to_id('<|endoftext|>')):break
        tokens.append(i)
        if '\n' in net.tok.decode(tokens):break
        advance(i)
    raw=net.tok.decode(tokens)
    w=digits('\nCommand (1-6 digits): ')
    return [raw,w,*preds(w)]
