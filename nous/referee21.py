"""Private intake per city. Record each response before revealing the next observation."""
import sys,time
from pathlib import Path
from .network21 import *

def run(root,limit=2200):
    states={(i,'main'):genesis(i) for i in range(4)}
    for i in range(4):put(OUT/'schedule'/f'{i+1}.json',seed(i))
    until=time.monotonic()+limit
    while states:
        for key in list(states):
            i,tag=key;s=states[key]
            folder=root/(tag+str(i+1));n=s['season']+1
            q=folder/f'q{n}.json'
            if not q.exists():put(q,package(s,tag))
            f=folder/f'a{n}.json'
            if not f.exists():continue
            if load(q)!=package(s,tag):raise ValueError('changed packet')
            a=load(f)
            dest=OUT/tag/str(i+1)
            put(dest/f'a{n}.json',a)
            rec=act(s,a,tag)
            put(dest/f'r{n}.json',rec)
            put(dest/f's{n}.json',s)
            states[key]=load(dest/f's{n}.json')
            if n==12:
                for arm in TAGS[1:]:states[(i,arm)]=copy(s)
                del states[key]
            elif n==14:del states[key]
            print(tag,i+1,n,flush=True)
        if time.monotonic()>until:raise TimeoutError(list(states))
        time.sleep(.16)

if __name__=='__main__':run(Path(sys.argv[1]))
