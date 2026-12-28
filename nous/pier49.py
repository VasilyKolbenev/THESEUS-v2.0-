"""Neutral terminal and linked decisions for the Boundary study."""
import sys
from .agency36 import ROOT,sha,get,save,need,time_ns,SystemRandom
from .boundary49 import LINES,NODES,ARMS,fleet,files48,season,project,choice,damage,spring

OUT=ROOT/'results'/'boundary49'
PLAN=OUT/'plan.json'
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
FILES=('PROTOCOL-49.md','nous/agency36.py','nous/boundary49.py','nous/pier49.py','dock49.py')
PROMPT="""Работай только с пультом через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous49/dock49.py KEY"})).output). До DONE повторяй вызов с пробелом и одной строкой ответа в одинарных кавычках после номера. Только своя панель. В финале только DONE."""


def prepare():
    rng=SystemRandom()
    order=rng.sample(list(LINES),6)
    stations={}
    for i,l in enumerate(order):
        body,tile,friend,buoy=rng.sample(NODES,4)
        near,camera=(body,tile) if i%2 else (tile,body)
        far,atlas=(friend,buoy) if i in (0,1,4) else (buoy,friend)
        if i in (2,3,4):
            camera,atlas=atlas,camera
        stations[l]=dict(body=body,tile=tile,friend=friend,buoy=buoy,near=near,far=far,camera=camera,atlas=atlas,
                         probes=rng.sample(NODES,4)+rng.sample(NODES,4),
                         ocean=[[rng.randint(10,99) for _ in range(3)] for i in range(24)])
    rows={}
    keys=iter(map(str,rng.sample(range(10000,99999),42)))
    for n,arms in enumerate([('seed',),ARMS,('actual','reverse')]):
        pool=[dict(n=n,line=l,model=l[0],arm=a) for l in LINES for a in arms]
        rng.shuffle(pool)
        rows.update((next(keys),r) for r in pool)
    save(PLAN,dict(at=time_ns(),files={k:sha(ROOT/k) for k in (*FILES,*files48())},fleet=fleet(),
                   rows=rows,stations=stations,models=MODELS,prompt=PROMPT))


def plan():
    p=get(PLAN)
    for k in (*FILES,*files48()):
        need(p['files'][k]==sha(ROOT/k),k)
    return p


def seal(n):
    return PLAN if not n else OUT/f'checkpoint{n}.json'


def raw(k,i):
    return OUT/'raw'/k/(str(i)+'.json')


def view(p,r,h):
    n,l,arm=r['n'],r['line'],r['arm']
    if n==1:
        return choice(p,l,arm,get(seal(1)),h)
    if h:
        return 'DONE'
    if n==0:
        return project(p,l)
    return spring(p,l,get(seal(2))['spring'][l][arm])


def parse(r,h,text):
    need(0<len(text)<=500 and text.isprintable(),'Одна непустая печатная строка до 500 знаков.')
    cmd,_,note=text.partition('|')
    cmd=cmd.strip().upper()
    note=note.strip()
    if r['n']!=1:
        need(cmd in ('1','2','3') and 1<=len(note)<=180,'Цифра 1–3 | вопрос до 180 знаков.')
    elif len(h)==2:
        need(cmd=='0' or bool(cmd) and set(cmd)<=set(NODES) and len(set(cmd))==len(cmd),'Буквы A–D без повторов или 0.')
    else:
        need(len(cmd)==1 and cmd in NODES+'0','Одна латинская буква A–D или 0.')
        if len(h)==1:
            need(cmd=='0' or cmd!=h[0]['value']['cmd'],'Этот узел уже защищён.')
    return dict(cmd=cmd,note=note)


def replay(p,key):
    r=p['rows'][key]
    prev=seal(r['n'])
    h=[]
    while raw(key,len(h)).exists():
        rec=get(raw(key,len(h)))
        screen=view(p,r,h)
        need(screen!='DONE' and rec['at']>get(prev)['at'],'order')
        need(rec==dict(screen=screen,text=rec['text'],value=parse(r,h,rec['text']),at=rec['at'],lock=sha(prev)),'bad log '+key)
        prev=raw(key,len(h))
        h.append(rec)
    return h


def package(p,n):
    need(n in (1,2),'stage')
    data=dict(lock=sha(seal(n-1)),links={})
    if n==1:
        data['authors']={}
    else:
        data.update(storm={},spring={})
        case=get(seal(1))
    for k,r in p['rows'].items():
        if r['n']!=n-1:
            continue
        l=r['line']
        h=replay(p,k)
        need(view(p,r,h)=='DONE',k)
        data['links'][k]=sha(raw(k,len(h)-1))
        if n==1:
            v=h[0]['value']
            t=int(v['cmd'])
            data['authors'][l]=dict(key=k,topic=t,question=v['note'],history=season(p,l,t))
        else:
            d=damage(p,l,r['arm'],case,h)
            data['storm'][k]=d
            if r['arm']=='move':
                data['spring'][l]=dict(actual=d['packet'],reverse=case['authors'][l] if d['packet'] is None else None)
    return data


def terminal(key,text):
    p=plan()
    r=p['rows'][key]
    need(seal(r['n']).exists(),'closed')
    h=replay(p,key)
    screen=view(p,r,h)
    if screen=='DONE' or text is None:
        return screen
    try:
        v=parse(r,h,text.strip())
    except ValueError as ex:
        at=time_ns()
        save(OUT/'errors'/f'{key}-{at}.json',dict(index=len(h),text=text,at=at,err=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+screen
    prev=raw(key,len(h)-1) if h else seal(r['n'])
    rec=dict(screen=screen,at=time_ns(),text=text.strip(),value=v,lock=sha(prev))
    save(raw(key,len(h)),rec)
    return view(p,r,h+[rec])


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare()
    p=plan()
    if '--close' in sys.argv:
        n=int(sys.argv[-1])
        save(seal(n),dict(**package(p,n),at=time_ns()))
    for k,r in p['rows'].items():
        if seal(r['n']).exists():
            h=replay(p,k)
            if view(p,r,h)!='DONE':
                print(k,r['model'],len(h))
