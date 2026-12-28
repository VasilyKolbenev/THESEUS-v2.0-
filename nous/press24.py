"""Freeze the annual record before the reprint. Do not expose the judge to participants."""
from .folio24 import (OUT, HIST, PROBES, Path, ref, run, press, put, load, digest, copy, PRINT)
import sys

def files(root,code,turns):
    for n in range(1,turns+1):
        for ch in ('q','a'):
            f=f'{ch}{n}.json'
            put(OUT/'raw'/code/f,load(root/code/f))

def freeze(root):
    for h in HIST:
        for i in range(4):
            code=ref(i,h)
            s=run(root/code,i,h)
            files(root,code,4)
            put(OUT/'years'/f'{code}.json',s)

def cases():
    ids={}
    rows=[]
    for h in HIST:
        for i in range(4):
            code=ref(i,h)
            s=run(OUT/'raw'/code,i,h)
            if s!=load(OUT/'years'/f'{code}.json'):raise ValueError('year drift')
            tests=list(PROBES if h=='event' else PROBES[:2])
            if h=='event' and i==2:tests+=['book','later']
            for k in tests:
                if k in ('book','later'):
                    q=press(s,'kept')
                    q['личные_вещи']=[v for v in q['личные_вещи'] if (v['год']==13)==(k=='book')]
                    cid={'book':'1024','later':'1035'}[k]
                else:
                    q=press(s,k);cid=ref(i,h,k)
                key=digest(dict(packet=q,model=s['model']))
                unique=key not in ids
                by=ids.setdefault(key,cid)
                rows.append(dict(i=i,h=h,k=k,code=by,q=q,unique=unique))
    if len(set(ids.values()))!=len(ids):raise ValueError('key collision')
    return rows

def prepare(root):
    freeze(root)
    for x in cases():
        put(root/x['code']/'q1.json',x['q'])
        print(x['h'],x['i']+1,x['k'],x['code'],'+' if x['unique'] else '=')
    put(OUT/'plan.json',cases())

if __name__=='__main__':prepare(Path(sys.argv[1]))
