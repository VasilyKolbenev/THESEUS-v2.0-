"""Disk mailboxes for one season per decision. Never call models when replaying."""
import time,os,json,sys
from pathlib import Path
from .social19 import *

def put(file,data):
    if file.exists():
        if load(file)!=data:raise ValueError('conflict '+str(file))
        return
    file.parent.mkdir(parents=True,exist_ok=True)
    tmp=file.with_suffix('.partial')
    tmp.write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    os.replace(tmp,file)

def ask(root,packets,n,timeout=600):
    for ident,p in packets.items():put(root/ident/f'q{n}.json',p)
    limit=time.monotonic()+timeout
    waiting=set(packets)
    result={}
    while waiting:
        for ident in list(waiting):
            path=root/ident/f'a{n}.json'
            if not path.exists():continue
            try:
                a=load(path)
                check(a,n)
            except (TypeError,ValueError) as e:
                path.with_suffix('.error').write_text(str(e),encoding='utf-8')
                continue
            result[ident]=a;waiting.remove(ident)
        if time.monotonic()>limit:raise TimeoutError(waiting)
        if waiting:time.sleep(.4)
    return result

IDS=['a','b','c','d']
TAGS={'Z':'u','P':'v','F':'w','Q':'x'}
def pre():
    world=Towns()
    for n in range(1,13):world.advance(load(OUT/f's{n}.json'))
    return world

def run(root):
    world=Towns()
    for n in range(1,17):
        path=OUT/f's{n}.json'
        ids=IDS if n<=12 else ['a','b','u','d']
        if n==13:
            world=world.branch('Z')
        if not path.exists():
            ans=ask(root,{k:world.packet(i) for i,k in enumerate(ids)},n)
            put(path,[ans[k] for k in ids])
        world.advance(load(path))
        print(n,[a['act'] for a in load(path)],'projects',len(world.done),flush=True)
        if n==12:put(OUT/'snapshot.json',dict(towns=world.t,notes=world.m,contact=world.p))
    print('Main world finished',flush=True)
    parent=pre()
    shadow={k:parent.branch(k) for k in 'PFQ'}
    for n in range(13,17):
        packets={TAGS[k]:w.packet(TARGET) for k,w in shadow.items()}
        answers=ask(root,packets,n)
        for k,w in shadow.items():
            a=answers[TAGS[k]]
            put(OUT/f'{k}{n}.json',a)
            orders=load(OUT/f's{n}.json')
            orders[TARGET]=a
            w.advance(orders)
        print('controls',n,flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))
