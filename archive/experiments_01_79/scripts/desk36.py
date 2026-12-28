from nous.split36 import plan, frozen, form, decision, time_ns, EXTRA, save
import sys
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
pp,r,msg=form(plan(),frozen()['rows'][code])
dest=EXTRA/f'{code}.json'
if not dest.exists() and len(sys.argv)>2:
    try:
        v=decision(pp,r,msg,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(dest,dict(at=time_ns(),**v))
    except ValueError as exc:
        print(str(exc)+' Ход не потрачен.')
print('DONE' if dest.exists() else msg)
