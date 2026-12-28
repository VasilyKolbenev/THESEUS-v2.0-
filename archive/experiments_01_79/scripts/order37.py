from nous.initiative37 import BASE, plan, frozen_order, form, record, time_ns, save
import sys
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
msg=form(plan(),frozen_order()['rows'][code])
dst=BASE/f'{code}.json'
if not dst.exists() and len(sys.argv)>2:
    try:
        v=record(msg,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(dst,dict(at=time_ns(),**v))
    except ValueError as exc:
        print(str(exc)+' Ход не потрачен.')
print('DONE' if dst.exists() else msg)
