"""Game terminal for the optional probe."""
import sys,json,time
from nous.probe25 import D,read,digest,save,path,page
sys.stdout.reconfigure(encoding='utf-8')
m=read(D/'plan.json')
i,r=m['sessions'][sys.argv[1]]
def now():
    return next((k for k in ('xy' if r=='P' else 'y') if not path(i,r,k).exists()),None)
if len(sys.argv)>2:
    k=now()
    a=sys.argv[3].strip().upper()
    if not k or k!=sys.argv[2] or (k=='x' and a not in ['AA','AB','BA','BB','S','D','W']) or (k=='y' and (len(a)!=12 or set(a)-set('FT'))):
        raise SystemExit('Check current SCREEN and format')
    save(path(i,r,k),dict(q=page(m,i,r,k),answer=a,plan=digest(m),stamp=time.time_ns()))
if now():
    print('SCREEN',now())
    print(json.dumps(page(m,i,r,now()),ensure_ascii=False))
else:
    print('DONE')
