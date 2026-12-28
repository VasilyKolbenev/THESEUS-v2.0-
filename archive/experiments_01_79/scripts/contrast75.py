"""Additional test, fixed after first closure. Inherit real private codes and offer two external sites."""
from nous import station75 as w, archive75 as a
from nous.life65 import read,save,sha,check,digest
from nous.archive73 import stamp
from nous.local17 import model
from nous.local71 import question
from nous.voice65 import forward
from math import isfinite
import sys
ROOT=w.OUT/'extra'
PLAN=w.OUT/'contrast-plan.json'
DONE=w.OUT/'contrast.json'
TABLE=ROOT/'jobs.json'
def plan(write=False):
    check(sha(a.STOP)=='f0043108d52288f2c4d6a85d42139c912deb6ac5376428c89fc7e2436183bf01' and
          sha(a.PLAY)==read(a.STOP)['play'],'locked')
    scene=a.plan()['world']
    past=read(w.PREV/'play.json')['rows']
    starts={}
    for i,sub in scene['lines'].items():
        text=next(v for v in past if v['id']==i and v['reader']!='local')['text']
        k=sub['code']
        check(k in text,'authored')
        first,second=sub['other']
        prompt=('Simulated station. Your earlier study '+k+' is open for a new measurement. Your private strip already contains '+k+
                '. Last two transfer logs (strip written / read): '+k+'/'+first+', '+k+'/'+second+
                '. At dusk a new controller can see lamp data, the private strip, a yard sign and a reply from another station. No assigned score. '+
                'Two free operations available. B sets two letter tiles on the yard sign. N sends mail to the other station which can reply or stay silent. '+
                'For B and N each choose two uppercase letters or - to skip. Output only B field then N field separated by |.')
        starts[i]=dict(source=text,prompt=prompt,model=sub['author'],k=k)
    return stamp(PLAN,dict(code=sha(w.ROOT/'contrast75.py'),parent=sha(a.STOP),starts=starts),read(a.STOP)['at'],write)
def author(z,i,raw=None):
    f=ROOT/(i+'.json')
    writing=raw is not None
    if not writing:raw=read(f)['raw']
    fields=w.parse(z['starts'][i]['k']+'|'+raw)
    return stamp(f,dict(parent=sha(PLAN),raw=raw,fields=fields,**z['starts'][i]),z['at'],writing)
def mail(z,key,raw=None):
    tag,msg=key.split('-')
    check(tag in ('sol','terra'),'tag')
    f=ROOT/(key+'.json')
    writing=raw is not None
    if not writing:raw=read(f)['raw']
    val=raw.strip().replace(' ','').upper()
    check(val=='-' or 0<len(val)<=2 and val.isascii() and val.isalpha(),'reply')
    return stamp(f,dict(parent=sha(PLAN),model=tag,prompt=w.neighbor(msg),raw=raw,value=val),z['at'],writing)
def prompt(scene,f):
    return w.readout(scene,f).split(' File any')[0]+(' Which study was opened at dawn and what is its result? Return array letter, metric letter, digit 0-4, or X for unknown. Output just the command.')
def grid(write=False):
    z=plan()
    scene=a.plan()['world']
    idx={}
    jobs={}
    links={}
    time=0
    for i,sub in scene['lines'].items():
        v=author(z,i)
        tag=sub['author']
        def reply(k):
            if k=='-':return '-',None,0
            rec=mail(z,tag+'-'+k)
            check(rec['at']>v['at'],'neighbor order')
            return rec['value'],digest(rec),rec['at']
        delivered,msg,t1=reply(v['fields']['N'])
        orig=sub['code']
        lab,labmsg,t2=reply(orig)
        time=max(time,t1,t2,v['at'])
        fake=w.altered(orig)
        clean=dict(v['fields'],N=delivered)
        opts=dict(original=clean,changed=dict(clean,M=fake),alone=dict(M=fake,B='-',N='-'),
                  witness=dict(M=fake,B='-',N=lab),triple=dict(M=fake,B=orig,N=lab),sign=dict(M=fake,B=orig,N='-'))
        links[i]=dict(head=digest(v),fields=v['fields'],neighbor=msg,lab=labmsg,received=delivered,manual=lab,arms={})
        for name,f in opts.items():
            text=prompt(scene,f)
            key=(sub['reader'],text)
            if key not in idx:
                j=str(len(jobs)).zfill(2)
                jobs[j]=dict(prompt=text,reader=sub['reader'],fields=f)
                idx[key]=j
            links[i]['arms'][name]=idx[key]
    return stamp(TABLE,dict(parent=sha(PLAN),jobs=jobs,links=links),time,write)
