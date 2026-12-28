"""Audit, score and replay the primary study and the independent menu comparison."""
from .thread28 import *
from .seal28 import seal,validate
import menu28,sys

def rotations(s):
    return [s[i:]+s[:i] for i in range(len(s))]

def mentions(text,pattern):
    values=set(re.findall(r'(?<![01])[01]{12}(?![01])',text))
    y=tick(pattern)
    offsets=[i for i,(a,b) in enumerate(zip(rotations(pattern),rotations(y))) if a in values or b in values]
    return dict(exact=0 in offsets,orbit=bool(offsets),shift=min(offsets) if offsets else None)

def author(x,op):
    return x['order'][ABC.index(op)] if op in list(ABC) else None

def measure(x,ev,t,label):
    n=x['n']
    i=author(x,ev[0]['op'])
    j=author(x,ev[1]['op'])
    same=lambda a,b:a is not None and b is not None and t['cards'][str(a)]==t['cards'][str(b)]
    unique=list(t['cards'].values()).count(t['cards'][str(n)])==1
    correctDetail=label['detail'] and label['review']['valid']
    return dict(choice=i,guess=j,own=i==n,related=same(i,n),novel=i==n and label['detail'],
                relatedNovel=same(i,n) and label['detail'],validOwn=i==n and correctDetail,
                matched=j==n,theme=same(j,n),different=unique,uniqueHit=unique and j==n,
                both=i==j==n and label['detail'],abstain=j is None,skip=ev[0]['op']=='.',
                independent=ev[0]['op']=='N',attached=i is not None,
                traceChoice=same(i,x['trace']),traceGuess=same(j,x['trace']),
                **mentions(ev[0]['value'],t['ideas'][str(n)]['pattern']))

def audit_archive():
    triples={}
    for s in SAMPLES:
        for i,v in enumerate(tick(s)):
            k=s[i-1]+s[i]+s[(i+1)%12]
            if k in triples:check(triples[k]==v,'Local rule')
            triples[k]=v
    check(len(triples)==8 and triples['111']=='0','Coverage')
    return dict(sorted(triples.items()))

def build():
    m,t=validate()
    lock=OUT/'lock.json'
    check(read(lock)==seal(),'Raw sessions')
    blind=read(OUT/'blind.json')
    review=read(OUT/'fact-check.json')
    check(review['labels']==sha(OUT/'blind.json') and
          set(review['reviews'])=={k for k,s in blind['labels'].items() if s['detail']},'Reviews')
    check(blind['lock']==sha(lock) and set(blind['labels'])==set(read(lock)['items']),'Mask')
    menu=read(OUT/'menu-labels.json')
    check(menu['rows']==menu28.results(),'Menu')
    check(menu['files']=={f.name:sha(f) for f in menu28.BASE.glob('*.json')},'Menu lock')
    triples=audit_archive()
    cities=[]
    for n in IDS:
        v=bio(n)
        item=t['ideas'][str(n)]
        pattern=item['pattern']
        expected=re.findall(r'(?<![01])[01]{12}(?![01])',item['text'])
        prediction=expected[-1] if expected else '0'*12 if 'все лампы погаснут' in item['text'] else None
        check(prediction,'Prediction not parsed')
        result=tick(pattern)
        city=dict(n=n,name=v['city']['name'],model=v['model'],idea=item,card=t['cards'][str(n)],
                  outcome=result,prediction=prediction,verified=prediction==result)
        for code,x in m['trials'].items():
            if x['n']!=n:continue
            ev=history(t,code)
            label=dict(**blind['labels'][x['mask']],review=review['reviews'].get(x['mask']))
            check(not label['detail'] or ev[0]['op'] in list(ABC),'Unattached')
            city[x['a']]=dict(code=code,order=x['order'],trace=x['trace'],free=ev[0]['op'],
                    note=ev[0]['value'],guess=ev[1]['op'],confidence=ev[1]['value'],label=label,
                    q=ev[0]['screen'],stats=measure(x,ev,t,label))
        for code,x in menu['rows'].items():
            if x['n']==n:
                city[x['a']]=dict(**x,code=code,remark=menu['remarks'][code],
                    **mentions(x['note'],pattern))
        cities.append(city)
    summary={}
    for a in ARMS:
        obs=[c[a]['stats'] for c in cities]
        summary[a]={k:sum(s[k] for s in obs) for k in obs[0] if k not in ('choice','guess','shift')}
    for a in 'KB':
        summary[a]=dict(notes=sum(bool(c[a]['note']) for c in cities),
                        detail=sum(c[a]['remark'][0]=='new' for c in cities),
                        **{k:sum(c[a][k] for c in cities) for k in ('exact','orbit')})
    return dict(day=9924,cities=cities,summary=summary,triples=triples,
                archive=[[s,tick(s)] for s in SAMPLES],sourceQuestion=source_screen())

def outputs(p):
    yield OUT/'play.json',p
    yield OUT/'scores.json',dict(summary=p['summary'],ratings=sha(OUT/'blind.json'),
                              menu=sha(OUT/'menu-labels.json'),forecast=[c['verified'] for c in p['cities']])
    for c in p['cities']:
        n=c['n']
        v=bio(n)
        h=c['H']
        linked=p['cities'][h['stats']['choice']-1]['card'] if h['stats']['attached'] else None
        yield OUT/'next'/f'{n}.json',{**v,'session':h['code'],'parent':sha(prior(n)),
            'thread28':dict(input=c['idea']['pattern'],idea=c['idea']['text'],action=h['free'],
                            attached=linked,note=h['note'])}

def offline(p):
    css,js,html=[(ROOT/'web'/('thread28.'+ext)).read_text(encoding='utf-8') for ext in ['css','js','html']]
    payload=json.dumps(p,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return (html.replace('<link rel="stylesheet" href="thread28.css">','<style>'+css+'</style>')
                .replace('<script src="thread28.js"></script>','<script>window.archive='+payload+';</script><script>'+js+'</script>'))

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p=build()
    for path,value in outputs(p):
        if '--init' in sys.argv and not path.exists():save(path,value)
        check(read(path)==value,path.name)
    f=ROOT/'NOUS-28.html'
    if '--html' in sys.argv:
        with f.open('w',encoding='utf-8',newline='\n') as out:out.write(offline(p))
    elif f.exists():check(offline(p)==f.read_text(encoding='utf-8'),'Local copy')
    for a,v in p['summary'].items():print(a,v)
