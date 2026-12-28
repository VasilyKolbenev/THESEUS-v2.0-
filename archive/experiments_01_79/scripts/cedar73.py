"""Terminal and audit CLI. No model is downloaded and no evidence is overwritten."""
import sys
from nous import station73 as w, archive73 as a,measure73 as m
def main(argv):
    cmd,*args=argv
    if cmd=='--plan':
        a.plan(True)
        print(a.sha(a.PLAN))
    elif cmd=='--local':a.local()
    elif cmd in ('--close','--verify'):
        data=m.close(cmd=='--close')
        print(data['summary'],a.sha(a.STOP))
    elif cmd=='--show':
        z=a.plan()
        for i in args[1:]:
            a.check(i.startswith('s'),'Sol only')
            print(i,args[0],a.spec(z,i,args[0])[0])
    elif cmd=='--reply':
        z=a.plan()
        for s in args:
            i,stage,value=s.split(':')
            a.check(i.startswith('s'),'Sol only')
            x=a.take(z,i,stage,value)
            print(i,stage,x['answer'])
    else:raise ValueError(cmd)
if __name__=='__main__':main(sys.argv[1:])
