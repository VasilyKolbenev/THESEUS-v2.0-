"""One screen per game decision. Earlier answers are never overwritten."""
import json,sys,time
from nous.watch26 import OUT,read,save,digest,phase,replay,sheet,advance,exit_item
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
m=read(OUT/'plan.json')
s=replay(m,code)
if len(sys.argv)>2:
    k=phase(s)
    if k!=sys.argv[2] or len(sys.argv) not in [4,5]:raise SystemExit('Verify SCREEN and use quotes around text')
    q=sheet(s)
    a=dict(move=sys.argv[3].strip() if k=='f' else sys.argv[3].strip().upper(),
           text=sys.argv[4].strip() if len(sys.argv)>4 else '')
    try:advance(s,a)
    except ValueError as e:raise SystemExit(str(e))
    save(OUT/'raw'/code/(k+'.json'),dict(q=q,a=a,plan=digest(m),at=time.time_ns()))
if phase(s):
    print('SCREEN',phase(s))
    print(json.dumps(sheet(s),ensure_ascii=False,separators=(',',':')))
else:
    print('DONE',json.dumps(exit_item(s),ensure_ascii=False))
