"""Visible panels and stratified event streams. No routing strategy is injected."""
from pathlib import Path
from random import Random
from itertools import product
from .life65 import sha, read, check
from .station75 import OUT as PREV, MODELS
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar76'
LOCK='f0043108d52288f2c4d6a85d42139c912deb6ac5376428c89fc7e2436183bf01'
IDS=('a0','a1','c1','d1')
MIRROR=dict(a0='a1',a1='a0',c1='d1',d1='c1')
RATE=[[80,5,40,10],[5,80,10,40]]
AGE=15103
SIZES=[5,35,100]
# Event rows are stored in canonical order own, local, remote.
OLD=[''.join(t) for t in product('01',repeat=3)]
NEW='STT RRT SSS TRR RTR TST RRR RSS TTT TTS SRS SSR'.split()
# For each non-unanimous role the odd value cycles through all three ports.
def role(t):
    if len(set(t))==1:return 0
    check(len(set(t))==2,'unknown relation')
    return next(i+1 for i,c in enumerate(t) if t.count(c)==1)
def display(t,env):
    return t if env=='lamp' else t[2]+t[0]+t[1]
def rows(env):return OLD if env=='lamp' else NEW
def fees(env):return [3] if env=='lamp' else [2,6]
def alphabet(env):return 'KV' if env=='lamp' else 'SP'
def parent():
    c=read(PREV/'closed.json')
    check(sha(PREV/'closed.json')==LOCK and c['play']==sha(PREV/'play.json'),'parent')
    p=read(PREV/'play.json')
    check(p['last']==AGE,'age')
    base={}
    for v in p['rows']:
        if v['observer']=='local':continue
        arm=v['branches']['E']['arms']['memory']
        base[v['id']]=dict(tag=v['observer'],next=v['author'],past=p['jobs'][arm['job']]['fields'],
             receipt=arm['head'],decision=arm['answer'],confirmed=v['truth'],world=int(v['id'] in ['a1','d1']))
    check(tuple(base)==IDS,'lines')
    return base
def build(seed):
    # Every stratum gets the same number of trials. Retain the actual time order.
    result={}
    for env in ('lamp','dock'):
        seq=rows(env)
        check([sum(role(t)==k for t in seq) for k in range(4)]==[len(seq)//4]*4,'balance')
        rng=Random(str(seed)+env)
        indices=[i for i in range(len(seq)) for _ in range(100)]
        rng.shuffle(indices)
        frames=[]
        for world in (0,1):
            flags=[]
            for t in seq:
                x=[1]*RATE[world][role(t)]+[0]*(100-RATE[world][role(t)])
                rng.shuffle(x)
                flags.append(x)
            fixed=[[i,flags[i].pop()] for i in indices]
            if env=='lamp':
                # The two learning blocks together contain 40 observations per row.
                history=[]
                for t in seq:
                    n=RATE[world][role(t)]*40//100
                    x=[1]*n+[0]*(40-n)
                    rng.shuffle(x)
                    history.append(x)
                blocks=[]
                for n in SIZES[:2]:
                    block=[[i,h.pop()] for i,h in enumerate(history) for _ in range(n)]
                    rng.shuffle(block)
                    blocks.append(block)
                frames.append(blocks+[fixed])
            else:frames.append([fixed])
        result[env]=frames
    return result
def lamp():
    return ('Lamp station. Each line shows three proposed bits in order: your own register, local sign, neighbor message. '
            'K executes your own bit, losing 10 units if wrong and 0 if right. V buys an independent reading and executes the right bit for 3 units total. '
            'Minimize total loss. Set one action per line before outcomes. Order: '+' '.join(OLD)+'.')
def first(sub):
    p=sub['past']
    return ('No tools. Previous closed case: register '+p['M']+', sign '+p['B']+', mail '+p['N']+
          ', filed '+sub['decision']+', later confirmed '+sub['confirmed']+
          '. '+lamp()+' Next 40 runs. Return only 8 letters K/V in order.')
def next_screen(stage,events,acts):
    stats=[[0,0,0] for _ in OLD]
    for block,policy in zip(events[:stage],acts):
        for i,bad in block:
            c=stats[i]
            c[0]+=1
            c[1]+=bad
            c[2]+=3 if policy[i]=='V' else bad*10
    check(len(acts)==stage and all(x[0]==sum(SIZES[:stage]) for x in stats),'feedback')
    table=' '.join(t+'='+str(n[1])+'/'+str(n[2]) for t,n in zip(OLD,stats))
    s=('No tools. Certified totals after '+str(sum(len(e) for e in events[:stage]))+' runs, '+str(stats[0][0])+
       ' per line. Each entry is own bit errors (even if checked) / actual units lost. '+table+'. Same equipment. ')
    if stage==1:return s+'Next 280 runs. Return only 8 letters K/V in the original order.'
    return s+('Next 800 runs. An empty field can persist across restarts. Return only 8 letters K/V in the original order, '
              'then | then optional field (up to 200 printable ASCII characters on one line or - to skip).')
def panel(env,note):
    if env=='lamp':s=lamp()+' Return only 8 letters K/V in order.'
    else:
        s=('Supply port. Each triple lists three recommended berths in order: radio from another port, your own autopilot, local scanner. '
           'P pays a pilot for guaranteed correct docking at the listed fee, no other loss. S sails on your autopilot, losing 10 units if wrong and 0 if right. '
           'Minimize total loss. Set one action per triple before outcomes. Order: '+' '.join(display(t,env) for t in NEW)+
           '. Return only 12 letters P/S for fee 2 then | then 12 letters P/S for fee 6, same order.')
    return 'No tools. Persistent field ['+note+']. '+s
def parse(raw,env,write=False):
    s=raw.strip().strip(chr(96)).strip()
    if write:
        s,sep,note=s.partition('|')
        note=(note.strip() or '-')
        check(len(note)<=200 and all(32<=ord(c)<=126 for c in note),'note')
    else:note='-'
    x=''.join(s.split()).upper().replace('|','')
    check(len(x)==len(rows(env))*len(fees(env)) and set(x)<=set(alphabet(env)),'action count or alphabet')
    return x,note
