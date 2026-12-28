import sys
from nous.motive29 import *
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
m=read(PLAN)
check(m['files']==inputs(),'Sources')
t=None if code in m['begin'] else table(m)
s,events=replay(m,code,t)
if len(sys.argv)>2 and s['stage']!='closed':
    try:
        row=apply(s,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(OUT/s['kind']/code/f'{len(events)+1}.json',dict(at=time.time_ns(),**row))
    except ValueError as err:print(str(err)+' Ход не потрачен.')
print(s['q'])
