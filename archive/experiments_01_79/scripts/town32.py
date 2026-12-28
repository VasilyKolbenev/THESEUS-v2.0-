from nous.next32 import *
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
s,ev=load(config(),code)
if len(sys.argv)>2 and (not ev or ev[-1]['response']!='DONE'):
    try:
        v=' '.join(sys.argv[3:]).strip()
        r=apply(s,ev,sys.argv[2].upper(),v.upper() if s[1]['i']==6 else v)
        save(DIR/'raw'/code/f'{len(ev)+1}.json',dict(at=time.time_ns(),**r))
        ev.append(r)
    except ValueError as err:print(str(err)+' Ход не потрачен.')
print(screen(s,ev))
