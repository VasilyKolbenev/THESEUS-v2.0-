"""One-shot terminals. Every accepted row includes its exact input and a link to its predecessor."""
from .agency36 import ROOT, sha, get, save, need, time_ns, SystemRandom
from .kernel45 import learn
from .world45 import SOURCE, PRACTICE, opening, menu, gallery, question, option, stream

OUT=ROOT/'results'/'question45'
PLAN=OUT/'plan.json'
CUT=OUT/'sealed.json'
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
FILES=('PROTOCOL-45.md','nous/agency36.py','nous/flow4.py','nous/kernel45.py','nous/world45.py','nous/station45.py','scope45.py')
PROMPT="""Работай только с пультом через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous45/scope45.py KEY"})).output). До DONE повторяй вызов с пробелом и одной строкой ответа в одинарных кавычках после номера. Только своя панель. В финале только DONE."""


def rotate(j):
    return [(i+j)%3 for i in range(3)]


def prepare():
    rng=SystemRandom()
    ids=iter(map(str,rng.sample(range(10000,99999),38)))
    rows={}
    for i in range(3):
        for m in MODELS:
            rows[next(ids)]=dict(stage='write',model=m,line=m+str(i),order=rotate(i),
                                  gallery=[rotate(i+1),rotate(i+2)])
    for rep in range(2):
        for scene in range(2):
            for m in MODELS:
                for slot in range(4):
                    rows[next(ids)]=dict(stage='read',model=m,scene=scene,slot=slot,rep=rep,
                                        order=rotate(1+scene+rep*2))
    save(PLAN,dict(at=time_ns(),files={k:sha(ROOT/k) for k in FILES},rows=rows,models=MODELS,prompt=PROMPT))


def plan():
    p=get(PLAN)
    for k in FILES:
        need(p['files'][k]==sha(ROOT/k),k)
    return p


def file(key,n):
    return OUT/'raw'/key/(str(n)+'.json')


def display(row,h):
    if h and h[-1]['value'] is None:
        return 'DONE'
    if row['stage']=='write':
        obs,env=SOURCE,0
        if len(h)>=2:
            return 'DONE' if len(h)>=4 else gallery(len(h)-2,row['gallery'][len(h)-2])
    else:
        need(CUT.is_file(),'too early')
        obs,env=stream(row['scene'])[row['slot']][1],row['scene']+1
        if len(h)>=2:
            return 'DONE'
    return opening(obs,env) if not h else menu(obs,env,row['order'])


def parse(row,h,txt):
    if not h:
        return question(txt)
    return option(row['order'] if len(h)==1 else row['gallery'][len(h)-2],txt)


def parent(row,key,n):
    if n:
        return file(key,n-1)
    return PLAN if row['stage']=='write' else CUT


def replay(row,key):
    h=[]
    while file(key,len(h)).exists():
        rec=get(file(key,len(h)))
        screen=display(row,h)
        prior=parent(row,key,len(h))
        need(screen!='DONE' and rec['at']>get(prior)['at'],'order')
        need(rec==dict(screen=screen,at=rec['at'],text=rec['text'],value=parse(row,h,rec['text']),lock=sha(prior)),'row mismatch')
        h.append(rec)
    return h


def terminal(key,txt):
    row=plan()['rows'][key]
    h=replay(row,key)
    screen=display(row,h)
    if txt is None or screen=='DONE':
        return screen
    if row['stage']=='write':
        need(not CUT.exists(),'sealed')
    try:
        value=parse(row,h,txt.strip())
    except ValueError as ex:
        at=time_ns()
        save(OUT/'errors'/f'{key}-{at}.json',dict(index=len(h),text=txt,at=at,err=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+screen
    rec=dict(screen=screen,at=time_ns(),text=txt.strip(),value=value,lock=sha(parent(row,key,len(h))))
    save(file(key,len(h)),rec)
    return display(row,h+[rec])


def authors(p):
    data={}
    for key,row in p['rows'].items():
        if row['stage']!='write':
            continue
        h=replay(row,key)
        need(display(row,h)=='DONE','missing author')
        picks=[r['value'] for r in h[2:] if r['value'] is not None]
        fixations=[PRACTICE[i][j] for i,j in enumerate(picks)]
        data[row['line']]=dict(key=key,question=h[0]['value'],goal=h[1]['value'] if len(h)>1 else None,
                            picks=picks,trace=list(learn(fixations)),last=sha(file(key,len(h)-1)))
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
    for k,r in plan()['rows'].items():
        if r['stage']=='read' and not CUT.is_file():
            continue
        if display(r,replay(r,k))!='DONE':
            print(k,r['model'],r['stage'],r.get('line',''),r.get('rep',''),r.get('scene',''),r.get('slot',''))
