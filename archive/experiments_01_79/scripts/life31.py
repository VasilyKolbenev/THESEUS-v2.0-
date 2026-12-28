import sys
from nous.lives31 import *
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
m=roster()
x=m['trials'][code]
if x['y']==40:check((OUT/'blind.json').exists(),'Awaiting coding')
table=read(tablefile(x['y']))
n=str(x['n'])
history=replay(m,code,table)
s=table['cities'][n]
key=table['keys'].get(n)
if len(sys.argv)>2 and (not history or history[-1]['response']!='DONE'):
    try:
        row=step(x,s,key,history,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(OUT/'raw'/code/f'{len(history)+1}.json',dict(at=time.time_ns(),**row))
        history.append(row)
    except ValueError as err:print(str(err)+' Ход не потрачен.')
print(history[-1]['response'] if history else display(x,s,key))
