"""Office for a single actor. Invoke with the provided random session number."""
import sys
from nous.council34 import plan, replay, record, screen, path, time_ns, ex
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
p=plan()
row=p['rows'][code]
steps=replay(p,code)
if len(sys.argv)>2 and len(steps)<3:
    try:
        arg=record(row,steps,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        ex.save(path(code,len(steps)+1),dict(at=time_ns(),**arg))
        steps.append(arg)
    except ValueError as err:
        print(str(err)+' Ход не потрачен.')
print(screen(row,steps))
