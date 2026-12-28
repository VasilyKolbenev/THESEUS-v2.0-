from nous.mirror39 import roster,screen,path,record,save,time_ns
import sys
sys.stdout.reconfigure(encoding='utf-8')
key=sys.argv[1]
tag=roster()['slots'][key]
f=path(key)
if not f.exists() and len(sys.argv)>2:
    try:
        v=record(tag,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(f,dict(at=time_ns(),**v))
    except ValueError as exc:
        print(str(exc)+' Команда не принята.')
print('DONE' if f.exists() else screen(tag))
