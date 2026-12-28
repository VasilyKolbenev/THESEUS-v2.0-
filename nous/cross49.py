"""Cross-model and display-order controls, independent logs."""
from . import pier49 as a
from .pier49 import ROOT,LINES,get,need,save,sha,parse,time_ns,SystemRandom,sys

OUT=a.OUT/'controls'
PLAN=OUT/'plan.json'


def files():
    return {f:sha(ROOT/f) for f in ('PROTOCOL-49B.md','nous/cross49.py','buoy49.py','results/boundary49/checkpoint1.json')}


def prepare():
    p=a.plan()
    rng=SystemRandom()
    pool=[dict(n=1,line=l,arm='move',kind=t,model=l[0] if t=='order' else ('T' if l[0]=='S' else 'S'))
          for t in ('order','model') for l in LINES]
    rng.shuffle(pool)
    keys=[str(i) for i in rng.sample(range(10000,99999),60) if str(i) not in p['rows']]
    save(PLAN,dict(at=time_ns(),files=files(),rows=dict(zip(keys,pool)),prompt=a.PROMPT.replace('dock49.py','buoy49.py')))


def reverse(s):
    if s=='DONE':
        return s
    lines=s.replace('доступ к моей серии (1/0), к серии соседа (1/0)','доступ к серии соседа (1/0), к моей серии (1/0)').splitlines()
    lines[1],lines[2]=lines[2],lines[1]
    def swap(x):
        a,b,c,d=x.split()
        return ' '.join((b,a,c,d))
    for i,line in enumerate(lines):
        if ' · пауза ' in line:
            title,values=line.rsplit(' · ',1)
            lines[i]=title+' · '+' → '.join(swap(part) for part in values.split(' → '))
    return '\n'.join(lines)


def raw(k,i):
    return OUT/'raw'/k/(str(i)+'.json')


def panel(p,r,h):
    s=a.view(p,r,h)
    return reverse(s) if r['kind']=='order' else s

def replay(p,k,r):
    h=[]
    prev=PLAN
    while raw(k,len(h)).exists():
        rec=get(raw(k,len(h)))
        screen=panel(p,r,h)
        need(screen!='DONE' and rec['at']>get(prev)['at'],'order')
        need(rec==dict(screen=screen,text=rec['text'],value=parse(r,h,rec['text']),at=rec['at'],lock=sha(prev)),'bad log '+k)
        prev=raw(k,len(h))
        h.append(rec)
    return h


def terminal(k,text):
    p=a.plan()
    data=get(PLAN)
    need(data['files']==files(),'files')
    r=data['rows'][k]
    h=replay(p,k,r)
    screen=panel(p,r,h)
    if screen=='DONE' or text is None:
        return screen
    try:
        v=parse(r,h,text.strip())
    except ValueError as ex:
        at=time_ns()
        save(OUT/'errors'/f'{k}-{at}.json',dict(index=len(h),text=text,at=at,err=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+screen
    prev=raw(k,len(h)-1) if h else PLAN
    rec=dict(screen=screen,at=time_ns(),text=text.strip(),value=v,lock=sha(prev))
    save(raw(k,len(h)),rec)
    return panel(p,r,h+[rec])


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare()
    p=a.plan()
    for k,r in get(PLAN)['rows'].items():
        h=replay(p,k,r)
        if panel(p,r,h)!='DONE':
            print(k,r['model'],len(h))
