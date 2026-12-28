import sys,time
from nous.silence27 import PLAN,OUT,save,read,bio,start,step,replay,fingerprints
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
m=read(PLAN)
if m['files']!=fingerprints():raise SystemExit('Inputs changed')
n,arm,_=m['sessions'][code]
v=bio(n)
path=OUT/'raw'/code
if len(sys.argv)==2 and not (path/'open.json').exists():
    save(path/'open.json',dict(at=time.time_ns(),screen=start(v,arm)))
log=replay(m,code)
if len(sys.argv)>2:
    try:
        ev=step(v,arm,log,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
    except ValueError as err:
        print(err)
        sys.exit(0)
    save(path/(str(ev['k'])+'.json'),dict(at=time.time_ns(),**ev))
    log.append(ev)
print(log[-1]['response'] if log else start(v,arm))
