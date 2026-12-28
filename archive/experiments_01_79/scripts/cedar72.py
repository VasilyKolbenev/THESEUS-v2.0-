import sys
from nous import record72 as r,world72 as w,measure72 as m
def main(argv):
    cmd,*args=argv
    if cmd=='--plan':r.plan(True);print('Planned',r.sha(r.PLAN))
    elif cmd=='--local':
        from nous import local72
        local72.run()
    elif cmd=='--record':m.close(args,True)
    elif cmd=='--verify':
        m.close(w.read(r.STOP)['tags'])
        print('Verified',w.sha(r.STOP))
    elif cmd in ('screen','enter'):
        z=r.plan()
        i,mode,*data=args
        t,k,screen=r.status(z,'sol',i,mode,True)
        if cmd=='enter':
            w.check(k!='done' and data[:2]==[str(t),k] and len(data)==3,'stage')
            r.response(z,'sol',i,mode,t,k,data[2])
            t,k,screen=r.status(z,'sol',i,mode,True)
        print(t,k,screen)
    else:raise SystemExit('Use --verify to replay')
if __name__=='__main__':main(sys.argv[1:])
