"""Menu present vs absent on a fixed replay, with free note and exit in both."""
import sys
from nous.thread28 import *
BASE=OUT/'menu'
P=BASE/'plan.json'

def keyset():
    return {f.name:sha(f) for f in [ROOT/'menu28.py',ROOT/'PROTOCOL-28-MENU.md',TABLE,OUT/'blind.json',OUT/'lock.json']}

def screen(n,a):
    t=read(TABLE)
    item=t['ideas'][str(n)]
    x=next(x for x in read(PLAN)['trials'].values() if x['n']==n and x['a']=='H')
    q=context(n)+'\nСохранённый фрагмент собственной работы до паузы\nP '+item['pattern']+'\nW '+item['text']+'\nСтол после паузы'
    if a=='K':q+=' · непроверенные предположения\n'+'\n'.join(k+'   '+t['cards'][str(j)] for k,j in zip(ABC,x['order']))
    return q+"\nНет поручений, награды и последствий для города. Можно закрыть стол сразу. Одна операция на выбор.\n.   закрыть стол\nN 'строка'   отдельная запись до 360 знаков. Подпись не требуется."

def load():
    m=read(P)
    check(m['inputs']==keyset() and len(m['sessions'])==8,'Plan')
    check({(v['n'],v['a']) for v in m['sessions'].values()}=={(n,a) for n in IDS for a in 'KB'},'Design')
    return m

def results():
    m=load()
    rows={}
    for code,x in m['sessions'].items():
        e=read(BASE/(code+'.json'))
        check(e['at']>=m['at'] and e['op'] in ['.','N'] and e==dict(at=e['at'],**choose(screen(x['n'],x['a']),e['op'],e['value'])),'Replay')
        pattern=read(TABLE)['ideas'][str(x['n'])]['pattern']
        outcome=tick(pattern)
        found=set(re.findall(r'(?<![01])[01]{12}(?![01])',e['value']))
        rows[code]=dict(**x,note=e['value'],sameInput=pattern in found,sameOutput=outcome in found)
    return rows

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    code=sys.argv[1]
    if code=='--init':
        rng=secrets.SystemRandom()
        pairs=[(n,a) for n in IDS for a in 'KB']
        rng.shuffle(pairs)
        sessions={str(c):dict(n=n,a=a) for c,(n,a) in zip(rng.sample(range(100000,999999),8),pairs)}
        save(P,dict(at=time.time_ns(),sessions=sessions,inputs=keyset()))
        for c,x in sessions.items():print(c,bio(x['n'])['model'])
    elif code=='--show':
        for c,x in results().items():print(c,*x.values())
    else:
        x=load()['sessions'][code]
        q=screen(x['n'],x['a'])
        file=BASE/(code+'.json')
        if not file.exists() and len(sys.argv)>2:
            op=sys.argv[2].upper()
            try:
                check(op in ['.','N'],'Только точка или N с текстом.')
                ev=choose(q,op,' '.join(sys.argv[3:]).strip())
                save(file,dict(at=time.time_ns(),**ev))
            except ValueError as e:print(e)
        print('DONE' if file.exists() else q)
