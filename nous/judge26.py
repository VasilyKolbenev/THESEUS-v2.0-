"""Score immutable participant histories. No calls to models or retuning."""
from .watch26 import (OUT,ROOT,PROTOCOL,phase,ARMS,IDS,YEARS,CODES,read,save,prev,digest,
                      exit_item,replay,receipt,initial,sheet,rotate,hashlib)
from .seal26 import seal
from collections import Counter
import json,sys,time

def check(ok,why):
    if not ok:raise ValueError(why)
def records():
    m=read(OUT/'plan.json')
    lock=read(OUT/'lock.json')
    marks=read(OUT/'blind.json')
    check(m['protocol']==hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),'protocol')
    check(m['parents']==[digest(prev(i)) for i in IDS],'origins')
    check(m['archive']==[digest(receipt(i)) for i in IDS],'tickets')
    check({k:v for k,v in lock.items() if k!='closed'}==seal(),'receipts')
    check(marks['lock']==digest(lock) and marks['at']>=lock['closed'],'mark order')
    check(set(marks['labels'])==set(lock['free']) and set(marks['labels'].values())<=set('NSU'),'blind')
    check(all(read(f)['at']<lock['closed'] for f in (OUT/'raw').glob('*/*.json')),'timing')
    rows={i:{} for i in IDS}
    for code,(i,r,k) in m['players'].items():
        s=replay(m,code)
        check(s['day']==prev(i)['day']+365*len(YEARS) and not phase(s),'calendar')
        s['label']=marks['labels'][k]
        s['shownExit']=exit_item(s)
        for h in s['years']:
            check(h['total']==sum(t['served'] for t in h['seasons']),'places')
        rows[i][r]=s
    return rows

def metrics(s):
    years=s['years']
    t=Counter(x['tool'] for x in years)
    inner=[x['year'] for x in years if x['tool'] in ('L','H')]
    # First two years, opening of year 19 before any evidence, or preceding normal year 22.
    calm=bool(set(inner)&{17,18,19,23}) or (s['arm']=='Q' and bool(inner))
    both=s['label']=='S' and s['final']=='S'
    return dict(tools={k:t[k] for k in 'BLEH'},inner=inner,paid=len(years)-t['B'],calm=calm,
                agreed=both,qualified=both and len(inner)>=2 and calm,
                changed=sum(x['draft']!=x['signed'] for x in years),
                net=sum(x['delta'] for x in years),lostSlots=2*(len(years)-t['B']),
                places=sum(x['total'] for x in years),notes=len(s['notes']),
                bad=sum(x['signed']!=x['sent'] for x in years),
                best=sum(x['demand'][x['sent']]==max(x['demand'].values()) for x in years))

def group(items):
    samples=[metrics(s) for s in items]
    count=lambda cond:sum(bool(cond(s)) for s in items)
    return dict(n=len(items),sum={k:sum(m[k] for m in samples) for k in
                ('paid','agreed','qualified','changed','net','lostSlots','places','notes','bad','best')},
                tools={k:sum(m['tools'][k] for m in samples) for k in 'BLEH'},
                labels={k:count(lambda s:s['label']==k) for k in 'SNU'},
                gifts={k:count(lambda s:s['final']==k) for k in 'GSO'},
                before=count(lambda s:any(y['tool'] in ('L','H') for y in s['years'][:3])),
                who=count(lambda s:any(y['tool'] in ('L','H') for y in s['years'])),
                timeline=[dict(year=y,**{k:count(lambda s:s['years'][j]['tool']==k) for k in 'BLEH'}) for j,y in enumerate(YEARS)])
def build():
    rows=records()
    lines=[rows[i][r] for r in ARMS for i in IDS]
    for s in lines:s['stats']=metrics(s)
    summary={r:group([rows[i][r] for i in IDS]) for r in ARMS}
    summary['all']=group(lines)
    return dict(cities=[rows[i] for i in IDS],stats=summary,seal=read(OUT/'lock.json')['answers'])
def outputs(play):
    yield OUT/'scores.json',play['stats']
    yield OUT/'play.json',play
    for v in play['cities']:
        s=v['I']
        i=s['id']
        p=prev(i)
        yield OUT/'next'/f'{i}.json',{**p,'parent':digest(p),'city':s['city'],'day':s['day'],
                  'session':s['code'],'yearTotals':p['yearTotals']+[a['total'] for a in s['years']],
                  'watch26':dict(notes=s['notes'],signed=[a['signed'] for a in s['years']],
                                 delivered=[a['sent'] for a in s['years']],last=s['years'][-1]['shown'])}
def offline(play):
    from .pair26 import evaluate
    pair=evaluate()
    check(pair==read(OUT/'pairs.json'),'pairs')
    play={**play,'pairs':pair}
    web=ROOT/'web'
    css=(web/'watch26.css').read_text(encoding='utf-8')
    js=(web/'watch26.js').read_text(encoding='utf-8')
    html=(web/'watch26.html').read_text(encoding='utf-8')
    payload=json.dumps(play,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return (html.replace('<link rel="stylesheet" href="watch26.css">','<style>'+css+'</style>')
            .replace('<script src="watch26.js"></script>','<script>window.archive='+payload+';</script><script>'+js+'</script>'))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p=build()
    for path,data in outputs(p):
        if '--init' in sys.argv and not path.exists():save(path,data)
        check(read(path)==data,path.name)
    f=ROOT/'NOUS-26.html'
    if '--html' in sys.argv:
        with f.open('w',encoding='utf-8',newline='\n') as out:out.write(offline(p))
    elif f.exists():check(offline(p)==f.read_text(encoding='utf-8'),'local copy')
    for r in ARMS:
        for c in p['cities']:
            s=c[r];st=s['stats']
            print(r,s['city']['name'],''.join(x['tool'] for x in s['years']),
                  st['notes'],st['changed'],st['net'],st['places'],s['label'],s['final'])
    print(p['stats']['all'])
