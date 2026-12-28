"""One-way mailboxes. Only the operator runs this simulator, one local JSON reply per agent."""
import argparse,time,sys,os
from pathlib import Path
from .life18 import *
from .sol17 import save

def put(path,data):
    if path.exists():
        if load(path)!=data:raise ValueError(path.name)
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.partial')
    save(tmp,data)
    os.replace(tmp,path)

def wait_for(paths,cycle,timeout):
    until=time.monotonic()+timeout
    waiting=set(PEOPLE)
    result=[None]*4
    while waiting:
        for i in list(waiting):
            path=paths[i]
            if not path.exists():continue
            try:
                a=load(path)
                validate18(a,i,cycle)
            except (ValueError,TypeError) as e:
                if not path.with_suffix('.error').exists():path.with_suffix('.error').write_text(str(e),encoding='utf-8')
                continue
            result[i]=a;waiting.remove(i)
        if waiting and time.monotonic()>=until:raise ValueError(str([paths[i].name for i in waiting]))
        if waiting:time.sleep(.4)
    return result

def run(folder,timeout):
    w=Life()
    for c in range(5,11):
        for i in PEOPLE:put(folder/f'{i+1}/q{c}.json',w.packet(i))
        output=OUT/f'cycle-{c}.json'
        answers=load(output) if output.exists() else wait_for([folder/f'{i+1}/a{c}.json' for i in PEOPLE],c,timeout)
        w.advance(answers)
        put(output,answers)
        print(c,w.w.stock,[a['act'] for a in answers],w.w.tot,flush=True)
    matrix={}
    # Opaque labels. No condition names or sibling answers in the probes.
    from random import Random
    ids=list(range(101,121));Random(647).shuffle(ids)
    for i in PEOPLE:
        for mode in 'SRTDZ':
            n=str(ids.pop())
            matrix[n]=[i,mode]
            put(folder/f'p{n}.json',w.packet(i,mode))
    put(OUT/'index.json',matrix)
    print(matrix,flush=True)
    print('intent',w.intent,flush=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('folder',type=Path)
    cli.add_argument('--timeout',type=int,default=300)
    args=cli.parse_args()
    run(args.folder,args.timeout)
