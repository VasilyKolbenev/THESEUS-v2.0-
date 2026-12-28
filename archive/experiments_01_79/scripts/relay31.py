from nous.relay31 import *
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
x,s,history=episode(config(),code)
if len(sys.argv)>2 and (not history or history[-1]['response']!='DONE'):
    try:
        row=step(x,s,None,history,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())
        save(BASE/'raw'/code/f'{len(history)+1}.json',dict(at=time.time_ns(),**row))
        history.append(row)
    except ValueError as err:print(str(err)+' Ход не потрачен.')
print(history[-1]['response'] if history else display(x,s))
