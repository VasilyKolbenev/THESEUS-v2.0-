from nous.cross38 import frozen, plan, read, screen, record, save, file, time_ns
import sys
sys.stdout.reconfigure(encoding='utf-8')
p=plan()
cfg=frozen()
k=sys.argv[1]
r=cfg['rows'][k]
ev=read(p,cfg,k)
if len(sys.argv)>2 and screen(p,r,ev)!='DONE':
    try:
        v=record(p,r,ev,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(file(k,len(ev)+1),dict(at=time_ns(),**v))
        ev.append(v)
    except ValueError as exc:
        print(str(exc)+' Ход не потрачен.')
print(screen(p,r,ev))
