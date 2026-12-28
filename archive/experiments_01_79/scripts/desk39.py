"""One role per participant. Commands only reach the replayable simulation."""
from nous.office39 import plan,screen,replay,record,save,path,time_ns
import sys
sys.stdout.reconfigure(encoding='utf-8')
p=plan()
key=sys.argv[1]
r=p['slots'][key]
ev=replay(p,key)
if len(sys.argv)>2 and screen(p,r,ev)!='DONE':
    try:
        v=record(p,r,ev,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(path(key,len(ev)+1),dict(at=time_ns(),**v))
        ev.append(v)
    except ValueError as exc:
        print(str(exc)+' Ход не потрачен.')
print(screen(p,r,ev))
