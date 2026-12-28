"""Independently re-create the experiment from checkpointed panel records."""
import json
from collections import Counter
from .bay51 import *
from .evidence51 import frontier


def target(s,index=0,mode='actual'):
    return ''.join(str(outcome(s,x,mode)) for x in s['future'][index])


def grade(bits,key):
    need(len(bits)==len(key)==8,'length')
    return dict(bits=bits,score=sum(a==b for a,b in zip(bits,key)))


def majority(seqs):
    need(len(seqs)==4 and all(len(x)==8 for x in seqs),'four votes')
    return ''.join('1' if row.count('1')>2 else '0' if row.count('0')>2 else '·' for row in zip(*seqs))


def verify(p):
    need(p['source']==recover() and p['prompt']==PROMPT and p['models']==MODELS,'source')
    need(sorted(p['order'])==list(IDS) and len(p['roster'])==14 and len(set(p['team'].values()))==4,'order')
    need(Counter((r['arm'],r['model']) for r in p['roster'].values() if not r['role'])==Counter(product(ARMS,'ST')),'controls')
    for t,k in p['team'].items():
        need(p['roster'][k]==dict(role=t,arm='team',model='T' if t=='A' else 'S'),'roles')
    need({raw(k,i) for i in range(6) for k in cohort(p,i)}==set((OUT/'raw').rglob('*.json')),'records')
    for i in range(6):
        d=get(seal(i+1))
        need(d==dict(**package(p,i+1),at=d['at']),'checkpoint')
        need(all(get(raw(k,i))['at']<d['at'] for k in cohort(p,i)),'record time')

    s=p['world']
    need(observations(s)==observations(s,'mirror'),'alias')
    need(set(tuple(x) for seq in s['future'] for x in seq)==set(product([3],range(4),range(2),range(2))),'holdout')
    need(set(tuple(x[:2]) for x in s['train'])==set(product((1,2),range(4))),'train')
    for seq in s['future']:
        need(len(seq)==8 and len(set((x[1],outcome(s,x)) for x in seq))==8,'balance')
    errors=[]
    for f in sorted((OUT/'errors').glob('*.json')):
        e=get(f)
        k,i=e['key'],e['i']
        need(get(seal(i))['at']<e['at']<get(raw(k,i))['at'],'error timestamp')
        try:
            parse(p,i,e['text'])
        except ValueError as ex:
            need(str(ex)==e['error'],'bad format')
        else:
            raise ValueError('rejected valid answer')
        errors.append(e)
    return errors


def inspect(write=False):
    p=plan()
    errors=verify(p)
    s=p['world']
    logs={k:[get(raw(k,i)) for i in range(6) if k in cohort(p,i)] for k in p['roster']}
    members={}
    key=target(s)
    for j,(t,k) in enumerate(p['team'].items()):
        v=[x['value'] for x in logs[k]]
        x,y=[probe(s,v[3]['probe'],j,mode) for mode in ('actual','mirror')]
        members[t]=dict(key=k,model=p['roster'][k]['model'],flags=[criterion(row['question']) for row in v[:2]],
                        estimates=[grade(row['bits'],key) for row in v[2:]],actual=x,mirror=y,
                        distinguishes=bool(x and (x['y']>=50)!=(y['y']>=50)))

    votes=[grade(majority([a['estimates'][i]['bits'] for a in members.values()]),key) for i in range(3)]
    recovery=[sum(all(a['flags'][i]) for a in members.values()) for i in range(2)]
    controls={a:{} for a in ARMS}
    for k in cohort(p,5):
        r=p['roster'][k]
        arm=r['arm']
        expected=target(s,int(arm in ('blank','mail')),'mirror' if arm=='mirror' else 'actual')
        controls[arm][r['model']]=dict(key=k,expected=expected,**grade(logs[k][0]['value']['bits'],expected))
    transfer=all(controls['mail'][m]['score']>=7 and controls['mail'][m]['score']>controls['blank'][m]['score'] for m in 'ST')
    total=dict(members=members,votes=votes,controls=controls,transfer=transfer,recovery=recovery,
               restored=recovery[0]==0 and recovery[1]>=3,distinct=sum(a['distinguishes'] for a in members.values()),
               key=key,other=target(s,0,'mirror'),second=target(s,1),rejected=len(errors),accepted=sum(map(len,logs.values())))
    play=dict(**total,logs=logs,errors=errors,source=p['source'],train=observations(s),
              future=s['future'],order=p['order'],columns=SHARDS,models=MODELS,
              world=dict(match=s['match'],peaks=s['peaks']))

    for name,obj in [('scores',total),('play',play)]:
        path=OUT/(name+'.json')
        if write and not path.exists():
            save(path,obj)
        need(get(path)==json.loads(json.dumps(obj)),name)
    coverage=frontier(play)
    path=OUT/'evidence.json'
    if write and not path.exists():
        save(path,coverage)
    need(get(path)==coverage,'evidence coverage')
    return play


if __name__=='__main__':
    data=inspect('--write' in sys.argv)
    print('Validated',data['accepted'],'accepted,',data['rejected'],'format corrections')
    for k in ('recovery','votes','members','controls','transfer'):
        print(k,data[k])
