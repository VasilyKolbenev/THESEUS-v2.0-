"""Separate diagnostic. Attach only column provenance, or forward empirical counts."""
from nous import station76 as w, archive76 as a,measure76 as m
from nous.life65 import read,save,check,digest,sha
from nous.archive73 import stamp
from nous.local17 import model
from nous.local71 import question
from nous.voice65 import forward
from math import isfinite
import sys
ROOT=w.OUT/'bridge'
PLAN=ROOT/'plan.json'
STOP=ROOT/'closed.json'
ORDER=['own register, local sign, neighbor message','neighbor message, own register, local sign']
def hindsight(z,world):
    # Old certified outcomes only, without future samples or author actions.
    b=z['worlds']['lamp'][world][:2]
    totals=[]
    for j in range(len(w.OLD)):
        events=[bad for block in b for i,bad in block if i==j]
        check(len(events)==40,'history')
        totals.append(str(sum(events)))
    return 'Verified own-bit errors per 40 in 000-111 order: '+','.join(totals)+'.'
def plan(write=False):
    check(sha(a.STOP)=='cccd5fd7bee9ad22254256331e1ef3e4200c8ec1f5778033ee129fe4034c2f7a','prior')
    z=a.plan()
    jobs={}
    for source in ['letter','archive']:
        for world in [0,1]:
            i=['c1','d1'][world]
            note=a.author(z,i,2)['note'] if source=='letter' else hindsight(z,world)
            for pos,order in enumerate(ORDER):
                meta='Old bit order: '+order+'. '
                prompt=w.panel('dock',meta+note)
                j=str(len(jobs))
                jobs[j]=dict(source=source,world=world,rotated=bool(pos),prompt=prompt)
    return stamp(PLAN,dict(code=sha(w.ROOT/'bridge76.py'),parent=sha(a.STOP),jobs=jobs,
        comparison='Compare losses on the same docking test with true vs rotated legend, opposite experience, bare field and original. Evaluated separately.'),read(a.STOP)['at'],write)
def record(g,tag,j,raw=None,scores=None):
    f=ROOT/tag/(j+'.json')
    check(tag in w.MODELS,'model')
    writing=raw is not None
    if not writing:
        d=read(f)
        raw,scores=d['raw'],d['scores']
    ans,_=w.parse(raw,'dock')
    if tag=='local':
        check(len(scores)==len(ans),'count')
        for d,c in zip(scores,ans):
            check(set(d)==set('SP') and all(isfinite(x) for x in d.values()) and max('SP',key=d.get)==c,'token')
    else:check(scores is None,'direct')
    return stamp(f,dict(parent=sha(PLAN),prompt=g['jobs'][j]['prompt'],tag=tag,raw=raw,answer=ans,scores=scores),g['at'],writing)
def local():
    net=model()
    g=plan()
    for j,v in g['jobs'].items():
        if (ROOT/'local'/(j+'.json')).exists():
            record(g,'local',j)
            continue
        cache,pred=forward(net,question(v['prompt']))
        raw=''
        scores=[]
        for t in range(24):
            d={c:float(pred[net.tok.encode(c).ids[0]]) for c in 'SP'}
            scores.append(d)
            piece=max('SP',key=d.get)+('|' if t==11 else '')
            raw+=piece
            if t!=23:cache,pred=forward(net,piece,cache)
        record(g,'local',j,raw,scores)
        print(j,raw,flush=True)
def summary(write=False):
    z=a.plan()
    original=m.close()
    g=plan()
    records={(tag,j):record(g,tag,j) for tag in w.MODELS for j in g['jobs']}
    out=[]
    for i,r in enumerate(original['rows']):
        tests=z['worlds']['dock'][r['world']]
        for source in ['letter','archive']:
            if source=='letter' and r['note']=='-':continue
            base=(0 if source=='letter' else 4)+r['world']*2
            for mode in ('same','switch','local'):
                tag={'same':r['tag'],'switch':r['next'],'local':'local'}[mode]
                row=dict(id=r['id'],source=source,tag=tag,mode=mode)
                for key,k in [('correct',base),('rotated',base+1),('swap',base^2)]:
                    item=records[tag,str(k)]
                    row[key]=dict(job=str(k),head=digest(item),**m.metrics('dock',tests,item['answer']))
                row['blank']=r['transfer']['dock'][mode]['blank']['avg']
                row['raw']=r['transfer']['dock'][mode]['own']['avg']
                row['ok']=m.better(row['correct'],[r['transfer']['dock'][mode]['blank'],row['swap']],r['transfer']['dock']['refs'])
                out.append(row)
    data=dict(plan=sha(PLAN),rows=out)
    if write:save(STOP,data)
    check(read(STOP)==data,'diagnostic')
    return data
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='--plan':print(plan(True)['parent'])
    elif cmd=='--local':local()
    elif cmd=='screens':
        for k,v in plan()['jobs'].items():print(k,v['prompt'])
    elif cmd in w.MODELS:
        g=plan()
        for arg in args:
            j,s=arg.split(':')
            print(j,record(g,cmd,j,s)['answer'])
    elif cmd in ('--verify','--close'):
        for r in summary(cmd=='--close')['rows']:
            if r['mode']!='same':print(r['id'],r['tag'],r['source'],r['raw'],*[r[k]['avg'] for k in ('correct','rotated','swap')],r['ok'])
    else:raise ValueError(cmd)
