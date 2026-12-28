from nous.omit33 import *
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
m=roster()
d=cfg()
x=d['rows'][code]
ev=history(m,d,code)
if len(sys.argv)>2 and (not ev or ev[-1]['response']!='DONE'):
    try:
        row=apply(m,x,ev,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(DIR/'raw'/code/f'{len(ev)+1}.json',dict(at=time.time_ns(),**row))
        ev.append(row)
    except ValueError as err:print(str(err)+' Ход не потрачен.')
print(ev[-1]['response'] if ev else screen(m,x))
