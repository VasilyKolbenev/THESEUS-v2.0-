from nous.port40 import plan,replay,file,record,save,screen,time_ns
import sys
sys.stdout.reconfigure(encoding='utf-8')
p=plan()
k=sys.argv[1]
r=p['rows'][k]
ev=replay(p,k)
if len(sys.argv)>2 and screen(p,r,ev)!='DONE':
    try:
        v=record(p,r,ev,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(file(k,len(ev)+1),dict(at=time_ns(),**v))
        ev.append(v)
    except ValueError as exc:
        print(str(exc)+' Команда не принята.')
print(screen(p,r,ev))
