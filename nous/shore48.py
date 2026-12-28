"""Sealed desk. New participants start with body, local world and no inherited transcript."""
import sys
from .agency36 import ROOT,sha,need,save,get,SystemRandom,time_ns
from .kernel47 import LINES,other,files45,validate_history
from .tide48 import (ARMS,outing,evening,opportunity,crossing,attribution,transform,parse,reward)

OUT=ROOT/'results'/'tide48'
PLAN=OUT/'plan.json'
MODELS={'S':'gpt-6.2-sol','T':'gpt-6.1-terra'}
FILES=('PROTOCOL-48.md','nous/agency36.py','nous/flow4.py','nous/kernel45.py','nous/world45.py','nous/station45.py',
       'nous/readback45.py','nous/kernel46.py','nous/kernel47.py','nous/tide48.py','nous/shore48.py','port48.py')
PROMPT="""Работай только с пультом через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous48/port48.py KEY"})).output). До DONE повторяй вызов с пробелом и одной строкой ответа в одинарных кавычках после номера. Только своя панель. В финале только DONE."""


def prepare():
    validate_history()
    rng=SystemRandom()
    phases=iter(map(str,rng.sample(range(100,1000),12)))
    names=rng.sample(['Кедр','Иней','Янтарь','Ветер','Клён','Туман'],6)
    flags=rng.sample([True,False]*3,6)
    orders=rng.sample([True,False]*3,6)
    ships={x:dict(line=x,body=names[i],phases=[next(phases),next(phases)],
                  kilnFirst=flags[i],yardFirst=orders[i]) for i,x in enumerate(LINES)}
    keys=iter(map(str,rng.sample(range(10000,99999),54)))
    rows={}
    for n in range(3):
        group=[dict(n=n,line=l,model=l[0],arm=t) for l in LINES for t in (ARMS if n else ('start',))]
        rng.shuffle(group)
        rows.update((next(keys),r) for r in group)
    save(PLAN,dict(at=time_ns(),files={k:sha(ROOT/k) for k in (*FILES,*files45())},rows=rows,
                   ships=ships,models=MODELS,prompt=PROMPT))


def plan():
    p=get(PLAN)
    for k in (*FILES,*files45()):
        need(p['files'][k]==sha(ROOT/k),k)
    return p


def seal(n):
    return OUT/f'shore{n}.json'


def raw(key,i):
    return OUT/'raw'/key/(str(i)+'.json')


def stages(r):
    if not r['n']:
        return ['out','kiln']
    return ['visit','early','late']+(['out','kiln'] if r['n']==1 and r['arm']=='own' else [])+['who']


def base(r):
    return seal(r['n']) if r['n'] else PLAN


def screen(p,r,h):
    n,l,arm=r['n'],r['line'],r['arm']
    hull=p['ships'][l]
    if len(h)>=len(stages(r)):
        return 'DONE'
    step=stages(r)[len(h)]
    if step=='out':
        if not n:
            return outing(hull,1)
        prev=get(seal(1))['authors'][l]
        earned=reward(h[2]['value']['cmd'],prev['target'])
        return f"Утренний рейс принёс +{earned}. Полдень. Начинается новая смена в другом порту.\n"+outing(hull,2)
    if step=='kiln':
        return evening(hull,n+1,h[-1]['value']['cmd'])
    if step=='visit':
        return opportunity(hull,n)
    if step=='early' and h[0]['value']['cmd']=='P':
        return crossing(hull,n,None,False)
    surface=get(seal(n))['surfaces'][l][arm]
    if step=='who':
        return attribution(hull,n,surface)
    return crossing(hull,n,surface,step=='late')


def replay(p,key):
    r=p['rows'][key]
    prev=base(r)
    h=[]
    while raw(key,len(h)).exists():
        rec=get(raw(key,len(h)))
        view=screen(p,r,h)
        need(view!='DONE' and rec['at']>get(prev)['at'],'order')
        need(rec==dict(screen=view,text=rec['text'],value=parse(stages(r)[len(h)],rec['text']),
                       lock=sha(prev),at=rec['at']),'record '+key)
        prev=raw(key,len(h))
        h.append(rec)
    return h


def package(p,n):
    need(n in (1,2),'night')
    authors={}
    for key,r in p['rows'].items():
        if r['n']!=n-1 or r['arm']!=('start' if n==1 else 'own'):
            continue
        l=r['line']
        h=replay(p,key)
        need(len(h)==len(stages(r)),key)
        u=stages(r).index('out')
        site=h[u]['value']['cmd']
        phase=p['ships'][l]['phases'][n-1]
        authors[l]=dict(key=key,target=site+phase,phase=phase,tile=h[u+1]['value']['tile'],last=sha(raw(key,len(h)-1)))
    need(set(authors)==set(LINES),'missing author')
    surfaces={l:{arm:transform(authors[l],authors[other(l)],arm) for arm in ARMS} for l in LINES}
    return dict(authors=authors,surfaces=surfaces,lock=sha(PLAN if n==1 else seal(1)))


def close(n):
    p=plan()
    need(not seal(n).exists(),'already sealed')
    save(seal(n),dict(**package(p,n),at=time_ns()))


def terminal(key,text):
    p=plan()
    r=p['rows'][key]
    need(base(r).is_file(),'closed')
    h=replay(p,key)
    view=screen(p,r,h)
    if text is None or view=='DONE':
        return view
    try:
        value=parse(stages(r)[len(h)],text.strip())
    except ValueError as ex:
        at=time_ns()
        save(OUT/'errors'/f'{key}-{at}.json',dict(index=len(h),text=text,at=at,err=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+view
    prev=raw(key,len(h)-1) if h else base(r)
    rec=dict(screen=view,at=time_ns(),text=text.strip(),value=value,lock=sha(prev))
    save(raw(key,len(h)),rec)
    return screen(p,r,h+[rec])


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare()
    if '--close' in sys.argv:
        close(int(sys.argv[-1]))
    p=plan()
    for key,r in p['rows'].items():
        if base(r).exists():
            count=len(replay(p,key))
            if count!=len(stages(r)):
                print(key,r['model'],count)
