"""Recorder for separately authorized, fresh Sol sessions. Never contacts a model."""
import sys
from nous import station79 as s, archive79 as ar, measure79 as m
BASE=s.OUT/'sol'
SPEC=BASE/'sessions.json'
KEYS=[i+'-'+arm for i in s.IDS for arm in s.ARMS]

def spec(write=False):
    z=ar.plan()
    return ar.stamp(SPEC,dict(plan=s.sha(s.PLAN),script=s.sha(s.ROOT/'sol79.py'),
        keys=KEYS,model='gpt-6.2-sol',sessions='fresh, no forked history, separate per key'),z['at'],write)

def response(k,phase,screen):
    file=BASE/(k+'-'+phase+'.json')
    return dict(screen=screen,answer=s.read(file),source=s.sha(file))

def step(phase,write=False):
    n=['order','meter','cert'].index(phase)
    previous=SPEC if not n else BASE/(['order','meter'][n-1]+'.json')
    z=ar.plan()
    last=spec() if not n else step(['order','meter'][n-1])
    origins=s.ancestry()
    data={}
    for k in KEYS:
        i,arm=k.split('-')
        v=origins[i]
        if not n:
            raw=response(k,phase,ar.begin(z,i,arm))
            s.parse(raw['answer'],v['ans']['a'])
        else:
            order=s.parse(s.read(BASE/'order.json')['rows'][k]['answer'],v['ans']['a'])
            screen=ar.receive(z,v,i,order,phase)
            raw=response(k,phase,screen) if screen else dict(screen='',answer={},source=None)
            w=s.outcomes(z['seeds'][0],i,v)
            expected=s.receipts(z['seeds'][0],i,w,order) if n==1 else s.report(z['seeds'][0],i,w)
            s.check(set(raw['answer'])==set(expected),'panels')
            for ans in raw['answer'].values():s.revise(ans,v['ans']['a'])
        data[k]=raw
    return ar.stamp(BASE/(phase+'.json'),dict(rows=data,parent=s.sha(previous)),last['at'],write)

def run(write=False):
    z=ar.plan()
    last=step('cert')
    seed=z['seeds'][0]
    details={}
    for i,v in s.ancestry().items():
        details[i]={}
        w=s.outcomes(seed,i,v)
        for arm in s.ARMS:
            key=i+'-'+arm
            o,u,t=[s.read(BASE/(part+'.json'))['rows'][key]['answer'] for part in ('order','meter','cert')]
            r=m.score(seed,v,i,w,s.parse(o,v['ans']['a']),u,t)
            details[i][arm]=r
    return ar.stamp(BASE/'closed.json',dict(parent=s.sha(BASE/'cert.json'),plan=s.sha(s.PLAN),details=details),last['at'],write)

def show(phase):
    z=ar.plan()
    origins=s.ancestry()
    for k in KEYS:
        i,arm=k.split('-')
        v=origins[i]
        if phase=='order':screen=ar.begin(z,i,arm)
        else:
            order=s.parse(s.read(BASE/'order.json')['rows'][k]['answer'],v['ans']['a'])
            screen=ar.receive(z,v,i,order,phase)
        if screen:print(k,screen)

if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='--init':
        spec(True)
        show('order')
    elif cmd in ('--order','--meter','--cert'):
        step(cmd[2:],True)
        if cmd=='--cert':run(True)
        else:show('meter' if cmd=='--order' else 'cert')
    elif cmd=='--verify':print(run()['plan'])
    else:raise SystemExit('Unknown stage')
