from nous.transfer35 import sys, plan, replay, screen, record, time_ns, save, path
sys.stdout.reconfigure(encoding='utf-8')
p=plan()
k=sys.argv[1]
r=p['rows'][k]
ev=replay(p,k)
if len(sys.argv)>2 and len(ev)<2:
    try:
        row=record(r,len(ev),sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(path(k,len(ev)+1),dict(at=time_ns(),**row))
        ev.append(row)
    except ValueError as exc:
        print(str(exc)+' Ход не потрачен.')
print(screen(r,len(ev)))
