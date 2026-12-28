"""Post hoc crossover and all-at-once archive. Never writes the primary data."""
import secrets,sys,time
from .silence27 import ROOT,OUT,PLAN,bio,read,save,digest,step,start,pages,fingerprints

BASE=OUT/'desk'
DPLAN=BASE/'plan.json'

def hashes():
    return dict(**fingerprints(),**{f:digest(ROOT/f) for f in [
        'PROTOCOL-27-DESK.md','desk27.py','nous/desk27.py','results/silence27/lock.json',
        'results/silence27/blind.json','results/silence27/scores.json']})

def model(n,a):
    original=bio(n)['model']
    if a=='P':return original
    return 'Sol 6.2' if original=='Terra 6.1' else 'Terra 6.1'

def init():
    rng=secrets.SystemRandom()
    cases=[(n,a) for n in range(1,5) for a in 'XPQ']
    rng.shuffle(cases)
    ids=rng.sample(range(100000,999999),24)
    sessions={str(ids[k]):[n,a,str(ids[k+12])] for k,(n,a) in enumerate(cases)}
    save(DPLAN,dict(at=time.time_ns(),sessions=sessions,files=hashes()))
    for code,(n,a,b) in sessions.items():print(code,model(n,a))

def display(n,a):
    v=bio(n)
    screen=start(v,'G')
    if a=='X':return screen
    intro=screen.split('\n')[:3]
    archive=[t+'\n'+line for t,line in pages(v).values()]
    ops=screen.split('\n')[-7:]
    return '\n'.join(intro+['Личный архив целиком']+archive+[line for line in ops if not line.startswith(('L ','R '))])

def move(n,a,log,op,note):
    if a!='X' and not op.startswith(('W','.')):raise ValueError('Формат операции. Такт не потрачен.')
    return step(bio(n),'G',log,op,note)

def replay(m,code):
    n,a,_=m['sessions'][code]
    path=BASE/'raw'/code
    opened=read(path/'open.json')
    if opened['screen']!=display(n,a) or opened['at']<m['at']:raise ValueError('Screen')
    prev=opened['at']
    log=[]
    for f in sorted(path.glob('*.json')):
        if f.name=='open.json':continue
        row=read(f)
        ev=move(n,a,log,row['op'],row['note'])
        if f.name!=str(ev['k'])+'.json' or row['at']<prev or row!={**ev,'at':row['at']}:
            raise ValueError('Replay')
        prev=row['at']
        log.append(ev)
    return log

def seal():
    m=read(DPLAN)
    if hashes()!=m['files']:raise ValueError('Inputs')
    ss=m['sessions']
    if len(ss)!=12 or {(n,a) for n,a,b in ss.values()}!={(n,a) for n in range(1,5) for a in 'XPQ'}:
        raise ValueError('Design')
    if set(x.name for x in (BASE/'raw').iterdir())!=set(ss):raise ValueError('Roster')
    notes={}
    for code,(n,a,mask) in ss.items():
        events=replay(m,code)
        if not events or not events[-1]['closed']:raise ValueError('Incomplete')
        notes[mask]=[e['note'] for e in events if e['note']]
    if len(notes)!=12:raise ValueError('Mask')
    files={p.relative_to(BASE).as_posix():digest(p) for p in sorted((BASE/'raw').glob('*/*.json'))}
    return dict(plan=digest(DPLAN),files=files,notes=dict(sorted(notes.items())))

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if '--init' in sys.argv:init()
    else:
        data=seal()
        if not (BASE/'lock.json').exists():save(BASE/'lock.json',data)
        if data!=read(BASE/'lock.json'):raise ValueError('Lock')
        for b,quotes in data['notes'].items():print(b,*quotes,sep='\n  ')
