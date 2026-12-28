"""One observation at a time."""
from nous.agency36 import OUT, LATER, path, plan, replay, screen, record, save, time_ns, need
import sys
sys.stdout.reconfigure(encoding='utf-8')
p=plan()
code=sys.argv[1]
r=p['rows'][code]
if r['t'] in LATER:
    need((OUT/'labels.json').exists(),'Pending first round')
events=replay(p,code)
if len(sys.argv)>2 and screen(p,r,events)!='DONE':
    try:
        v=record(p,r,events,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(path(code,len(events)+1),dict(at=time_ns(),**v))
        events.append(v)
    except ValueError as exc:
        print(str(exc)+' Ход не потрачен.')
print(screen(p,r,events))
