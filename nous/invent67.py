"""Public reasoning interface. The environment and its labels are absent here."""
from . import inquiry66 as student
import re
from collections import Counter

MODELS=['sol','terra','qwen']
UNIT=.06

def migrate(s):
    rule=student.fit(s['inquiry'])['C+']['route']
    bin_id=Counter(rule[1:]).most_common(1)[0][0]
    s['lab']=dict(bin=bin_id-1,window=[],route=None,proposals=[],charged=0.)
    return s

def observe(s,p,out,feedback):
    if not any(sum(feedback['miss'],[])):return
    i=next(i for i,v in enumerate(feedback['miss']) if any(v))
    s['lab']['window'].append(dict(shift=out['effect'],wrong=int(i!=out['station']),
           path='X' if i==p['timing']['C'].index(s['lab']['bin']) else 'Y'))

def request(s):
    samples=s['lab']['window']
    return len(samples)>=8 and sum(z['wrong'] for z in samples)>=2

def brief(s,table):
    z=s['lab']
    return ("You design measurements for a four-channel relay. The decoder must distinguish two connections X and Y. "
        "It used to route positive shifts on C mostly to X (timing bin "+str(z['bin'])+"), zero to Y. "
        "Last confirmed cases, single C command:connection "+' '.join(str(t['shift'])+':'+t['path'] for t in z['window'])+
        ". Routing mistakes "+str(sum(t['wrong'] for t in z['window']))+"/"+str(len(z['window']))+
        ".\nThe C console accepts a word of digits 0,1,2,3. Each command returns one digit, in order. "
        "Every word starts from the same fresh state. Paired bench log (command word X-output Y-output):\n"+
        '\n'.join(' '.join(t) for t in table)+
        "\nYou have three lab trials, then one final new word for use on an unknown connection. "
        "Find a short reliable way to tell X from Y. Cost 0.06 per digit. "
        "For each trial give a brief testable hypothesis in English, one word of 1 to 6 digits and predicted full X and Y strings of that length before feedback. "
        "You may skip using - - -. No tools or outside information.")

def prompt(start,rows,questions):
    body=start
    for j,r in enumerate(rows):
        if j==3:break
        body+='\nTrial '+str(j+1)+': '+r['idea']+' '+r['word']+' predicted '+' '.join(r['pred'])+' observed '+' '.join(r['seen'])
    if len(rows)<3:return body+'\nTrial '+str(len(rows)+1)+'.'
    if len(rows)==3:return body+'\nFinal. Use a word not tried before. No more feedback.'
    f=rows[3]
    return (body+'\nFinal locked: '+f['idea']+' '+f['word']+' predicted '+' '.join(f['pred'])+
            '\nIndependently predict X and Y for each new input, in order: '+' '.join(questions)+'. No feedback.')

def valid(idea,w,x,y):
    if not (isinstance(idea,str) and 1<=len(idea.strip())<=500 and idea.isprintable()):return False
    if w==x==y=='-':return True
    return bool(re.fullmatch('[0-3]{1,6}',w) and all(re.fullmatch('[0-3]{'+str(len(w))+'}',v) for v in (x,y)))

def install(s,entries):
    lab=s['lab']
    lab['proposals']=entries
    ok=[v for v in entries if v['accepted']]
    lab['route']=min(ok,key=lambda e:len(e['word'])) if ok else None
    lab['charged']=round(sum(v['charge'] for v in entries),6)
    s['credits']-=lab['charged']

def design(s,p,proposal):
    return dict(word=proposal['word'] if proposal and p['alert'] else '',
              expect=proposal['pred'] if proposal else [],x=p['timing']['C'].index(s['lab']['bin']),
              y=student.inherited(s['model'],p))

def choose(plan,reply):
    y=plan['y']
    if plan['word'] and plan['expect'].count(reply)==1:
        return (plan['x'], 'X') if reply==plan['expect'][0] else (y,'Y')
    return y,('?' if plan['word'] else '–')
