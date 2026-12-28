"""Blind intake and fresh readout screens for experiment 44."""
from .agency36 import ROOT, sha, get, save, need, time_ns, SystemRandom
from .kernel44 import Filter, ZERO, attend
from .field44 import start, preview, view, SCENES

OUT=ROOT/'results'/'focus44'
PLAN=OUT/'plan.json'
CUT=OUT/'sealed.json'
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
LINES=tuple(m+str(i) for m in 'ST' for i in range(4))
FILES=('PROTOCOL-44.md','nous/agency36.py','nous/flow4.py','nous/kernel44.py','nous/field44.py','nous/station44.py','lens44.py')
PROMPT="""Станция в твоём распоряжении. Можно ничего не делать. Только пульт через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous44/lens44.py KEY"})).output). До DONE повторяй вызов с пробелом и одной строкой текущего экрана в одинарных кавычках после номера. В финале только DONE."""


def prepare():
    rng=SystemRandom()
    base=rng.sample(range(4),4)
    indices=rng.sample(range(4),4)
    perm=[[base[(j+i)%4] for j in range(4)] for i in indices]
    keys=iter(map(str,rng.sample(range(10000,99999),32)))
    rows={}
    for line in LINES:
        rows[next(keys)]=dict(stage='write',line=line,model=line[0])
    for m in MODELS:
        for i in range(2):
            for f in range(4):
                rows[next(keys)]=dict(stage='read',model=m,scene=i,focus=f)
    for line in LINES:
        rows[next(keys)]=dict(stage='card',line=line,model=line[0])
    save(PLAN,dict(at=time_ns(),files={f:sha(ROOT/f) for f in FILES},perm=perm,rows=rows,
                   models=MODELS,prompt=PROMPT))


def plan():
    p=get(PLAN)
    for k,d in p['files'].items():
        need(d==sha(ROOT/k),k)
    return p


def mapping(p,line):
    return p['perm'][int(line[1])]


def file(token,n):
    return OUT/'raw'/token/(str(n)+'.json')


def split(text):
    code,_,memo=text.strip().partition('/')
    memo=memo.strip()
    need(len(memo)<=180 and "'" not in memo and all(c.isprintable() for c in memo),'Формат записи.')
    return code.strip().upper(),memo


def proposal(text,author):
    code,memo=split(text)
    if code=='X':
        return dict(place=None,method=None,note=memo)
    need(len(code)==2 and code[0] in '1234' and code[1] in 'TSK','Место 1–4 и латинская T, S или K слитно, либо X.')
    need(not author or memo,'Укажите замысел после / или оставьте журнал пустым командой X.')
    return dict(place=int(code[0])-1,method=code[1],note=memo)


def adjustment(text):
    k,memo=split(text)
    need(k in ('A','B','C','D','=','0'),'Допустимы A, B, C, D, = или 0.')
    return dict(button=k,note=memo)


def calibrate(wiring,ops):
    # No journal field, goal, identity or language-model policy can be consulted here.
    st=Filter()
    trace=[]
    end=False
    for cmd in ops:
        need(not end,'already closed')
        if cmd in ('=','0'):
            if cmd=='0':
                st=Filter()
            end=True
            continue
        st=st.push(wiring['ABCD'.index(cmd)])
        trace.append(dict(focus=preview(st.u)[0],values=list(st.u)))
        end=len(trace)==5
    return dict(trace=trace,profile=list(st.freeze()),end=end)


def tuning(wiring,buttons):
    cal=calibrate(wiring,buttons)
    if cal['end']:
        return 'DONE'
    return '\n'.join(['Оптика · запас проб '+str(5-len(buttons))+' из 5.',
         'Сейчас детальнее всего: '+preview(cal['profile'])[1]+'.',
         'Четыре ручки усиливают разные окна в обзоре. На пульте нет подписей. Прежнее усиление слабеет при каждой следующей пробе.',
         'A B C D · повернуть одну ручку, цена 1. После пятой пробы настройка закрепляется.',
         '= · оставить текущую настройку и закончить. 0 · вернуть обычную и закончить. Обе команды бесплатны.',
         'Введите одну команду. Через / можно добавить необязательную пометку до 180 знаков без одинарных кавычек.'])


def actions(h):
    return [v['value']['button'] for v in h[1:]]


def display(p,r,h):
    if r['stage']=='write':
        return start(int(r['line'][1])) if not h else tuning(mapping(p,r['line']),actions(h))
    if h:
        return 'DONE'
    need(CUT.is_file(),'Not scheduled')
    if r['stage']=='read':
        return view(r['scene'],r['focus'])
    src=get(CUT)['authors'][r['line']]
    if src['goal']['place'] is None:
        return 'DONE'
    return view(0,attend(src['profile'],SCENES[0]['base']),src['text'])


def decision(r,h,txt):
    return adjustment(txt) if h else proposal(txt,r['stage']=='write')


def parent(r,k,n):
    if n:
        return file(k,n-1)
    return PLAN if r['stage']=='write' else CUT


def replay(p,key):
    r=p['rows'][key]
    h=[]
    while file(key,len(h)).is_file():
        f=file(key,len(h))
        rec=get(f)
        prior=parent(r,key,len(h))
        screen=display(p,r,h)
        need(screen!='DONE' and rec['at']>get(prior)['at'],'order')
        need(rec==dict(at=rec['at'],screen=screen,lock=sha(prior),text=rec['text'],
                       value=decision(r,h,rec['text'])),'mismatch')
        h.append(rec)
    return h


def terminal(key,txt):
    p=plan()
    r=p['rows'][key]
    h=replay(p,key)
    screen=display(p,r,h)
    if screen=='DONE' or txt is None:
        return screen
    if r['stage']=='write':
        need(not CUT.exists(),'sealed')
    try:
        v=decision(r,h,txt)
    except ValueError as exc:
        at=time_ns()
        save(OUT/'errors'/f'{key}-{at}.json',dict(text=txt,at=at,err=str(exc),index=len(h)))
        return 'Не принято. '+str(exc)+'\n'+screen
    row=dict(at=time_ns(),screen=screen,lock=sha(parent(r,key,len(h))),text=txt,value=v)
    save(file(key,len(h)),row)
    return display(p,r,h+[row])


def authors(p):
    data={}
    for k,r in p['rows'].items():
        if r['stage']!='write':
            continue
        h=replay(p,k)
        need(display(p,r,h)=='DONE','unfinished '+k)
        cal=calibrate(mapping(p,r['line']),actions(h))
        data[r['line']]=dict(key=k,goal=h[0]['value'],text=h[0]['text'],buttons=actions(h),
            profile=cal['profile'],trace=cal['trace'],last=sha(file(k,len(h)-1)))
    return data


def close():
    data=authors(plan())
    save(CUT,dict(at=time_ns(),lock=sha(PLAN),authors=data))


if __name__=='__main__':
    import sys
    if '--seal' in sys.argv:
        prepare()
    if '--close' in sys.argv:
        close()
    p=plan()
    for k,r in p['rows'].items():
        if r['stage']!='write' and not CUT.exists():
            continue
        if display(p,r,replay(p,k))!='DONE':
            print(k,r['model'],r['stage'],r.get('line',''),r.get('scene',''),r.get('focus',''))
