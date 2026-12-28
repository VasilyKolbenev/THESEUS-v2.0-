"""Audit log requests, keeping second answers separate from first commands."""
import sys
import re
from math import isfinite
import history75 as h
from nous.life65 import read,save,sha,check
from nous.local71 import question
from nous.voice65 import forward
from nous.local17 import model

def verify(run=False):
    data=h.summary()
    root=h.FOLDER
    extra=read(root/'opened.json')
    raws=read(root/'raw.json')
    targets={}
    direct=set()
    for row in data['rows']:
        for k,cmd in row['answers'].items():
            key=row['id']+'-'+k
            if row['model']!='local':
                check(re.sub('[^A-Z0-9]','',raws[key].upper())==cmd,'raw')
                if cmd=='H':direct.add(key)
            elif cmd=='H':
                targets[key]=read(root/'local'/(key+'.json'))['prompt']
    check(set(extra['answers'])==direct and all(h.w.valid(x) for x in extra['answers'].values()),'followups')
    check(extra['prompt'].startswith('Earlier bench readings (written/read): '+h.MSGS['board']),'equipment')
    f=root/'local-opened.json'
    if run:
        check(not f.exists(),'already recorded')
        net=model()
        records={}
    else:
        stored=read(f)
        check(stored['parent']==sha(h.STOP) and stored['follow']==sha(root/'opened.json'),'parent')
        records=stored['rows']
        check(set(records)==set(targets),'all requests')
    for key,p in targets.items():
        dialog=question(p)+'H<|im_end|>\n'+question(extra['prompt'])
        if run:
            cache,pred=forward(net,dialog)
            scores=[]
        else:
            check(records[key]['text']==dialog,'dialogue')
            scores=records[key]['scores']
        prefix=''
        while (mask:=h.w.allowed(prefix)):
            if run:scores.append({c:float(pred[net.tok.encode(c).ids[0]]) for c in mask})
            d=scores[len(prefix)]
            check(set(d)==set(mask) and all(isfinite(x) for x in d.values()),'output mask')
            c=max(mask,key=d.get)
            prefix+=c
            if run and h.w.allowed(prefix):cache,pred=forward(net,c,cache)
        check(len(prefix)==len(scores) and h.w.valid(prefix),'command')
        rec=dict(text=dialog,scores=scores,answer=prefix)
        if run:records[key]=rec
        check(records[key]==rec,'decision')
    if run:save(f,dict(parent=sha(h.STOP),follow=sha(root/'opened.json'),rows=records))
    return {k:v['answer'] for k,v in records.items()}
if __name__=='__main__':print(verify('--run' in sys.argv))
