"""Only JSON commitments are exchanged. No generated code is run."""
import sys
from nous import cedar67 as run

def loop(k,j=None,args=None):
    rows,q,_,_=run.history(k,args,j)
    if q is None:
        print('Locked. No further action.')
        return
    print(q)
    print('NEXT',len(rows),flush=True)

def local():
    from nous.local17 import model
    from nous.qwen67 import generate
    net=model()
    while True:
        rows,q,_,_=run.history('qwen')
        if not q:break
        j=len(rows)
        raw=generate(net,q,run.plan()['questions'] if j==4 else [])
        run.history('qwen',raw,j)
        print('Locked local',j,flush=True)

if __name__=='__main__':
    cmd,*a=sys.argv[1:]
    if cmd=='--plan':run.install_plan()
    elif cmd=='read':loop(a[0])
    elif cmd=='submit':loop(a[0],int(a[1]),a[2:])
    elif cmd=='--qwen':local()
    elif cmd in ('--verify','--close'):
        d=run.replay(cmd=='--close')
        print(d['summary']['head'],d['summary']['criteria'])
    else:raise SystemExit('read / submit / --qwen / --verify')
