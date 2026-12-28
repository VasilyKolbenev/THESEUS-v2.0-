from nous import rethink67 as b
import sys
cmd,*a=sys.argv[1:]
if cmd=='--plan':b.prepare()
elif cmd=='--qwen':b.local()
elif cmd in ('--verify','--close'):
    for k,v in b.verify(cmd=='--close')['scores'].items():print(k,v)
elif cmd in ('read','submit'):
    r,q,*_=b.ticket(a[0],a[2:] if cmd=='submit' else None,int(a[1]) if cmd=='submit' else None)
    if q is None:print('Locked.')
    else:print(q,'\nNEXT',len(r))
