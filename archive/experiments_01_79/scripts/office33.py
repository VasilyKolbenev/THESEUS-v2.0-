from nous.will33 import *
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
m=roster()
x=m['trials'][code]
n=x['n']
if x['i']==2:check((OUT/'writers.json').exists(),'Pending labels')
ev=replay(m,code)
if len(sys.argv)>2 and (not ev or ev[-1]['response']!='DONE'):
    try:
        row=step(m,x,ev,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(folder(code)/f'{len(ev)+1}.json',dict(at=time.time_ns(),**row))
        ev.append(row)
    except ValueError as err:print(str(err)+' Ход не потрачен.')
print(ev[-1]['response'] if ev else founding(n) if x['i']==0 else closing(n,x['t'],charter(m,n)) if x['i']==1 else incoming(m,n,x['t']))
