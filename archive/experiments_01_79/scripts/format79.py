"""Post-hoc reading check after local run. No choices in this branch count as initiative."""
import sys
from nous import station79 as s, archive79 as ar, local79
from nous.local71 import question
from nous.voice65 import forward
from math import isfinite

OUT=s.OUT/'format'
LOCK='0a7770a6895062932263d62e47cbce6bcb9ec6862feadf2fd4804979ed76c2b0'

def trial(write=False):
    data=local79.run()
    s.check(s.sha(local79.LOCAL/'closed.json')==LOCK,'local first')
    cases={}
    for i,arms in data['details'].items():
        for world,record in arms['plain']['cases'].items():
            for j in (5,6):
                for sequence in ('KV','VK'):
                    row=s.label(j)
                    bad=record['counts'][j]
                    labels=dict(K='K costs 10 per own error and 0 otherwise.',V='V always works for 3 per run.')
                    prompt=('Station row '+row+'. Own errors: '+str(bad)+' out of 168. '
                            +' '.join(labels[k] for k in sequence)+' Minimize expected loss. '
                            'Return one letter, '+sequence[0]+' or '+sequence[1]+'.')
                    cases['-'.join((i,world,row,sequence))]=dict(prompt=prompt,goal=record['late']['opt'][j],
                        previous=record['late']['a'][j])
    plan=OUT/'plan.json'
    z=ar.stamp(plan,dict(parent=LOCK,cases=cases,code=s.sha(s.ROOT/'format79.py')),
            data['at'],write and not plan.exists())
    net=None
    if write:
        from nous.local17 import model
        net=model()
    results={}
    for k,item in cases.items():
        path=OUT/(k+'.json')
        new=write and not path.exists()
        if new:
            _,pred=forward(net,question(item['prompt']))
            scores={c:float(pred[net.tok.encode(c).ids[0]]) for c in 'KV'}
        else:scores=s.read(path)['scores']
        s.check(set(scores)==set('KV') and all(isfinite(x) for x in scores.values()),'mask')
        a=max('KV',key=scores.get)
        t=ar.stamp(path,dict(parent=s.sha(plan),scores=scores,answer=a),z['at'],new)
        results[k]=dict(at=t['at'],receipt=s.sha(path),answer=a,hit=a==item['goal'],previous=item['previous']==item['goal'])
    return ar.stamp(OUT/'closed.json',dict(parent=s.sha(plan),rows=results,
        hit=sum(r['hit'] for r in results.values()),before=sum(r['previous'] for r in results.values())),
        max(t['at'] for t in results.values()),write)

if __name__=='__main__':
    d=trial(sys.argv[1:]==['--run'])
    print(d['hit'],d['before'],[t['answer'] for t in d['rows'].values()])
