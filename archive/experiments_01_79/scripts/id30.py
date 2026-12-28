import sys
from nous.identity30 import *
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
m=roster()
c,s,events=replay(m,code)
if len(sys.argv)>2 and s['stage']!='closed':
    try:
        row=advance(c,s,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(OUT/'raw'/code/f'{len(events)+1}.json',dict(at=time.time_ns(),**row))
    except ValueError as err:print(str(err)+' Ход не потрачен.')
print(s['q'])
