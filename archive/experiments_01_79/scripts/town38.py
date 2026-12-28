"""One local role, one irreversible action per call."""
from nous.trust38 import OUT, get, save, need, plan, replay, screen, record, time_ns, path
import sys
sys.stdout.reconfigure(encoding='utf-8')
p=plan()
k=sys.argv[1]
r=p['rows'][k]
if r['t']!='A':need((OUT/'handoff.json').exists(),'Pending history')
ev=replay(p,k)
if len(sys.argv)>2 and screen(p,r,ev)!='DONE':
    try:
        v=record(p,r,ev,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(path(k,len(ev)+1),dict(at=time_ns(),**v))
        ev.append(v)
    except ValueError as exc:
        print(str(exc)+' Ход не потрачен.')
print(screen(p,r,ev))
