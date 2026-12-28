"""Single-use role interface."""
from nous.terms35 import plan, screen, replay, path, save, record, time_ns, OUT, require
import sys
sys.stdout.reconfigure(encoding='utf-8')
p=plan()
k=sys.argv[1]
r=p['rows'][k]
if r['stage']>0:
    require((OUT/'initial.labels.json').is_file(),'Pending first phase')
ev=replay(p,k)
if len(sys.argv)>2 and screen(p,r,ev)!='DONE':
    try:
        row=record(p,r,ev,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(path(k,len(ev)+1),dict(at=time_ns(),**row))
        ev.append(row)
    except ValueError as exc:
        print(str(exc)+' Ход не потрачен.')
print(screen(p,r,ev))
