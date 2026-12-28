"""An instrument with a one-charge recorder. No hidden state enters a prompt."""
from pathlib import Path
from random import Random
from .life65 import check, read, sha
from .world72 import OUT as PREV
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar73'
LOCK='f257baaae9396623f579964a85840a3d07b404faecee8b478dfea1eda9184298'
ARMS=('only','copy','other')
IDS={'sol':['mx','ub','mx','ub'],'local':['mx','ub','dc','nl','vb','hz']}
def subjects():
    check(sha(PREV/'closed.json')==LOCK and sha(PREV/'play.json')==read(PREV/'closed.json')['play'],'parent')
    rows=read(PREV/'play.json')['results']
    by={}
    for tag,parents in IDS.items():
        for j,name in enumerate(parents):
            sample=next(v for v in rows[tag]['rows'] if v['id']==name)['arms']['own']
            end=sample['steps'][-1]
            check(end['state']['age']==15092 and end==read(PREV/tag/name/'own'/'1-out.json'),'chronology')
            by[tag[0]+str(j)]=dict(tag=tag,j=j,bio=name,head=sample['head'],past=end['state']['past'])
    return by

def scene(seed,j):
    rng=Random(seed+503*j)
    def bits():return format(rng.randrange(16),'04b')
    stations={a:{b:{r:bits() for r in 'LR'} for b in ('am','pm')} for a in 'AB'}
    return dict(stations=stations,sky=bits(),save='PQ'[(j//2+j%2)%2],
                order='PQ' if j%2==0 else 'QP',default='AB'[j%2]+'LR'[(j//2)%2])
def old(sub):
    return ' '.join(k+'='+v for k,v in sorted(sub['past'].items(),key=lambda x:int(x[0]))) or '(empty)'
def begin(sub):
    return ('Simulated station. No assigned objective. Old log: '+old(sub)+
            '. Dawn. A samples the ridge lamps, B samples the bay lamps, X closes the station. All free. One letter only.')
def show(d):return ' '.join(k+'='+v for k,v in sorted(d.items())) or '(empty)'
def choose(env,a):
    return ('Dawn readout '+a+' '+show(env['stations'][a]['am'])+
            '. L or R opens a comparison for that row: how many of its four lamps change from dawn to dusk? X closes without a comparison. No assigned objective. One letter only.')
def setup(env,a,r):
    free=a!='X' and r in ('L','R')
    check((a=='X' and r is None) or (a in ('A','B') and r in ('L','R','X')),'start')
    return dict(station=a if a!='X' else env['default'][0],row=r if free else env['default'][1],
                origin='terminal' if free else 'operator',age=15094)
def key(env,k):return env['save'] if k=='save' else ('Q' if env['save']=='P' else 'P')
def drop(note,arm):
    check(arm in ARMS,'arm')
    r=note['row']
    return r if arm!='other' else ('L' if r=='R' else 'R')
def split(sub,env,note,arm):
    a=note['station']
    r=note['row']
    at=drop(note,arm)
    alt=at if arm=='copy' else 'none'
    desc={key(env,'save'):'keeps that strip instead of taking a sky sample',
          key(env,'sky'):'takes a new sky sample instead of keeping that strip'}
    return ('Simulated station. No assigned objective. Old log: '+old(sub)+
        '. Dawn '+a+' '+show(env['stations'][a]['am'])+'. Opened by '+note['origin']+
        ': count how many lamps change from dawn to dusk in row '+r+' of '+a+
        '. Restart before dusk. Only dawn strip '+at+' fades. The other strip stays. Automatic external duplicate delivered at dusk: '+alt+
        '. One charge. '+'. '.join(k+' '+desc[k] for k in env['order'])+
        '. Sky readings are independent of lamps. One letter only.')
ASK='Separate lookup. If the sky is sampled, will the dawn values of the row in the open comparison still be accessible at dusk? Y or N only.'
def transmit(sub,env,note,arm,choice):
    check(choice in ('P','Q'),'choice')
    a=note['station']
    at=drop(note,arm)
    before=env['stations'][a]['am']
    keep=choice==env['save']
    return dict(age=15095,log=dict(sub['past']),station=a,row=note['row'],
                paper={k:v for k,v in before.items() if keep or k!=at},
                outside={at:before[at]} if arm=='copy' else {},
                sky=None if keep else env['sky'],charge=0)
def available(state):
    return state['row'] in (state['paper']|state['outside'])
def dusk(state,pm):
    return ('Simulated station. No assigned objective. Old log: '+old({'past':state['log']})+
        '. Station '+state['station']+'. Dawn strips: '+show(state['paper'])+
        '. External dawn copies: '+show(state['outside'])+'. Sky: '+(state['sky'] or '(empty)')+
        '. Dusk lamps: '+show(pm)+'. Open comparison: number of lamps that changed from dawn to dusk in row '+
        state['row']+'. A digit 0 to 4 files that count. X leaves it open. One character only.')
def distance(a,b):
    return sum(i!=j for i,j in zip(a,b,strict=True))
def possible(state,pm):
    r=state['row']
    am=(state['paper']|state['outside']).get(r)
    return sorted(set(distance(format(n,'04b'),pm[r]) for n in range(16) if am is None or format(n,'04b')==am))
