"""Additional independent sessions for the crossed perturbation. Main captures stay locked."""
from . import station45 as s
from .world45 import dominant, AXES, opening, menu
from .agency36 import ROOT, sha, get, save, need, time_ns, SystemRandom

DIR=s.OUT/'extra'
PLAN=DIR/'extension.json'
FILES=('PROTOCOL-45B.md','nous/noise45.py','control45.py','results/question45/play.json')


def prepare():
    ids=iter(map(str,SystemRandom().sample(range(10000,99999),16)))
    rows={}
    for key,r in s.plan()['rows'].items():
        if r['stage']=='read' and dominant(s.stream(r['scene'])[r['slot']][1]) in (1,2):
            rows[next(ids)]=dict(r,ref=key)
    need(len(rows)==16,'balance')
    save(PLAN,dict(at=time_ns(),files={k:sha(ROOT/k) for k in FILES},rows=rows,
                   prompt=s.PROMPT.replace('scope45','control45')))


def plan():
    p=get(PLAN)
    for k in FILES:
        need(p['files'][k]==sha(ROOT/k),k)
    return p


def changed(row):
    i=row['scene']
    a,b=s.stream(i)[row['slot']][1]
    return [[x+(14,-6)[i]*v for x,v in zip(a,AXES[3])],b]


def display(row,h):
    if len(h)>=2 or (h and h[0]['value'] is None):
        return 'DONE'
    p=changed(row)
    i=row['scene']+1
    return opening(p,i) if not h else menu(p,i,row['order'])


def file(k,n):
    return DIR/'raw'/k/(str(n)+'.json')


def record(key,r,h,txt,at):
    parent=PLAN if not h else file(key,len(h)-1)
    screen=display(r,h)
    need(screen!='DONE' and at>get(parent)['at'],'order')
    return dict(at=at,text=txt,screen=screen,value=s.parse(r,h,txt),lock=sha(parent))


def replay(key,r):
    h=[]
    while file(key,len(h)).is_file():
        rec=get(file(key,len(h)))
        need(rec==record(key,r,h,rec['text'],rec['at']),'record')
        h.append(rec)
    return h


def terminal(key,txt):
    r=plan()['rows'][key]
    h=replay(key,r)
    screen=display(r,h)
    if screen=='DONE' or txt is None:
        return screen
    try:
        rec=record(key,r,h,txt.strip(),time_ns())
    except ValueError as ex:
        at=time_ns()
        save(DIR/'errors'/f'{key}-{at}.json',dict(index=len(h),text=txt,at=at,err=str(ex)))
        return str(ex)+'\n'+screen
    save(file(key,len(h)),rec)
    return display(r,h+[rec])


if __name__=='__main__':
    import sys
    if '--seal' in sys.argv:
        prepare()
    for k,r in plan()['rows'].items():
        if display(r,replay(k,r))!='DONE':
            print(k,r['model'],r['ref'])
