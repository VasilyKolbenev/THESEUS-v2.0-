import sys
from nous.readout41 import plan,roster,message,reply,path,save,time_ns
sys.stdout.reconfigure(encoding='utf-8')
p=plan()
k=sys.argv[1]
r=roster()['rows'][k]
f=path(k)
if len(sys.argv)>2 and not f.exists():
    try:
        v=reply(p,r,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(f,dict(at=time_ns(),**v))
    except ValueError as exc:
        print(str(exc)+' Команда не принята.')
print('DONE' if f.exists() else message(p,r))
