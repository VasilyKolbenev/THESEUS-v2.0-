from nous import panel71 as p
import sys
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='--plan':p.begin()
    elif cmd=='--local':
        from nous.local71 import launch
        launch()
    elif cmd in ('read','set'):
        i=args[0]
        if cmd=='read':rows,screen=p.ledger('sol',i,p.plan())
        else:
            p.check(args[1] in ('a','b'),'channel')
            rows,screen=p.ledger('sol',i,p.plan(),True,args[1],args[2])
        print(screen if screen else 'Closed')
    elif cmd in ('--record','--verify'):
        from nous.measure71 import close
        close(cmd=='--record')
    else:raise ValueError(cmd)
