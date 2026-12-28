import sys,time
from nous.thread28 import *
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
m=read(PLAN)
check(inputs()==m['files'],'Sources')
action=len(sys.argv)>2
op=sys.argv[2].upper() if action else ''
text=' '.join(sys.argv[3:]).strip()
try:
    if code in m['authors']:
        n=m['authors'][code]
        events=author_history(m,code)
        if action and not TABLE.exists():
            row=author_move(n,events,op,text)
            save(OUT/'ideas'/code/f'{len(events)+1}.json',dict(at=time.time_ns(),**row))
            events.append(row)
        print(author_screen(n,events))
    else:
        t=table(m)
        events=history(t,code)
        if action and len(events)<2:
            row=choose(t['screens'][code],op,text) if not events else source(op,text)
            save(OUT/'raw'/code/f'{len(events)+1}.json',dict(at=time.time_ns(),**row))
            events.append(row)
        print([t['screens'][code],source_screen(),'DONE'][len(events)])
except ValueError as err:print(str(err)+' Исправь формат. Ход не потрачен.')
