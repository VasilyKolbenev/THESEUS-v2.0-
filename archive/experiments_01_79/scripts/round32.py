from nous.future32 import *
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
m=roster()
x=m['trials'][code]
s=read(path(x['i']))
c=view(s,x)
ev=replay(m,code,s)
if len(sys.argv)>2 and (not ev or ev[-1]['response']!='DONE'):
    try:
        v=' '.join(sys.argv[3:]).strip()
        row=step(m,x,c,ev,sys.argv[2].upper(),v.upper() if x['i'] in CHECKS else v)
        save(OUT/'raw'/code/f'{len(ev)+1}.json',dict(at=time.time_ns(),**row))
        ev.append(row)
    except ValueError as err:print(str(err)+' Ход не потрачен.')
print(ev[-1]['response'] if ev else display(m,x,c))
