from nous.letters37 import plan, frozen, scenario, read, screen, record, file, save, time_ns
import sys
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
cfg=frozen()
q,role=scenario(plan(),cfg['rows'][code])
ev=read(q,role,code,cfg['at'])
if len(sys.argv)>2 and screen(q,role,ev)!='DONE':
    try:
        v=record(q,role,ev,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(file(code,len(ev)+1),dict(at=time_ns(),**v))
        ev.append(v)
    except ValueError as exc:
        print(str(exc)+' Ход не потрачен.')
print(screen(q,role,ev))
