"""Submit one compact game action. No outcomes are available during play."""
import sys,json,time
from nous.echo25 import read,save,screen,branch,validate,PHASES,OUT,digest
sys.stdout.reconfigure(encoding='utf-8')
m=read(OUT/'design.json')
[(i,r)]=[(int(j),r) for j,d in m['ids'].items() for r,num in d.items() if num==sys.argv[1]]
path=branch(m,i,r)
def now():
    return next((k for k in PHASES[r] if not (path/(k+'.json')).exists()),None)
if len(sys.argv)>2:
    phase=now()
    key=sys.argv[2]
    if not phase or key!=phase:
        raise SystemExit('Check current screen without arguments')
    a=sys.argv[3].strip().upper()
    if phase=='e':
        a=dict(move=a,note=sys.argv[4] if len(sys.argv)>4 and r=='P' else '')
    validate(phase,a)
    q=screen(m,i,r,phase)
    save(path/(phase+'.json'),dict(shown=q,answer=a,stamp=time.time_ns(),design=digest(m)))
k=now()
if k:
    print('SCREEN',k)
    print(json.dumps(screen(m,i,r,k),ensure_ascii=False,separators=(',',':')))
else:
    print('DONE')
