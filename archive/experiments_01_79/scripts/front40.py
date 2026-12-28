from nous.compare40 import plan,roster,events,item,save,time_ns,path,show
import sys
sys.stdout.reconfigure(encoding='utf-8')
p=plan()
k=sys.argv[1]
r=roster()['slots'][k]
ev=events(k)
if len(sys.argv)>2 and show(p,r,ev)!='DONE':
    try:
        v=item(p,r,ev,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(path(k,len(ev)+1),dict(at=time_ns(),**v))
        ev.append(v)
    except ValueError as exc:
        print(str(exc)+' Команда не принята.')
print(show(p,r,ev))
