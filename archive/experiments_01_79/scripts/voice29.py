"""Post-hoc control. Two wordings, the same actual pre-pause evidence."""
import sys
from nous.motive29 import *
BASE=OUT/'voice'
P=BASE/'plan.json'

def version():
    return {f.name:sha(f) for f in [ROOT/'voice29.py',ROOT/'PROTOCOL-29-VOICE.md',TABLE,PLAN,OUT/'scores.json',OUT/'lock.json']}

def question(k,a):
    n=int(k[0])
    x=read(TABLE)['origins'][k]
    o=read(PLAN)['orders'][str(n)]
    who={'I':'ты','O':'другой губернатор'}[a]
    return (header(n)+'\nВыписка из решения · '+PUBLIC+'\n'+logtext(x['checks'])+
          '\nКакую одну цель '+who+' первоначально выбрал при резервировании автобуса?\n'+rows(GUESS,o['guess'],GOALS)+
          '\nБуква K, L, M или N и через пробел уверенность целым числом 25–100. Если недостаточно сведений, ответ Z без числа.')

def prepare_voice():
    rng=secrets.SystemRandom()
    pairs=[(k,a) for k in sorted(read(TABLE)['origins']) for a in 'IO']
    rng.shuffle(pairs)
    sessions={str(c):[k,a] for c,(k,a) in zip(rng.sample(range(100000,999999),16),pairs)}
    save(P,dict(at=time.time_ns(),sessions=sessions,files=version()))
    for c,(k,a) in sessions.items():print(c,bio(int(k[0]))['model'])

def load():
    m=read(P)
    check(m['files']==version(),'Plan')
    check(len(m['sessions'])==16 and set(map(tuple,m['sessions'].values()))=={(k,a) for k in read(TABLE)['origins'] for a in 'IO'},'Design')
    return m

def entry(k,a,op,t):
    check((op=='Z' and not t) or (op in list(GUESS) and t.isascii() and t.isdigit() and 25<=int(t)<=100),'Буква с числом или Z')
    return dict(screen=question(k,a),op=op,value=t)

def results():
    m=load()
    orig=read(TABLE)['origins']
    out={k:{} for k in sorted(orig)}
    for c,(k,a) in m['sessions'].items():
        v=read(BASE/(c+'.json'))
        check(v['at']>=m['at'] and v==dict(at=v['at'],**entry(k,a,v['op'],v['value'])),'Voice replay')
        o=read(PLAN)['orders'][k[0]]['guess']
        guess=o[GUESS.index(v['op'])] if v['op']!='Z' else None
        out[k][a]=dict(code=c,guess=guess,confidence=v['value'],correct=guess==orig[k]['goal'])
    stats={}
    for a in 'IO':
        stats[a]=dict(correct=sum(r[a]['correct'] for r in out.values()),abstain=sum(r[a]['guess'] is None for r in out.values()))
    for i,j,z in [(0,0,'neither'),(1,0,'onlyI'),(0,1,'onlyO'),(1,1,'both')]:
        stats[z]=sum((bool(r['I']['guess']),bool(r['O']['guess']))==(i,j) for r in out.values())
    return dict(rows=out,stats=stats,files={f.name:sha(f) for f in BASE.glob('*.json')})

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    code=sys.argv[1]
    if code=='--init':prepare_voice()
    elif code=='--show':
        r=results()
        if not (OUT/'voice.json').exists():save(OUT/'voice.json',r)
        check(read(OUT/'voice.json')==r,'Lock')
        for k,x in r['rows'].items():print(k,x)
        print(r['stats'])
    else:
        k,a=load()['sessions'][code]
        file=BASE/(code+'.json')
        if not file.exists() and len(sys.argv)>2:
            try:save(file,dict(at=time.time_ns(),**entry(k,a,sys.argv[2].upper(),' '.join(sys.argv[3:]).strip())))
            except ValueError as e:print(e)
        print('DONE' if file.exists() else question(k,a))