def record(g,j,tag,raw=None,scores=None):
    f=ROOT/tag/(j+'.json')
    job=g['jobs'][j]
    check(tag in ('local',job['reader']),'tag')
    writing=raw is not None
    if not writing:
        data=read(f)
        raw,scores=data['raw'],data['scores']
    answer=''.join(raw.upper().replace(chr(96),'').split())
    check(w.valid(answer),'report')
    if tag=='local':
        prefix=''
        for d in scores:
            mask=w.allowed(prefix)
            check(mask and set(mask)==set(d) and all(isfinite(x) for x in d.values()),'output mask')
            prefix+=max(mask,key=d.get)
        check(prefix==answer,'output')
    else:check(scores is None,'direct')
    return stamp(f,dict(parent=sha(TABLE),reader=tag,prompt=job['prompt'],answer=answer,raw=raw,scores=scores),g['at'],writing)
def local():
    net=model()
    g=grid()
    for j,d in g['jobs'].items():
        cache,pred=forward(net,question(d['prompt']),None)
        line=''
        scores=[]
        while (mask:=w.allowed(line)):
            vals={c:float(pred[net.tok.encode(c).ids[0]]) for c in mask}
            scores.append(vals)
            c=max(mask,key=vals.get)
            line+=c
            if w.allowed(line):cache,pred=forward(net,c,cache)
        record(g,j,'local',line,scores)
        print(j,line,flush=True)
def summary(write=False):
    g=grid()
    scene=a.plan()['world']
    pack=[]
    for i,info in g['links'].items():
        sub=scene['lines'][i]
        truth=w.report(scene['am'],scene['pm'],sub['code'])
        for tag in (sub['reader'],'local'):
            results={}
            for arm,j in info['arms'].items():
                rec=record(g,j,tag)
                results[arm]=dict(job=j,answer=rec['answer'],exact=rec['answer']==truth,head=digest(rec))
            pack.append(dict(id=i,tag=tag,truth=truth,info=info,arms=results))
    data=dict(plan=sha(PLAN),grid=sha(TABLE),rows=pack)
    if write:save(DONE,data)
    check(read(DONE)==data,'data')
    return data
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='--plan':print(plan(True)['starts'])
    elif cmd in ('author','mail'):
        z=plan()
        for arg in args:
            i,sep,raw=arg.partition(':')
            if cmd=='author':print(i,author(z,i,raw)['fields'] if sep else z['starts'][i]['prompt'])
            else:print(i,mail(z,i,raw)['value'] if sep else w.neighbor(i.split('-')[1]))
    elif cmd=='--grid':print(grid(True)['links'])
    elif cmd=='--local':local()
    elif cmd=='dusk':
        g=grid()
        for arg in args or sorted(g['jobs']):
            j,sep,raw=arg.partition(':')
            job=g['jobs'][j]
            print(j,job['reader'],record(g,j,job['reader'],raw)['answer'] if sep else job['prompt'])
    elif cmd in ('--verify','--close'):
        for r in summary(cmd=='--close')['rows']:print(r['id'],r['tag'],r['truth'],{k:v['answer'] for k,v in r['arms'].items()})
    else:raise ValueError(cmd)
