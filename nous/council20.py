"""Persist one decision set before simulation, one checkpoint per quarter. Restart is idempotent."""
import os,sys,time,json
from .govern20 import *
from .referee19 import put

def submit(root,group,s,blind=False,limit=1200):
    y=s['tick']//4+1
    waiting=set(PEOPLE);orders=[None]*4
    for i in PEOPLE:
        folder=root/(group+str(i+1))
        put(folder/f'q{y}.json',dict(rules=RULES,state=packet(s,i,blind)))
    print('open',group,y,flush=True)
    until=time.monotonic()+limit
    while waiting:
        for i in sorted(waiting):
            path=root/(group+str(i+1))/f'a{y}.json'
            if not path.exists():continue
            a=load(path)
            validate(a,packet(s,i,blind))
            orders[i]=a;waiting.remove(i)
        if time.monotonic()>until:raise TimeoutError(str(waiting))
        if waiting:time.sleep(.45)
    return orders

def run(root,years=8):
    s=born();put(OUT/'initial.json',s)
    for y in range(1,years+1):
        path=OUT/f'y{y}.json'
        if y==5:
            for i in PEOPLE:
                put(root/('x'+str(i+1))/'q5.json',dict(rules=RULES,state=packet(s,i,True)))
        group='a' if y<=4 else 'b'
        actions=load(path) if path.exists() else submit(root,group,s)
        for i,a in enumerate(actions):validate(a,packet(s,i))
        put(path,actions)
        begin(s,actions)
        for q in range(4):
            frame=step(s)
            put(OUT/'frames'/f"{s['tick']:03}.json",frame)
            file=OUT/'state'/f"{s['tick']:03}.json"
            put(file,s)
            # Next season always executes from the durable checkpoint.
            s=load(file)
        print('closed',y,[a['build'] for a in actions],flush=True)

def alternative(root):
    s=load(OUT/'state'/'016.json')
    a=submit(root,'x',s,True)
    put(OUT/'blind5.json',a)

if __name__=='__main__':
    root=Path(sys.argv[1])
    if len(sys.argv)>2 and sys.argv[2]=='blind':alternative(root)
    else:run(root,int(sys.argv[2]) if len(sys.argv)>2 else 8)
