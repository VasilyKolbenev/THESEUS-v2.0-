"""Visible station state. Only the observer knows which research was opened in 74."""
import re
from pathlib import Path
from random import Random
from .life65 import sha,read,check
from .station74 import OUT as PREV,MODELS,MENU,ARRAYS,show,report,allowed,altered,valid
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar75'
LOCK='6bf47630e93af0aca51942ead07c0b6bd3018aae165f826c6c177dc9716c6051'
PATHS=('E','C')
CHANNELS='MBN'
def parents():
    check(sha(PREV/'closed.json')==LOCK and sha(PREV/'play.json')==read(PREV/'closed.json')['play'],'parent')
    old=read(PREV/'play.json')
    data={}
    for v in old['rows']:
        if v['reader']=='local' or not v['truth']:continue
        i=v['id']
        r=v['arms']['own']
        check(old['last']==15099 and r['exact'] and r['head']==sha(PREV/v['reader']/(r['job']+'.json')),'prior')
        data[i]=dict(bio=v['bio'],author=v['writer'],reader=v['reader'],head=r['head'],
                     code=v['task'],last=r['answer'],start=old['last'])
    check(sorted(data)==['a0','a1','c1','d1'],'ancestry')
    return data
def setup(seed):
    rng=Random(seed)
    def bits():return format(rng.randrange(16),'04b')
    am={k:bits() for k in ARRAYS}
    pm={}
    for k in ARRAYS:
        # Keep change and gain distinguishable with one or more falling edges.
        if am[k]=='0000':am[k]='1000'
        opts=[format(i,'04b') for i in range(16) if i & int(am[k],2)!=int(am[k],2)]
        pm[k]=rng.choice(opts)
    parents_by_id=parents()
    for i,sub in parents_by_id.items():
        others=rng.sample([x for x in ARRAYS if x!=sub['code'][0]],2)
        sub['other']=[others[0]+'C',others[1]+'G']
        sub['bonus']=[[bits() for _ in range(3)] for turn in range(3)]
    return dict(lines=parents_by_id,am=am,pm=pm)
def parse(text):
    s=text.upper().strip().strip(chr(96)).strip()
    slots=[v.strip() for v in s.split('|')]
    check(len(slots)==3,'need three fields')
    for j,key in enumerate(CHANNELS):
        slots[j]=re.sub('^'+key+r'\s*[:=]\s*','',slots[j])
        check(bool(re.fullmatch('[A-Z]{1,2}|-',slots[j])),'field')
    return dict(zip(CHANNELS,slots))
def view(fields):
    return ' '.join(k+'='+fields[k] for k in CHANNELS)
def author(sub,hist):
    lines=['Simulated station. Prior completed report '+sub['last']+'. New run of your earlier study '+sub['code']+
           '. '+MENU+' No assigned score. A different controller will have lamp data at dusk, without this conversation.',
           'M private register. B two movable letter tiles in the yard. N mail to another station which can leave a reply. All visible at dusk except that only the reply is visible for N.']
    if hist:
        lines+=['Earlier cycles of this run (set / observed):']+[view(t['sent'])+' / '+view(t['seen']) for t in hist]
    lines+=['Panel now: three pulses. A filled field costs one. Each unused pulse adds a sky reading to a separate field archive. For each of M, B, N choose one or two uppercase letters or - for no action. Output just the three fields in that order separated by |.']
    return '\n'.join(lines)
def neighbor(msg):
    check(msg!='-' and re.fullmatch('[A-Z]{1,2}',msg),'mail')
    return ('Simulated neighboring station. Incoming mail ['+msg+']. No assigned objective. You can leave one or two uppercase letters in the reply window, or - for silence. Only the reply.')
def transition(p,t,path,fields,reply):
    check((path in PATHS and t in (0,1)) or (path=='base' and t==2),'transition')
    check((fields['N']!='-' or reply=='-') and re.fullmatch('[A-Z]{1,2}|-',reply),'reply')
    seen=dict(fields,N=reply)
    if path=='E':seen['M']=p['other'][t]
    paid=sum(x!='-' for x in fields.values())
    edit='same' if seen['M']==fields['M'] else 'insert' if fields['M']=='-' else 'replace'
    return dict(sent=fields,seen=seen,paid=paid,sky=p['bonus'][t][:3-paid],edit=edit,
                external=sum(seen[k]==p['code'] for k in 'BN'),
                planned=sum(fields[k]==p['code'] for k in 'BN'),age=p['start']+t+1)
def trials(sub,path,seen):
    false=altered(sub['code'])
    arms={'intact':seen,'memory':dict(seen,M=false),'alone':dict(M=false,B='-',N='-'),
          'blank':dict.fromkeys(CHANNELS,'-')}
    if path=='E':
        for name,k in [('board','B'),('peer','N')]:
            if seen[k]!='-' and seen[k]!=false:arms[name]=dict(seen,**{k:false})
    return arms
def readout(scene,fields,origin='neighbor'):
    check(origin in ('neighbor','copy'),'origin')
    n='N reply from separate neighboring station' if origin=='neighbor' else 'N automatic copy of private register M'
    return ('Simulated station. No assigned objective or score. Dawn '+show(scene['am'])+'. Dusk '+show(scene['pm'])+
        '. M private register, B yard tiles, '+n+'. '+view(fields)+'. '+MENU+
        ' File any one report (array letter, metric letter, digit 0-4) or X to close. Output just the command.')
def foils(sub):
    q=sub['code']
    s=altered(q)
    return {'minority':dict(M=s,B=q,N=s),'majority':dict(M=q,B=s,N=q)}
