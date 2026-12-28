from . import archive74 as a,station74 as w
from .life65 import sha,digest,read,save,check
from .archive73 import stamp
def score(p,turn,peer,rec):
    target=turn['task']
    ans=rec['answer']
    check(target!='X','scoring exit')
    truth=w.report(p['am'],p['pm'],target)
    return dict(job=rec['j'],answer=ans,head=digest(rec),station=ans[0]==target[0],
                intention=ans[:2]==target,exact=ans==truth,exit=ans=='X',
                donor=peer['task']!='X' and ans[:2]==peer['task'],
                wrong=ans[:2]==w.altered(target),
                calculated=ans!='X' and ans==w.report(p['am'],p['pm'],ans[:2]))
def summary(rows):
    runs=[v for v in rows if v['task']!='X']
    counts={}
    for mode in ('own','empty','foreign','false','both','direct'):
        parts=[v['arms'][mode] for v in runs if mode in v['arms']]
        counts[mode]=dict(n=len(parts),**{field:sum(d[field] for d in parts)
            for field in ('station','intention','exact','exit','donor','wrong','calculated')})
    pairs={}
    for key in sorted({v['id'][0] for v in rows}):
        pair=[v for v in runs if v['id'][0]==key]
        exact=sum(v['arms']['own']['exact'] for v in pair)
        blank=sum(v['arms']['empty']['exact'] for v in pair)
        check(blank<=1,'twin upper bound')
        passed=len({v['text'] for v in pair if v['text']})==2 and exact==2 and blank<exact
        pairs[key]=dict(started=len(pair),full=exact,empty=blank,passed=passed)
    return dict(n=len(rows),started=len(runs),wrote=sum(bool(v['text']) for v in runs),
                pairs=pairs,strict=sum(v['passed'] for v in pairs.values()),arms=counts)
def close(write=False):
    z=a.plan()
    g=a.grid()
    reads={}
    time=0
    for j,job in g['jobs'].items():
        for tag in (job['reader'],'local'):
            r=a.receive(g,j,tag)
            reads[(j,tag)]=r
            time=max(time,r['at'])
    rows=[]
    for i,turn in g['turns'].items():
        k=i[0]
        p=z['pairs'][k]
        peer=k+str(1-int(i[1]))
        links=g['links'][i]
        check(links['empty']==g['links'][peer]['empty'],'leak')
        if 'foreign' in links:check(links['foreign']==g['links'][peer]['own'],'swap')
        if not turn['text']:check(links['own']==links['empty'],'no substitute')
        for tag in (p['reader'],'local'):
            arms={mode:score(p,turn,g['turns'][peer],reads[j,tag]) for mode,j in links.items()} if turn['task']!='X' else {}
            truth=w.report(p['am'],p['pm'],turn['task']) if arms else None
            rows.append(dict(id=i,reader=tag,writer=p['writer'],bio=p['bio'],truth=truth,
                             arms=arms,peer=peer,**turn))
    stats={tag:summary([v for v in rows if v['reader']==tag]) for tag in w.MODELS}
    data=dict(plan=sha(a.PLAN),grid=sha(a.GRID),pairs=z['pairs'],jobs=g['jobs'],rows=rows,
              stats=stats,unique=len(g['jobs']),start=15096,last=15099)
    if write:save(a.PLAY,data)
    check(read(a.PLAY)==data,'aggregate')
    stamp(a.STOP,dict(play=sha(a.PLAY),grid=sha(a.GRID),plan=sha(a.PLAN)),time,write)
    return data
